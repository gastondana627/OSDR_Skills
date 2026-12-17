---
name: osdr-radlab-api
description: Query NASA OSDR RadLab space radiation dosimetry telemetry via the public RadLab Data API (absorbed dose rate, flux, dose equivalent rate, altitude, latitude, longitude across ISS SPACEDOS, Lidal, DosTel, REM, TriTel, Liulin, LRO CRaTER, Mars MSL-RAD, TGO Liulin-MO, and BioSentinel BPD). Redirects out-of-scope biology/RNA-seq/OSD queries to OSDR BioData API, environmental telemetry (temperature, humidity, CO2) to EDA, astronaut medical records to NLSP/LSDA/LSAH, biospecimens to NBISC, and microbial isolates to SMCC.
metadata:
  version: "1.0.0"
  resource: "https://visualization.osdr.nasa.gov/radlab/api"
---

# OSDR RadLab Data API Skill (`osdr-radlab-api`)

Translate natural-language questions about space radiation dosimetry into valid HTTPS `GET` requests against the public NASA OSDR RadLab Data API (`https://visualization.osdr.nasa.gov/radlab/api` - no API key, no login).

## 1. Scope Gate (Check First - Before Any API Call)

If the user asks about any system below, state in the **first sentence** that it is outside RadLab, give the exact link, and make **zero** `/radlab/api` calls:

- **Biological omics, RNA-seq, differential expression, mice/plants/microbes, `OSD-###` / `GLDS-###`:** Redirect to the OSDR Biological Data API (`https://visualization.osdr.nasa.gov/biodata/api/`) or the `osdr-biodata-api` skill.
- **Cabin environmental telemetry (temperature, humidity, CO2, pressure):** Redirect to the OSDR Environmental Data Application (`https://visualization.osdr.nasa.gov/eda/`).
- **Human astronaut clinical / medical / longitudinal records:** Redirect to NASA Life Sciences Portal / LSDA / LSAH (`https://nlsp.nasa.gov/`).
- **Physical biospecimens:** Redirect to NASA Biological Institutional Scientific Collection (`https://science.nasa.gov/biological-physical/data/osdr/nbisc/`).
- **Microbial isolates:** Redirect to Space Microbial Culture Collection (`https://science.nasa.gov/biological-physical/data/osdr/smcc/`).

Full scope details: `references/scope.md`.

## 2. Two Mutually Exclusive Query Modes

The RadLab API base URL is `https://visualization.osdr.nasa.gov/radlab/api`.

**NEVER mix Mode A (`column=value` / bare columns) with Mode B (`query=...`) in the same URL.** Mixing them returns `HTTP 500: Mixture of 'column=value' and 'query=...' syntax`.

### Mode A - Key-Value Filtering (Default for Most Queries)
- Combine filters with `&`, OR-alternatives with `|`, and bare column names to select extra outputs.
- Always include at least one data/output column (e.g., `&absorbed_dose_rate`); omitting columns returns `HTTP 500: No columns specified`.
- Always bound `timestamp` (narrow window first, e.g. 10 min to 24 h) so responses stay fast and small.

```text
https://visualization.osdr.nasa.gov/radlab/api?spacecraft=ISS&instrument_id=SPACEDOS02A-S01-2020&timestamp%3E=2020-11-04T00%3A00&timestamp%3C=2020-11-04T00%3A05&absorbed_dose_rate&flux&format=csv
```

### Mode B - Boolean `query=` Expressions (For Complex Logic / Multi-Condition OR)
- Pass the full filter expression in `query=...` with **UPPERCASE** `AND`, `OR`, `NOT` operators.
- Pass requested data/context columns via `&columns=col1,col2` (never bare `&col1`).

```text
https://visualization.osdr.nasa.gov/radlab/api?query=(spacecraft=ISS)%20AND%20(timestamp%3E=2020-11-04T00%3A00)%20AND%20(timestamp%3C=2020-11-04T00%3A01)&columns=absorbed_dose_rate,flux&format=json
```

## 3. Critical URL & API Rules (Verified Live)

1. **Always use `curl -g`** if fetching from shell (prevents globbing on parentheses/brackets), or run `python3 scripts/radlab_query.py`.
2. **Encode special characters:** Spaces as `%20` (`US%20Lab`, `Mars%20orbit`, `Lunar%20orbit`), `<` as `%3C`, `>` as `%3E`, `:` in timestamps as `%3A`.
3. **Silent 0-row quirk:** Requesting an unrecognized column name OR a column that an instrument does not populate returns `HTTP 200` with a header row and **0 data rows** (not HTTP 400). Start with `&absorbed_dose_rate` first, then add `&flux`, `&dose_equivalent_rate`, or orbital columns (`&altitude&latitude&longitude`).
4. **Output formats:** Default is CSV (`text/plain`). Supported values for `&format=` are `csv`, `tsv`, and `json` (pandas split layout: `{"columns": [...], "index": [...], "data": [...]}`). Do not use `format=json.records` (it silently falls back to CSV).
5. **Known fields:**
   - **Measurements:** `absorbed_dose_rate`, `flux`, `dose_equivalent_rate`
   - **Orbital ephemeris:** `altitude`, `latitude`, `longitude`
   - **Metadata / filters:** `timestamp`, `instrument_id`, `instrument_family`, `spacecraft`, `module`, `trajectory`, `celestial_body`
   - Full catalog of live-verified instruments and values: `references/instruments.md` and `references/fields.md`.

## 4. Helper Script (`scripts/radlab_query.py`)

When shell/Python execution is available, prefer `scripts/radlab_query.py` (standard library only, Python 3.8+, automatic URL encoding, retries on 504/5xx/HTML):

```bash
python3 scripts/radlab_query.py kv spacecraft=ISS instrument_id=SPACEDOS02A-S01-2020 \
  "timestamp>=2020-11-04T00:00" "timestamp<=2020-11-04T00:05" \
  --cols absorbed_dose_rate,flux --format csv --limit 10

python3 scripts/radlab_query.py query \
  "(spacecraft=ISS) AND (timestamp>=2020-11-04T00:00) AND (timestamp<=2020-11-04T00:02)" \
  --cols absorbed_dose_rate,flux --format json

python3 scripts/radlab_query.py discover \
  "timestamp>=2020-11-04T00:00" "timestamp<=2020-11-04T00:10" spacecraft=ISS
```

## 5. Output Contract

Every telemetry answer must include:
1. **Summary table:** Instrument(s), spacecraft / celestial body, trajectory / module (when requested), UTC time window covered, row count, and min/median/max of returned numeric columns.
2. **Exact URL(s) executed:** Always print the exact `https://visualization.osdr.nasa.gov/radlab/api?...` URL(s) run (or handed to the user if network egress is blocked - see `references/network-setup.md`).
3. **Attribution & data note:** Cite NASA OSDR RadLab (`https://visualization.osdr.nasa.gov/radlab/`) and remind users to verify instrument calibration/units and any SAA vs. GCR filtering assumptions before publication.
