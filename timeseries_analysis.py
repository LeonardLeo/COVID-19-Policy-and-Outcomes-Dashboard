"""Analyse historical reporting coverage and signed daily changes without imputation."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from data import load_data,METRICS
ROOT=Path(__file__).resolve().parent
def daily_changes(frame):
    f=frame.sort_values(["CountryCode","Date"]).copy()
    g=f.groupby("CountryCode")
    consecutive=g.Date.diff().eq(pd.Timedelta(days=1))
    for c in ["ConfirmedCases","ConfirmedDeaths"]:
        f[c+"_daily"]=g[c].diff().where(consecutive)
    return f
def coverage(frame):
    return frame.groupby("Date")[list(METRICS)].count()
def lag_association(f,lag):
    # Compare stringency on issue date with later signed cases change, matching exact dates.
    if lag<0:raise ValueError("Lag must be nonnegative")
    policy=f[["CountryCode","Date","StringencyIndex"]].copy()
    policy.Date=policy.Date+pd.Timedelta(days=lag)
    joined=f[["CountryCode","Date","ConfirmedCases_daily"]].merge(policy,on=["CountryCode","Date"],validate="one_to_one").dropna()
    # Negative revisions are retained in the audit, but excluded from the descriptive association.
    joined=joined.loc[joined.ConfirmedCases_daily>=0]
    values=[]
    for _,g in joined.groupby("CountryCode"):
        if len(g)>=14 and g.StringencyIndex.nunique()>1 and g.ConfirmedCases_daily.nunique()>1:
            values.append(float(spearmanr(g.StringencyIndex,g.ConfirmedCases_daily).statistic))
    return {"lag_days":lag,"eligible_countries":len(values),"median_country_rho":float(np.median(values)) if values else None}
def run():
    f=load_data(ROOT/"data");d=daily_changes(f);c=coverage(d)
    out=ROOT/"results-analysis";out.mkdir(exist_ok=True)
    q={"records":len(f),"country_codes":int(f.CountryCode.nunique()),"days":int(f.Date.nunique()),"daily_coverage":{col:{"minimum":int(c[col].min()),"maximum":int(c[col].max())} for col in METRICS},"daily_changes":{},"lag_associations":[lag_association(d,lag) for lag in (0,7,14)]}
    for col in ["ConfirmedCases_daily","ConfirmedDeaths_daily"]:
        v=d[col].dropna();q["daily_changes"][col]={"observations":len(v),"negative_corrections":int(v.lt(0).sum()),"zero_changes":int(v.eq(0).sum())}
    c.to_csv(out/"daily_coverage.csv")
    fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True);c.rename(columns=METRICS).plot(ax=ax);ax.set(title="Daily reporting coverage by indicator",ylabel="Country codes with a reported value",xlabel="Date");ax.legend(fontsize=8);fig.savefig(out/"reporting_coverage.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True)
    neg=d.assign(case_revision=d.ConfirmedCases_daily.lt(0),death_revision=d.ConfirmedDeaths_daily.lt(0)).groupby("Date")[["case_revision","death_revision"]].sum();neg.rename(columns={"case_revision":"Cases","death_revision":"Deaths"}).plot(ax=ax);ax.set(title="Negative daily changes in cumulative reports",ylabel="Country codes with a negative change",xlabel="Date");fig.savefig(out/"reporting_corrections.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True)
    for country in ["GBR","ITA","USA"]:
        v=d.loc[d.CountryCode.eq(country)].set_index("Date").ConfirmedCases_daily.asfreq("D");ax.plot(v.index,v.rolling(7,min_periods=7).mean(),label=country)
    ax.set(title="Seven-day mean of reported daily case changes",ylabel="Signed reported changes (not infection incidence)",xlabel="Date");ax.legend();fig.savefig(out/"country_trends.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5),constrained_layout=True)
    rows=[r for r in q["lag_associations"] if r["median_country_rho"] is not None]
    ax.bar([str(r["lag_days"]) for r in rows],[r["median_country_rho"] for r in rows],color="#246953");ax.axhline(0,color="#777");ax.set(title="Descriptive within-country policy associations",xlabel="Lag in days",ylabel="Median Spearman rho",ylim=(-1,1));fig.savefig(out/"policy_associations.png",dpi=160);plt.close(fig)
    (out/"summary.json").write_text(json.dumps(q,indent=2,allow_nan=False)+"\n");print(json.dumps(q,indent=2,allow_nan=False))
if __name__=="__main__":run()
