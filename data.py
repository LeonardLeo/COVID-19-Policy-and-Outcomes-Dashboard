"""Load the original OxCGRT snapshot without imputing unreported observations."""
from pathlib import Path
import pandas as pd

METRICS = {
    "ConfirmedCases": "Confirmed cases (cumulative)",
    "ConfirmedDeaths": "Confirmed deaths (cumulative)",
    "StringencyIndex": "Stringency index (0–100)",
    "School closing": "School closing (ordinal policy score)",
    "Stay at home requirements": "Stay-at-home requirements (ordinal policy score)",
}
REQUIRED = ["CountryName", "CountryCode", "Date", *METRICS]


def load_data(data_dir: Path) -> pd.DataFrame:
    raw = pd.read_csv(data_dir / "OxCGRT_summary20200520.csv", encoding="utf-8-sig",
                      dtype={"CountryCode": str, "Date": str})
    if not set(REQUIRED).issubset(raw.columns):
        raise ValueError("Required historical snapshot columns are missing.")
    frame = raw[REQUIRED].copy()
    if frame[["CountryName", "CountryCode", "Date"]].isna().any().any():
        raise ValueError("Missing country or date keys.")
    frame["Date"] = pd.to_datetime(frame["Date"], format="%Y%m%d", errors="raise")
    if frame.duplicated(["CountryCode", "Date"]).any():
        raise ValueError("Repeated country/date keys; review source before continuing.")
    for col in METRICS:
        frame[col] = pd.to_numeric(frame[col], errors="raise")
    for col in ("ConfirmedCases", "ConfirmedDeaths"):
        if frame[col].lt(0).any():
            raise ValueError("Negative cumulative counts in source.")
    if not frame["StringencyIndex"].dropna().between(0,100).all():
        raise ValueError("Stringency index outside 0–100.")
    for col, maximum in (("School closing",3),("Stay at home requirements",3)):
        values=frame[col].dropna()
        if not values.between(0,maximum).all() or not values.mod(1).eq(0).all():
            raise ValueError(f"Invalid ordinal scores: {col}")
    lookup = pd.read_csv(data_dir / "country-and-continent.csv", dtype=str)
    lookup = lookup.dropna(subset=["CountryCode","Continent_Name"])
    regions=lookup.groupby("CountryCode")["Continent_Name"].agg(
        lambda v: v.iloc[0] if v.nunique()==1 else "Multiple regions")
    frame["Region"] = frame["CountryCode"].map(regions).fillna("Unmapped")
    return frame.sort_values(["CountryCode","Date"]).reset_index(drop=True)


def slice_view(frame, metric, date, region, countries):
    if metric not in METRICS:
        raise ValueError("Unknown indicator.")
    subset=frame if region=="All regions" else frame.loc[frame.Region.eq(region)]
    snap=subset.loc[subset.Date.eq(pd.Timestamp(date))].copy()
    observed=snap.loc[snap[metric].notna()]
    selected=subset.loc[subset.CountryCode.isin(countries or [])].copy()
    return snap, observed, selected


def quality_summary(frame):
    return {"rows":int(len(frame)), "country_codes":int(frame.CountryCode.nunique()),
            "date_start":frame.Date.min().date().isoformat(),
            "date_end":frame.Date.max().date().isoformat(),
            "duplicate_country_dates":int(frame.duplicated(["CountryCode","Date"]).sum()),
            "missing_by_metric":{k:int(frame[k].isna().sum()) for k in METRICS},
            "ambiguous_region_codes":int(frame.loc[frame.Region.eq("Multiple regions"),"CountryCode"].nunique())}
