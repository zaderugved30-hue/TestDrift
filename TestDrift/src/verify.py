"""Offline checks. No network or server connection used."""
import json, csv, hashlib, unittest, math
from pathlib import Path
from run import ROOT,validate
from zipfile import ZipFile
from xml.etree import ElementTree as ET
def changes(rows,index,value):
    result=rows[:]
    line=list(result[0])
    line[index]=value
    result[0]=tuple(line)
    return result
class Verification(unittest.TestCase):
    def test_inputs(self):
        with (ROOT/'data/district_year.csv').open() as f:
            rows=[(int(y),d,int(p),int(t),int(s)) for y,d,p,t,s in list(csv.reader(f))[1:]]
        validate(rows)
        for bad in [rows[1:],rows+[rows[0]],changes(rows,2,None),changes(rows,2,0),
                    changes(rows,3,-1),changes(rows,0,2020),changes(rows,1,' ')]:
            with self.assertRaises(ValueError):validate(bad)
    def test_exports(self):
        m=json.loads((ROOT/'outputs/sql_manifest.json').read_text())
        self.assertEqual(len(m),10)
        self.assertEqual([r['rows'] for r in m],[3,3,105,70,105,70,3,105,420,0])
        for r in m:
            self.assertEqual(r['status'],'PASS')
            for f,ck in [(r['sql'],'sql_sha256'),(r['file'],'output_sha256'),('data/district_year.csv','input_sha256')]:
                self.assertEqual(hashlib.sha256((ROOT/f).read_bytes()).hexdigest(),r[ck])
    def test_bi_bindings(self):
        path=ROOT/'PowerBI'
        model=json.loads((path/'TestDrift.SemanticModel/model.bim').read_text(encoding='utf8'))['model']
        names={t['name']:{x['name'] for x in t['columns']+t.get('measures',[])} for t in model['tables']}
        pages=list(path.rglob('page.json'))
        self.assertEqual(len(pages),4)
        for page in pages:
            p=json.loads(page.read_text(encoding='utf8'))
            self.assertEqual(p['name'],page.parent.name)
            boxes=[]
            for f in page.parent.rglob('visual.json'):
                d=json.loads(f.read_text(encoding='utf8'))
                for b in d['visual']['query']['queryState'].values():
                    for ref in b['projections']:
                        tab,field=ref['queryRef'].split('.',1)
                        self.assertIn(field,names[tab])
                x,y,w,h=[d['position'][k] for k in ('x','y','width','height')]
                self.assertTrue(x>=0 and y>=0 and x+w<=p['width'] and y+h<=p['height'])
                self.assertTrue(all(x+w<=a or a+c<=x or y+h<=b or b+e<=y for a,b,c,e in boxes))
                boxes.append((x,y,w,h))
            self.assertGreaterEqual(len(boxes),8)
    def test_3d_source_and_geometry(self):
        m=json.loads((ROOT/'PowerBI/TestDrift.SemanticModel/model.bim').read_text(encoding='utf8'))['model']
        vectors=[]
        lines=m['tables'][0]['partitions'][0]['source']['expression']
        self.assertEqual(len(lines[1:-1]),105)
        for line in lines[1:-1]:
            row=json.loads('['+line.strip().rstrip(',')[1:-1]+']')
            if row[1]!='2023-24':
                self.assertEqual(row[-3:],[None]*3)
                continue
            x,y,z=row[-3:]
            vectors.append((x,y,z))
            for yaw in range(0,360,15):
                a=math.radians(yaw)
                xp=x*math.cos(a)-z*math.sin(a)
                depth=x*math.sin(a)+z*math.cos(a)
                for angle in range(-90,91,15):
                    b=math.radians(angle)
                    yp=y*math.cos(b)-depth*math.sin(b)
                    zp=y*math.sin(b)+depth*math.cos(b)
                    self.assertAlmostEqual(xp*xp+yp*yp+zp*zp,x*x+y*y+z*z)
        self.assertEqual(len(vectors),35)
        for axis in zip(*vectors):
            self.assertEqual((min(axis),max(axis)),(-1,1))
    def test_excel(self):
        with ZipFile(ROOT/'outputs/excel/TestDrift.xlsx') as z:
            self.assertIsNone(z.testzip())
            s=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            for i,(n,t) in enumerate([(7990886,27579325),(9734194,35184555),(11005226,44920709)],8):
                for c,a in [('C',n),('D',t),('H',0),('I',0)]:
                    v=s.find('.//{*}c[@r="'+c+str(i)+'"]/{*}v')
                    self.assertIsNotNone(v)
                    self.assertEqual(float(v.text),a)
            for i in range(1,4):
                self.assertFalse(ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).findall('.//{*}c[@t="e"]'))
if __name__=='__main__':unittest.main(verbosity=2)

