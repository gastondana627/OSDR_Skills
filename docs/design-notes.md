# Design Notes - `osdr-radlab-api`

Mirrors the structure and small-model design philosophy of `osdr-biodata-api`:

1. **Standard `agentskills.io` Layout:** Single self-contained `package/` folder (`SKILL.md` + `references/` + stdlib-only `scripts/radlab_query.py`) with zero client-specific instructions inside `package/` and client install guides in `docs/`.
2. **Hard Mode Separation:** Live testing against `https://visualization.osdr.nasa.gov/radlab/api` confirmed that mixing `query=...` with bare column parameters (`&absorbed_dose_rate`) returns `HTTP 500: Mixture of 'column=value' and 'query=...' syntax`. Both `SKILL.md` and `radlab_query.py` enforce strict separation between Mode A (`kv`) and Mode B (`query` + `--cols` -> `columns=...`).
3. **Silent Zero-Row Protection:** Requesting an unsupported or misspelled column returns `HTTP 200` with 0 rows instead of an error. Instructions anchor every workflow on `absorbed_dose_rate` first, then layer `flux`, `dose_equivalent_rate`, and orbital ephemeris (`altitude`, `latitude`, `longitude`).
4. **Live-Verified Vocabulary Only:** Every instrument ID, trajectory, spacecraft, module, and example URL in `references/` was directly verified against the live RadLab API on December 16, 2026.
5. **Scope Gate Parity:** Includes explicit first-sentence redirects for OSDR BioData API, EDA, NLSP/LSDA/LSAH, NBISC, and SMCC so agents never probe wrong APIs.
