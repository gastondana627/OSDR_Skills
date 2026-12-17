# RadLab Data API Fields, Syntax & Quirks

Verified live against `https://visualization.osdr.nasa.gov/radlab/api` on December 16, 2026.

## 1. Verified Columns

| Group | Column | Notes / Example Values |
|---|---|---|
| Time & ID (always returned) | `timestamp` | UTC ISO-like string without trailing `Z`, e.g. `2020-11-04T00:00:09` |
| Time & ID (always returned) | `instrument_id` | Specific detector deployment, e.g. `SPACEDOS02A-S01-2020`, `Lidal`, `DosTel1`, `MSL-RAD-Surface` |
| Measurements | `absorbed_dose_rate` | Primary radiation dose rate telemetry column (start here when testing coverage) |
| Measurements | `flux` | Particle flux (populated on instruments such as `SPACEDOS02A-S01-2020` and `Lidal`) |
| Measurements | `dose_equivalent_rate` | Dose equivalent rate (may be blank/null on detectors that do not report LET-weighted equivalent dose) |
| Orbital ephemeris | `altitude` | Spacecraft altitude (e.g. `418.13` km for ISS LEO) |
| Orbital ephemeris | `latitude` | Sub-spacecraft latitude in degrees |
| Orbital ephemeris | `longitude` | Sub-spacecraft longitude in degrees |
| Context & filtering | `celestial_body` | `Earth`, `Moon`, `Mars`, `Sun` |
| Context & filtering | `trajectory` | `LEO`, `Lunar orbit`, `Mars orbit`, `Mars surface`, `Heliocentric orbit at 1 AU` |
| Context & filtering | `spacecraft` | `ISS`, `LRO`, `TGO`, `Curiosity`, `BioSentinel` |
| Context & filtering | `module` | ISS module (`Columbus`, `SM`, `US Lab`); empty for deep-space / planetary spacecraft |
| Context & filtering | `instrument_family` | `SPACEDOS`, `Lidal`, `DosTel`, `Timepix`, `TriTel`, `Liulin`, `CRaTER`, `RAD` |

## 2. Two Mutually Exclusive Query Modes

### Mode A - Key-Value (`column=value` + bare output columns)
- Filters: `key=value`, `key=val1|val2` (OR alternatives), `timestamp>=YYYY-MM-DDTHH:MM`, `timestamp<=YYYY-MM-DDTHH:MM`.
- Extra output columns: append bare column names (`&absorbed_dose_rate&flux&altitude`).
- Output format: `&format=csv` (default), `&format=tsv`, or `&format=json`.

### Mode B - Boolean Expression (`query=...` + `columns=...`)
- Filter logic: `query=(spacecraft=ISS) AND (timestamp>=2020-11-04T00:00) AND (timestamp<=2020-11-04T00:01)`
- Boolean operators (`AND`, `OR`, `NOT`) are **case-sensitive and must be uppercase**.
- Requested columns: pass via `&columns=absorbed_dose_rate,flux` (or `&fields=...`).
- **Never** pass bare `&absorbed_dose_rate` or `spacecraft=ISS` alongside `query=...`; the API returns `HTTP 500: Mixture of 'column=value' and 'query=...' syntax`.

## 3. URL Encoding Rules
- Encode spaces as `%20` (e.g., `US%20Lab`, `Mars%20orbit`, `Lunar%20orbit`, `Heliocentric%20orbit%20at%201%20AU`).
- Encode `<` as `%3C`, `>` as `%3E`, and `:` in timestamps as `%3A`.
- Always pass `curl -g` when invoking `curl` from a shell so parentheses or brackets are not interpreted as glob patterns.

## 4. Verified API Quirks
1. **No columns -> HTTP 500:** Calling `/radlab/api` with no output columns returns `HTTP 500: Error: No columns specified`.
2. **Unknown or unpopulated column -> silent 0 rows:** Adding an unrecognized column name or a column unsupported by the target instrument returns `HTTP 200` with only the header row and **0 data rows**. Start with `absorbed_dose_rate` first, then add extra columns incrementally.
3. **JSON format layout:** `&format=json` returns pandas-split JSON (`{"columns": [...], "index": [...], "data": [...]}`), not JSON records. Passing `&format=json.records` silently falls back to CSV (`text/plain`).
4. **Always bound timestamps:** Unbounded queries across multi-year high-cadence detectors (e.g. 10-second ISS cadence) can return very large payloads or time out. Start with a narrow window (10 minutes to 24 hours).
