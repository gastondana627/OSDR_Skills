# Testing `osdr-radlab-api`

## 1. Automated Unit Tests (Offline)

```bash
python3 -m unittest discover -s tests -v
```

Verifies Mode A (`kv`) URL construction, Mode B (`query` + `columns=`) URL construction, rejection of lowercase Boolean operators or mixed `query=` inside `kv`, HTML-200 maintenance handling, CSV/JSON summary parsing, and CLI guards.

## 2. Live API Smoke Test (2 Minutes)

```bash
python3 package/scripts/radlab_query.py kv spacecraft=ISS instrument_id=SPACEDOS02A-S01-2020 \
  "timestamp>=2020-11-04T00:00" "timestamp<=2020-11-04T00:01" --cols absorbed_dose_rate,flux

python3 package/scripts/radlab_query.py query \
  "(spacecraft=ISS) AND (timestamp>=2020-11-04T00:00) AND (timestamp<=2020-11-04T00:01)" \
  --cols absorbed_dose_rate,flux --format json

python3 package/scripts/radlab_query.py discover \
  "timestamp>=2023-06-01T00:00" "timestamp<=2023-06-01T00:30"
```

## 3. Full Acceptance Suite

Run all 12 cases in [`evals.json`](evals.json) in a fresh chat (9 live RadLab queries + 3 scope-gate redirect checks).
