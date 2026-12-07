# COVID-19 Policy and Outcomes Dashboard

An interactive historical policy and reported-outcome explorer using the OxCGRT snapshot from March to May 2020. The application makes the historical data explorable with an indicator selector, date selector, geographical filter, country comparison chart and sortable country observations.

## Dashboard preview

![Desktop dashboard](browser-review/desktop.jpg)

[Regional filter preview](browser-review/filter.jpg) · [Mobile layout](browser-review/mobile.jpg)

## Run the application

Extract the ZIP, open a terminal in the extracted folder, and create an environment:

```bash
python -m venv .venv
```

Activate it using `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` in macOS/Linux. Then run:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8050 in a browser. The geographical map uses bundled Plotly.js v2.35.2 world topology. No API key, token or external map service is required. The map asset is attributed in THIRD_PARTY_NOTICES.txt; the country table remains authoritative for reported coverage where a historical country code has no polygon at this map resolution. The application reads CSVs directly rather than loading precomputed Python objects.

## Data treatment

The original snapshot is retained without changing missing values. Dates and numeric fields are validated; country/date duplicates cause an explicit error. The country lookup is reduced to one mapping per country code; ambiguous mappings are labelled Multiple regions, while unmapped countries remain visible. Cases and deaths are cumulative reported counts. The two policy indicators are ordinal scores and the stringency index is a composite measure. The application does not calculate a misleading global sum of policy scores or claim causal effects.

## Verified data coverage

The supplied source contains 14,013 country-date records for 173 country codes, from 1 March to 20 May 2020. The five indicators include missing reported values, which are deliberately retained rather than imputed. At the final snapshot date, confirmed cases were available for 171 of 173 country codes.

## Extended time-series analysis

Run `python timeseries_analysis.py` to generate reporting coverage, negative reporting revisions, country-level rolling trends and within-country policy associations at lags of 0, 7 and 14 days. A daily change is calculated only when both consecutive calendar-day reports are available. Negative changes are retained in the audit and rolling trends; they are excluded from the descriptive policy correlation. A seven-day rolling average requires seven observed daily changes.

Associations compare country-specific rank correlations rather than pooling all countries, and require at least 14 eligible observations and variation in both variables. Reporting delays, changing testing, epidemic dynamics and policy timing confound interpretation. The lag comparisons are descriptive and do not establish policy effectiveness.

## Application verification

The [browser validation run](https://github.com/LeonardLeo/Data-Exploration-and-Visualization-Coursework-2/actions/runs/47703238513) passed all five original-data tests, extracted and launched the packaged application, switched the indicator and regional filters, verified rendered choropleth country shapes with external requests blocked, and checked for horizontal overflow at 1440 px and 390 px. Actual desktop and mobile screenshots are included in the workflow artifacts. The original snapshot and region mapping remain unchanged.

## Validation

```bash
python -m unittest -v test_app
```

The tests use the actual supplied historical data, check all five indicators, ensure missing reports remain missing, verify empty filters and check the application routes. The package is assembled by a strict allowlist. The package contains only the application, source data, dependencies, tests and required geographical assets.

Data source: Oxford COVID-19 Government Response Tracker (OxCGRT), historical snapshot from March to May 2020. Consult the [OxCGRT project](https://www.bsg.ox.ac.uk/research/covid-19-government-response-tracker) and its applicable source-data terms before public redistribution. This historical application is not current public-health surveillance.

## Extended analytical findings

The [verified time-series execution](https://github.com/LeonardLeo/COVID-19-Policy-and-Outcomes-Dashboard/actions/runs/47789643392) passed seven tests. Across 81 days and 173 country codes, daily case/death reporting coverage ranged from 42 to 171 countries; policy indicators had 173 reported values per day.

There were 11,574 eligible consecutive-day changes for each cumulative outcome, eight negative case changes and no negative death changes in this snapshot.

| Policy lag | Countries eligible | Median within-country Spearman rho |
| ---: | ---: | ---: |
| 0 days | 169 | 0.3044 |
| 7 days | 169 | 0.2988 |
| 14 days | 168 | 0.2593 |

These descriptive associations are consistent with joint changes in policies and reporting through the early pandemic. They do not identify the effect of policies on infections or deaths.
