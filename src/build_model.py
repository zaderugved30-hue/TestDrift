"""Make Power BI's import snapshot deterministic and portable. No external paths in M."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BI=ROOT/'PowerBI'
def save(p,o):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def table(name,cols,rows,measures=()):
    def lit(x):
        if x in ('',None):return 'null'
        if isinstance(x,str):return json.dumps(x)
        return str(x)
    fields=', '.join(k+' = '+{'int64':'Int64.Type','string':'text','double':'nullable number'}[v] for k,v in cols.items())
    values=',\n'.join('    {'+', '.join(map(lit,row))+'}' for row in rows)
    expr='#table(type table ['+fields+'], {\n'+values+'\n})'
    obj={'name':name,'columns':[{'name':k,'dataType':v,'sourceColumn':k,'summarizeBy':'none'} for k,v in cols.items()],
         'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':expr.splitlines()}}]}
    if measures:obj['measures']=[{'name':k,'expression':e,'formatString':fmt} for k,e,fmt in measures]
    return obj
def build():
    panel=list(csv.DictReader((ROOT/'outputs/sql/03_district_panel.csv').open(encoding='utf8')))
    if len(panel)!=105: raise ValueError('Expected the entire panel')
    data=[]
    fields={'District':'string','FiscalYear':'string','Patients':'int64','Tests':'int64','PriorP':'double','PriorT':'double',
            'VolumePart':'double','RatePart':'double','Divergent':'int64','IQRReview':'int64',
            'X0':'double','Y0':'double','Z0':'double'}
    # Fixed FY 2023-24 cube. Compute the scale once so highlighting one district never changes it.
    metrics=['patient_growth','test_growth','tests_per_patient']
    limits={}
    for field in metrics:
        values=[float(r[field]) for r in panel if r['fy_end']=='2024']
        limits[field]=min(values),max(values)
    def axis(row,field):
        lo,hi=limits[field]
        if row['fy_end']!='2024':return None
        return round(2*(float(row[field])-lo)/(hi-lo)-1,10) if hi>lo else 0
    fy={2022:'2021-22',2023:'2022-23',2024:'2023-24'}
    def numeric(row,key):return float(row[key]) if row[key] else None
    for row in panel:
        data.append([row['district'],fy[int(row['fy_end'])],int(row['patients']),int(row['tests']),
                    *[numeric(row,k) for k in ('prior_patients','prior_tests','volume_effect','rate_effect')],
                    int(row['divergent']),int(row['iqr_flag']),*[axis(row,k) for k in metrics]])
    num='#,0;-#,0;0'
    pct='0.0%;-0.0%;0.0%'
    m=[('Test series',"SUM('Lab'[Tests])",num),('Patient series',"SUM('Lab'[Patients])",num)]
    def selected(title,col):
        m.append((title,'''VAR yr = SELECTEDVALUE('Period'[FY], "2023-24") RETURN CALCULATE(SUM('Lab'['''+col+''']), 'Lab'[FiscalYear] = yr)''',num))
    for name,col in [('Test volume','Tests'),('Reported patients','Patients'),('Previous patients','PriorP'),('Previous tests','PriorT'),
                     ('Patient count effect','VolumePart'),('Rate effect','RatePart'),('Divergence flags','Divergent'),('IQR flags','IQRReview')]:
        selected(name,col)
    m += [('Tests per patient','DIVIDE([Test volume],[Reported patients])','0.00'),
          ('Patient growth','DIVIDE([Reported patients]-[Previous patients],[Previous patients])',pct),
          ('Test growth','DIVIDE([Test volume]-[Previous tests],[Previous tests])',pct),
          ('Added tests','IF(NOT ISBLANK([Previous tests]),[Test volume]-[Previous tests])',num),
          ('Incremental tests',"""[Test volume] * SELECTEDVALUE('Scenario'[Growth],0)""",num),
          ('Projected tests','[Test volume]+[Incremental tests]',num),
          ('Review reason','IF([Divergence flags]>0, "Divergence", IF([IQR flags]>0, "Rate outlier", BLANK()))',''),
          ('Flagged change','IF([Divergence flags]>0,[Added tests])',num),
          ('Review base','IF([Divergence flags]+[IQR flags]>0,[Reported patients])',num)]
    # Orthographic 3D projection. Rotation and tilt selectors are disconnected.
    yaw="VAR a = SELECTEDVALUE('Orbit'[Degrees],0) * PI() / 180 "
    pitch="VAR b = SELECTEDVALUE('Tilt'[Degrees],0) * PI() / 180 "
    xyz="VAR vx = MAX('Lab'[X0]) VAR vy = MAX('Lab'[Y0]) VAR vz = MAX('Lab'[Z0]) "
    m += [('Projected X',yaw+xyz+"RETURN IF(HASONEVALUE('Lab'[District]), vx*COS(a)-vz*SIN(a))",'0.00'),
          ('Projected Y',yaw+pitch+xyz+"VAR depthValue = vx*SIN(a)+vz*COS(a) RETURN IF(HASONEVALUE('Lab'[District]), vy*COS(b)-depthValue*SIN(b))",'0.00')]
    tables=[table('Lab',fields,data,m),table('Period',{'FY':'string'},[[y] for y in fy.values()]),
            table('Scenario',{'Growth':'double'},[[0],[.05],[.1],[.15]]),
            table('Orbit',{'Degrees':'int64'},[[n] for n in range(0,360,15)]),
            table('Tilt',{'Degrees':'int64'},[[n] for n in range(-90,91,15)])]
    tables[2]['columns'][0]['formatString']='0%'
    for measure in tables[0]['measures']:
        if not measure.get('formatString'):measure.pop('formatString',None)
    model={'name':'TestDrift','compatibilityLevel':1601,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3',
            'sourceQueryCulture':'en-US','tables':tables,
            'annotations':[{'name':'PBI_QueryOrder','value':'["Lab","Period","Scenario","Orbit","Tilt"]'}]}}
    save(BI/'TestDrift.SemanticModel'/'model.bim',model)
if __name__=='__main__':build()

