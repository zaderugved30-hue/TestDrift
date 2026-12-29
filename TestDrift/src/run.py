"""Refresh from the official PDF or the checked snapshot, then run PostgreSQL and EDA."""
from pathlib import Path
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
import argparse, csv, hashlib, io, json, os, re, shutil, subprocess, sys, time, urllib.request
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
OUT = ROOT / 'outputs'
URL = 'https://cdnbbsr.s3waas.gov.in/s3feecee9f1643651799ede2740927317a/uploads/2025/08/2025081946322959.pdf'
CONTROL = {2022:(7990886,27579325),2023:(9734194,35184555),2024:(11005226,44920709)}
SIGNATURE = 'e918ae4627a9d4bf57479a44d785d0e10c2eedfb686b97c2f46e6e0a063e2909'
HEADER = ['fy_end','district','patients','tests','pdf_page']
def sha(data):
    return hashlib.sha256(data).hexdigest()
def save_csv(path, header, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open('w',newline='',encoding='utf-8') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
def validate(rows):
    keys = set()
    districts = set()
    for y,d,p,t,page in rows:
        if y not in CONTROL or not d or not d.strip() or (y,d.casefold()) in keys:
            raise ValueError('Missing or duplicated district/year')
        if not isinstance(p,int) or not isinstance(t,int) or p<=0 or t<0 or page != y-1934:
            raise ValueError('Invalid count or page')
        keys.add((y,d.casefold()))
        districts.add(d)
    if len(rows)!=105 or len(districts)!=35:
        raise ValueError('Expected a balanced 35 by 3 panel')
    for year,expected in CONTROL.items():
        block=[r for r in rows if r[0]==year]
        if len(block)!=35 or tuple(sum(r[i] for r in block) for i in (2,3)) != expected:
            raise ValueError('Annual reconciliation failed for '+str(year))
def extract(data):
    import pdfplumber
    if not data.startswith(b'%PDF-') or len(data)>20000000:
        raise ValueError('Invalid source document')
    rows=[]
    with pdfplumber.open(io.BytesIO(data),pages=[88,89,90]) as book:
        for page in book.pages:
            lines=page.extract_text().splitlines()
            fy=page.page_number+1934
            if str(fy) not in lines[0] or str(fy-1) not in lines[0]:
                raise ValueError('Unexpected period')
            head=lines[1].lower()
            first=head.index('patient') < head.index('test')
            if first != (fy==2024):
                raise ValueError('Column mapping needs review')
            for line in lines[2:]:
                m=re.fullmatch(r'(\d+)\s+(.+?)\s+(\d+)\s+(\d+)',line)
                if m:
                    _,label,a,b=m.groups()
                    p,t=(int(a),int(b)) if first else (int(b),int(a))
                    rows.append((fy,' '.join(label.split()).title(),p,t,page.page_number))
    validate(rows)
    return sorted(rows)
def acquire(offline):
    with (DATA/'snapshot.csv').open(encoding='utf8') as f:
        rows=[(int(y),d,int(p),int(t),int(pg)) for y,d,p,t,pg in list(csv.reader(f))[1:]]
    validate(rows)
    meta={'url': URL,'pdf_pages':[88,89,90],'published_pages':[85,86,87],
          'source_columns':['tests, patients','tests, patients','patients, tests'],
          'reference_sha256':SIGNATURE,'mode':'checked historical snapshot',
          'run_utc':datetime.now(timezone.utc).isoformat()}
    if not offline:
        for attempt in range(2):
            try:
                with urllib.request.urlopen(URL,timeout=25) as r:
                    raw=r.read(20000001)
                meta.update(downloaded_sha256=sha(raw),retrieved_utc=datetime.now(timezone.utc).isoformat())
                candidate=extract(raw)
                if candidate!=sorted(rows):
                    meta['conflicting_keys']=[list(x[:2]) for x in candidate if x not in rows]
                    raise ValueError('Snapshot mismatch')
                meta.update(mode='verified PDF extraction',reference_hash_match=sha(raw)==SIGNATURE)
                meta.pop('fallback',None)
                rows=candidate
                break
            except Exception as exc:
                meta['fallback']=type(exc).__name__+(' '+str(exc) if isinstance(exc,ValueError) else '')
                if attempt==0: time.sleep(1)
    else: meta['fallback']='Offline snapshot explicitly selected'
    save_csv(DATA/'district_year.csv',HEADER,sorted(rows))
    meta['dataset_sha256']=sha((DATA/'district_year.csv').read_bytes())
    (DATA/'provenance.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    print(meta['mode'],flush=True)
    return sorted(rows)
def pg_bin():
    if os.getenv('TESTDRIFT_PGBIN'):
        return Path(os.environ['TESTDRIFT_PGBIN'])
    if shutil.which('initdb') and shutil.which('postgres'):
        return Path(shutil.which('postgres')).parent
    base=Path(os.getenv('ProgramFiles','C:/Program Files'))/'PostgreSQL'
    choices=sorted(base.glob('*/bin/postgres.exe'),reverse=True)
    if choices:return choices[0].parent
    try:
        from importlib.util import find_spec
        spec=find_spec('pgserver')
        if spec:return Path(spec.origin).parent/'pginstall/bin'
    except ImportError:pass
    raise RuntimeError('No PostgreSQL binaries. Use TESTDRIFT_PGBIN or an authorised TESTDRIFT_DSN.')
def execute(rows):
    source=(DATA/'district_year.csv').read_bytes()
    sqlout=OUT/'sql'
    sqlout.mkdir(exist_ok=True,parents=True)
    prefix=(ROOT/'src/common.sql.in').read_text(encoding='utf8')
    vals=',\n'.join("  (%d, '%s', %d, %d)"%(y,d.replace("'","''"),p,t) for y,d,p,t,_ in rows)
    prefix=prefix.replace('{{VALUES}}',vals)
    manifest=[]
    def run_all(query,version):
        for file in sorted((ROOT/'sql').glob('*.sql')):
            text=prefix+'\n'+file.read_text(encoding='utf8').strip().rstrip(';')+'\n'
            final=ROOT/'sql'/'executable' / file.name
            final.parent.mkdir(exist_ok=True)
            final.write_bytes((text+';\n').encode())
            dest=sqlout/(file.stem+'.csv')
            start=time.perf_counter()
            entry={'id':file.stem,'engine':version,'run_utc':datetime.now(timezone.utc).isoformat(),
                   'sql':str(final.relative_to(ROOT).as_posix()),'sql_sha256':sha(final.read_bytes()),
                   'input_sha256':sha(source),'status':'FAILED'}
            try:
                result=query(text)
                parsed=list(csv.reader(io.StringIO(result)))
                if not parsed or not parsed[0]:raise RuntimeError('No column names returned')
                save_csv(dest,parsed[0],parsed[1:])
                entry.update(status='PASS',rows=len(parsed)-1,file=dest.relative_to(ROOT).as_posix(),
                             output_sha256=sha(dest.read_bytes()))
                print(file.stem, len(parsed)-1,flush=True)
            except Exception as exc:
                entry.update(error_type=type(exc).__name__)
                raise
            finally:
                entry['elapsed_ms']=round((time.perf_counter()-start)*1000,2)
                manifest.append(entry)
                (OUT/'sql_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    if os.getenv('TESTDRIFT_DSN'):
        import psycopg
        with psycopg.connect(os.environ['TESTDRIFT_DSN'],connect_timeout=8,autocommit=True) as c:
            c.read_only=True
            with c.transaction(),c.cursor() as cur:
                cur.execute('SET TRANSACTION READ ONLY')
                def query(text):
                    with cur.copy("COPY ("+text+") TO STDOUT WITH (FORMAT CSV, HEADER, ENCODING 'UTF8')") as stream:
                        return b''.join(bytes(x) for x in stream).decode('utf8')
                run_all(query,'PostgreSQL '+c.info.parameter_status('server_version'))
    else:
        # No local login, TCP listener, shared cluster or service changes are required.
        bin_dir=pg_bin()
        ext='.exe' if os.name=='nt' else ''
        pg=str(bin_dir/('postgres'+ext))
        init=str(bin_dir/('initdb'+ext))
        ver=subprocess.check_output([pg,'--version'],text=True).strip()
        with TemporaryDirectory(prefix='testdrift_') as tmp:
            cluster=Path(tmp)/'pg'
            subprocess.run([init,'-D',str(cluster),'-E','UTF8','--no-locale','--auth=reject'],
                           check=True,timeout=120,capture_output=True)
            def query(text):
                cmd=[pg,'--single','-D',str(cluster),'-j','-c','default_transaction_read_only=on','postgres']
                # Use COPY to stdout rather than writing a file on a database server.
                stmt="COPY ("+text+") TO STDOUT WITH (FORMAT CSV, HEADER);\n\n"
                p=subprocess.run(cmd,input=stmt,encoding='utf8',capture_output=True,timeout=60,check=True)
                if 'ERROR:' in p.stderr or 'FATAL:' in p.stderr:raise RuntimeError(p.stderr[:450])
                result=p.stdout.split('backend> ',1)[-1].split('backend>')[0]
                return result.strip()+'\n'
            run_all(query,ver)
    if len(manifest)!=10:raise RuntimeError('Expected ten result sets')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--offline',action='store_true',help='Use the verified CSV without internet')
    args=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    (OUT/'last_run.txt').write_text('INCOMPLETE. Ignore prior saved results until verification succeeds.\n')
    execute(acquire(args.offline))
    from analyse import analyse
    analyse(ROOT)
    from build_model import build
    build()
    (OUT/'last_run.txt').write_text('PASS | acquisition, PostgreSQL and independent Python checks\n')
    print('Core refresh passed. See outputs and data/provenance.json.')

