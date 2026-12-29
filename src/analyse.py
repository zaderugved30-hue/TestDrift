"""Independent calculations read the original counts. SQL exports serve as cross-checks."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

def analyse(root):
    out=root/'outputs'
    eda=out/'eda'
    eda.mkdir(exist_ok=True,parents=True)
    read=lambda s: pd.read_csv(out/'sql'/(s+'.csv'))
    d=pd.read_csv(root/'data/district_year.csv').sort_values(['fy_end','district']).reset_index(drop=True)
    key=['fy_end','district']
    def check(x,label):
        if not x:raise ValueError(label)
    check(len(d)==105 and not d.isna().any().any() and not d.duplicated(key).any(),'fact keys')
    check(len(read('10_exceptions'))==0 and read('01_controls').status.eq('PASS').all(),'data validation')
    d['tests_per_patient']=d.tests/d.patients
    g=d.groupby('district')
    for col,stem in [('patients','patient'),('tests','test')]:
        d[stem+'_growth']=g[col].pct_change(fill_method=None)
    d['added_tests']=g.tests.diff()
    d['volume_effect']=g.patients.diff()*g.tests_per_patient.shift()
    d['rate_effect']=d.patients*g.tests_per_patient.diff()
    d['divergent']=((d.patient_growth<0)&(d.test_growth>0)).astype(int)
    d['volume_rank']=d.groupby('fy_end').tests.rank(method='dense',ascending=False).astype(int)
    annual=d.groupby('fy_end')
    rates=annual.tests_per_patient
    q1=rates.transform('quantile',q=.25)
    q3=rates.transform('quantile',q=.75)
    d['iqr_flag']=(~d.tests_per_patient.between(q1-1.5*(q3-q1),q3+1.5*(q3-q1))).astype(int)
    a=annual[['patients','tests']].sum()
    a['weighted_rate']=a.tests/a.patients
    a['spearman_counts']=annual.apply(lambda x:x.patients.rank().corr(x.tests.rank()),include_groups=False)
    a['rate_excluding_mumbai_city']=d[d.district!='Mumbai City'].groupby('fy_end').apply(
        lambda x:x.tests.sum()/x.patients.sum(),include_groups=False)
    a['iqr_flags']=annual.iqr_flag.sum()
    a.to_csv(eda/'annual_profile.csv',float_format='%.8f')
    annual[['patients','tests','tests_per_patient']].describe().T.to_csv(eda/'statistics.csv',float_format='%.6f')
    d.to_csv(eda/'independent_panel.csv',index=False,float_format='%.8f')
    quality={'rows':len(d),'duplicate_keys':int(d.duplicated(key).sum()),'missing_by_field':d.isna().sum().to_dict(),
             'types':d.dtypes.astype(str).to_dict(),'baseline_nulls':'35 first-year values in each change field are intentional'}
    (eda/'field_profile.json').write_text(json.dumps(quality,indent=2))
    s=read('03_district_panel').sort_values(key).reset_index(drop=True)
    check(d[key].equals(s[key]),'key matching')
    for c in d.columns:
        if c not in key+['pdf_page']: np.testing.assert_allclose(d[c],s[c],atol=0.000001,rtol=0,equal_nan=True)
    np.testing.assert_allclose(a.weighted_rate,read('02_annual').weighted_rate,atol=.000001,rtol=0)
    check(len(read('04_annual_changes'))==70 and len(read('06_drivers'))==70,'comparison coverage')
    np.testing.assert_allclose(d.volume_effect+d.rate_effect,d.added_tests,atol=.01,rtol=0,equal_nan=True)
    check(d.tests.sum()==107684589,'test control')
    what=read('09_scenarios')
    check(len(what)==420,'scenario row count')
    np.testing.assert_allclose(what.projected_tests,what.tests*(1+what.assumed_growth),rtol=0,atol=.01)
    latest=d[d.fy_end==2024]
    flags=latest[latest.divergent==1].sort_values('added_tests',ascending=False)
    check(flags.district.tolist()==['Jalna','Nandurbar','Osmanabad'] and len(read('07_divergence'))==3,'flag identities')
    check(read('05_rankings').shape[0]==105 and read('08_rate_review').shape[0]==105,'export counts')
    navy,teal,amber,blue='#15314A','#008577','#CA5628','#426DC1'
    plt.rcParams.update({'font.size':11,'text.color':navy,'axes.labelcolor':navy,
                         'xtick.color':navy,'ytick.color':navy,'font.family':'DejaVu Sans'})
    def chart(title,kicker):
        fig,ax=plt.subplots(figsize=(10.8,5.8))
        fig.subplots_adjust(left=.15,bottom=.22,top=.78,right=.94)
        fig.text(.055,.92,kicker,fontsize=10,weight='bold',color=teal)
        fig.text(.055,.845,title,fontsize=18,weight='bold')
        fig.text(.055,.04,'Source   Maharashtra Public Health Department  /  Free laboratory services  /  March 2025, pp. 85–87',fontsize=9,color='#586F80')
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=7)
        ax.set_axisbelow(True)
        return fig,ax
    def save(fig,name):
        fig.savefig(eda/(name+'.png'),dpi=150)
        plt.close(fig)
    fig,ax=chart('Tests grew faster than reported patients','01    /    STATEWIDE CHANGE     •     FY 2021–22 = 100')
    ax.grid(axis='y',color='#E0E9ED')
    for col,label,c in [('tests','Tests',teal),('patients','Patients',blue)]:
        v=a[col]/a[col].iloc[0]*100
        ax.plot([0,1,2],v,marker='o',lw=3,color=c,label=label)
        for j in [1,2]:ax.annotate(f'{v.iloc[j]:.1f}',(j,v.iloc[j]),xytext=(0,9),textcoords='offset points',ha='center',color=c,weight='bold')
    ax.set_xticks([0,1,2],['2021–22','2022–23','2023–24'])
    ax.set_ylim(90,176)
    ax.set_ylabel('Index')
    ax.legend(frameon=False)
    save(fig,'01_growth')
    fig,ax=chart('Three districts reported more tests and fewer patients','02    /    DISTRICT GROWTH     •     FY 2023–24 AGAINST FY 2022–23')
    ax.axvline(0,color='#ABC0C9')
    ax.axhline(0,color='#ABC0C9')
    ax.scatter(latest.patient_growth,latest.test_growth,c=np.where(latest.divergent==1,amber,teal),s=53)
    for row in flags.itertuples():
        ax.annotate(row.district,(row.patient_growth,row.test_growth),xytext=(7,6),textcoords='offset points',color=amber,fontsize=10,weight='bold')
    ax.xaxis.set_major_formatter(PercentFormatter(1,0))
    ax.yaxis.set_major_formatter(PercentFormatter(1,0))
    ax.set_xlabel('Change in patients')
    ax.set_ylabel('Change in tests')
    save(fig,'02_divergence')
    fig,ax=chart('Nashik recorded the largest increase in test volume','03    /    TOP SIX DISTRICTS     •     ADDITIONAL TESTS IN FY 2023–24')
    top=latest.nlargest(6,'added_tests').sort_values('added_tests')
    ax.barh(top.district,top.volume_effect/1e5,color=teal,label='Patient count')
    ax.barh(top.district,top.rate_effect/1e5,left=top.volume_effect/1e5,color=blue,label='Tests per patient')
    ax.set_xlabel('Additional tests (lakh)')
    ax.legend(frameon=False,loc='lower right')
    save(fig,'03_drivers')
    fig,ax=chart('Mumbai City has a high rate and a small patient base','04    /    TESTS PER REPORTED PATIENT     •     EACH DOT IS ONE DISTRICT')
    for i,(yr,group) in enumerate(annual):
        ordered=group.sort_values('tests_per_patient')
        x=ordered.tests_per_patient
        ax.scatter(x,i+np.sin(np.arange(len(x))*2.4)*.11,c=np.where(ordered.iqr_flag==1,amber,teal),s=42,alpha=.82)
        ax.annotate('Mumbai City',(x.max(),i),xytext=(-4,14),ha='right',textcoords='offset points',color=amber,fontsize=10)
    ax.set_yticks([0,1,2],['2021–22','2022–23','2023–24'])
    ax.set_ylim(-.4,2.5)
    ax.set_xlabel('Tests per patient     /     Orange indicates an IQR review flag')
    ax.grid(axis='x',color='#E0E9ED')
    save(fig,'04_spread')
    print('Independent checks passed for 105 rows, 70 comparisons, 420 scenario rows and all three signals.')
if __name__=='__main__':analyse(Path(__file__).resolve().parents[1])

