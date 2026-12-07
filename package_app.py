"""Assemble an allowlisted application ZIP with the original CSVs."""
from pathlib import Path
import zipfile
import json
from data import load_data, quality_summary

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"data" if (ROOT/"data").is_dir() else ROOT.parent/"dataset"
OUT=(ROOT if SOURCE==ROOT/"data" else ROOT.parent)/"dist"
OUT.mkdir(exist_ok=True)
allowed=["app.py","data.py","timeseries_analysis.py","test_timeseries_analysis.py","requirements.txt","README.md","test_app.py","assets/style.css","assets/topojson/world_110m.json","THIRD_PARTY_NOTICES.txt","PLOTLY-LICENSE.txt","ABOUT.md","package_app.py"]
with zipfile.ZipFile(OUT/"COVID-19-Policy-and-Outcomes-Dashboard.zip","w",zipfile.ZIP_DEFLATED) as archive:
    for path in allowed:
        archive.write(ROOT/path,path)
    for name in ["OxCGRT_summary20200520.csv","country-and-continent.csv"]:
        archive.write(SOURCE/name,"data/"+name)
    archive.writestr("data/snapshot-audit.json",json.dumps(quality_summary(load_data(SOURCE)),indent=2))
with zipfile.ZipFile(OUT/"COVID-19-Policy-and-Outcomes-Dashboard.zip") as archive:
    assert archive.testzip() is None
    assert all(not name.endswith((".pkl",".token",".pyc")) for name in archive.namelist())
    print(archive.namelist())
print(json.dumps(quality_summary(load_data(SOURCE)),indent=2))
