"""Shared portable dashboard and output utilities. Each demo uses synthetic data."""
from pathlib import Path
import sqlite3, json, html
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def save(root, title, subtitle, df, kpis, charts, queries, measures):
    root=Path(root); out=root/'outputs'; out.mkdir(exist_ok=True)
    (root/'sql').mkdir(exist_ok=True); (root/'powerbi').mkdir(exist_ok=True)
    df.to_csv(out/'data.csv',index=False)
    with sqlite3.connect(out/'data.sqlite') as con:
        df.to_sql('records',con,if_exists='replace',index=False)
        qout=[]
        for q in queries:
            qout.append(q.rstrip(';')+';')
            pd.read_sql_query(q,con)
    (root/'sql'/'queries.sql').write_text('-- SQLite: run against outputs/data.sqlite\n'+'\n\n'.join(qout),encoding='utf-8')
    (root/'powerbi'/'measures.dax').write_text('-- Name your imported table records. Create each measure separately.\n'+'\n'.join(measures),encoding='utf-8')
    (root/'powerbi'/'import.pq').write_text('let\n Source = Csv.Document(File.Contents("C:/REPLACE/outputs/data.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),\n Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true])\nin Headers\n',encoding='utf-8')
    (root/'powerbi'/'README.md').write_text('''# Power BI import kit
This is not a native PBIX file. The HTML/PNG in outputs is an actual rendered demo dashboard, not a screenshot of Power BI Desktop.
1. Open Power BI Desktop > Get Data > Text/CSV and select outputs/data.csv.
2. Name the table records, inspect data types and set numeric/date types appropriately. Alternatively adapt import.pq in Power Query Advanced Editor to your absolute path.
3. Create each measure in measures.dax separately with New measure.
4. Add card visuals for the measures and bar/line visuals with the same axes shown in the demo screenshot. Use the CSV columns as fields.
5. Save the report as a PBIX locally if required.
All records are synthetic. Do not treat the values as historical project or workplace data.
''',encoding='utf-8')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.facecolor':'#ffffff','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#d9e0ec','axes.labelcolor':'#26364b','xtick.color':'#45546b','ytick.color':'#45546b'})
    chart_html=[]
    for i,(heading,values,kind,ylabel) in enumerate(charts,1):
        values=pd.Series(values)
        fig,ax=plt.subplots(figsize=(6.9,3.1),dpi=130)
        if kind=='line': ax.plot(range(len(values)),values.values,color='#167c80',marker='o',linewidth=2.3); ax.fill_between(range(len(values)),values.values,alpha=.10,color='#167c80'); ax.set_xticks(range(len(values)),[str(x) for x in values.index],rotation=25,ha='right')
        else: ax.barh([str(x) for x in values.index],values.values,color='#167c80'); ax.invert_yaxis()
        ax.set_ylabel(ylabel if kind=='line' else ''); ax.set_xlabel(ylabel if kind!='line' else '')
        ax.grid(axis='y' if kind=='line' else 'x',alpha=.15)
        fig.tight_layout(); f=out/f'chart_{i}.png'; fig.savefig(f,bbox_inches='tight',facecolor='white'); plt.close(fig)
        chart_html.append(f'<section class="panel"><h2>{html.escape(heading)}</h2><img src="chart_{i}.png" alt="{html.escape(heading)}"></section>')
    cards=''.join(f'<section class="kpi"><span>{html.escape(str(k))}</span><strong>{html.escape(str(v))}</strong></section>' for k,v in kpis.items())
    table=df.head(12).to_html(index=False,escape=True,classes='data',border=0,float_format=lambda x:f'{x:.3f}')
    page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+html.escape(title)+'''</title><style>
*{box-sizing:border-box}body{margin:0;background:#f0f4f9;color:#14283f;font:15px system-ui,Segoe UI,sans-serif}.wrap{max-width:1440px;margin:auto;padding:28px 35px}.mast{background:#132f49;color:white;padding:25px 28px;border-radius:16px;display:flex;align-items:center;justify-content:space-between;gap:22px}h1{font-size:29px;line-height:1.12;margin:8px 0 6px;letter-spacing:-.6px}.tag{font-size:11px;font-weight:700;letter-spacing:1.6px;color:#8fe1db}.sub{color:#d4e1ee;font-size:14px;max-width:920px}.stamp{font-size:12px;color:#d5e6ed;white-space:nowrap;text-align:right}.kpis,.charts{display:grid;gap:15px;margin-top:18px}.kpis{grid-template-columns:repeat(auto-fit,minmax(180px,1fr))}.charts{grid-template-columns:repeat(2,minmax(0,1fr))}.kpi,.panel{background:white;border:1px solid #dce5ef;border-radius:13px;padding:16px 19px;box-shadow:0 3px 9px #17344d09}.kpi span{display:block;color:#52687d;font-size:13px;margin-bottom:8px}.kpi strong{font-size:29px;letter-spacing:-.6px;color:#125b63}.panel h2{font-size:17px;margin:0 0 4px}.panel img{width:100%;display:block}.details{margin-top:18px}.tablewrap{overflow:auto}.data{border-collapse:collapse;width:100%;font-size:12px;white-space:nowrap}.data th,.data td{text-align:left;padding:9px 11px;border-bottom:1px solid #e8eef5}.data th{background:#eef4f8;color:#35506a}input{border:1px solid #cdd9e5;border-radius:7px;padding:8px 10px;margin:8px 0 12px;min-width:220px}footer{color:#556779;font-size:12px;margin:18px 0;text-align:center}@media(max-width:850px){.charts{grid-template-columns:1fr}.wrap{padding:14px}.mast{display:block}.stamp{text-align:left;margin-top:10px}}
</style></head><body><div class="wrap"><header class="mast"><div><div class="tag">PORTFOLIO DEMONSTRATION</div><h1>'''+html.escape(title)+'''</h1><div class="sub">'''+html.escape(subtitle)+'''</div></div><div class="stamp">SYNTHETIC DEMO DATA<br>Reproducible reference build</div></header><div class="kpis">'''+cards+'''</div><div class="charts">'''+''.join(chart_html)+'''</div><section class="panel details"><h2>Inspect sample records</h2><input id="filter" placeholder="Filter visible rows" aria-label="Filter sample records"><div class="tablewrap">'''+table+'''</div></section><footer>Generated reference implementation • Demonstration only; not original project evidence or production telemetry.</footer></div><script>document.getElementById('filter').addEventListener('input',e=>{let q=e.target.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(r=>r.hidden=!r.innerText.toLowerCase().includes(q));});</script></body></html>'''
    (out/'dashboard.html').write_text(page,encoding='utf-8')
    (out/'metrics.json').write_text(json.dumps({str(k):str(v) for k,v in kpis.items()},indent=2))
    assert len(df)>0 and len(charts)>0 and all(v is not None for v in kpis.values())
    print(title, len(df),'rows',kpis)
