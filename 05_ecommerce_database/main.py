"""Reproducible portfolio demo; all sample data are synthetic."""
from pathlib import Path
import numpy as np
import pandas as pd
from common import save
ROOT=Path(__file__).resolve().parent
rng=np.random.default_rng(42)
TITLE='E-Commerce Database Analysis'

import math
n=1200
df=pd.DataFrame({'session_id':np.arange(n)+1,'month':rng.choice(['2026-01','2026-02','2026-03','2026-04','2026-05','2026-06'],n),'utm_source':rng.choice(['organic','email','social','paid'],n),'variant':rng.choice(['A','B'],n),'product':rng.choice(['Shoes','Shirts','Bags'],n)})
df['viewed']=rng.binomial(1,.82,n)
df['added_to_cart']=df.viewed*rng.binomial(1,.34,n)
df['purchased']=df.added_to_cart*rng.binomial(1,np.where(df.variant=='A',.55,.63),n)
df['cross_sell']=df.purchased*rng.binomial(1,.22,n)
ab=df.groupby('variant').purchased.agg(['sum','count','mean'])
p=ab['sum'].sum()/ab['count'].sum()
z=(ab.loc['B','mean']-ab.loc['A','mean'])/max(1e-12,math.sqrt(p*(1-p)*(1/ab.loc['A','count']+1/ab.loc['B','count'])))
pval=math.erfc(abs(z)/math.sqrt(2))
save(ROOT,TITLE,'Synthetic visitor sessions • funnel and A/B conversion comparison',df,{'Visits':len(df),'Conversion':f'{df.purchased.mean():.1%}','B minus A':f'{(ab.loc["B","mean"]-ab.loc["A","mean"])*100:+.1f} pp','A/B p-value':f'{pval:.3f}'},[('Conversion funnel',pd.Series({'Sessions':len(df),'Product view':df.viewed.sum(),'Cart':df.added_to_cart.sum(),'Purchase':df.purchased.sum()}),'bar','Sessions'),('Monthly purchase rate',df.groupby('month').purchased.mean()*100,'line','Percent')],['SELECT variant, COUNT(*) AS sessions, AVG(purchased) AS conversion FROM records GROUP BY variant','SELECT utm_source, COUNT(*) AS visits, AVG(purchased) AS conversion FROM records GROUP BY utm_source'],['Visits = COUNTROWS(records)','Purchases = SUM(records[purchased])','Conversion = DIVIDE([Purchases],[Visits])'])

