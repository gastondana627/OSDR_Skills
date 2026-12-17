# OSDR RadLab Data API Skill - `osdr-radlab-api` v1.0.0

A community-contributed Agent Skills package (`agentskills.io` format) that lets LLM assistants (Claude, ChatGPT/Codex, Gemini/Antigravity, and VS Code / GitHub Copilot) answer natural-language questions about space radiation dosimetry by building and running verified [NASA OSDR RadLab Data API](https://visualization.osdr.nasa.gov/radlab/api) calls.

The API is public (no key, no login) and every call is a plain HTTPS `GET` URL.

## What It Does

With `osdr-radlab-api` installed, you can ask questions like:
- *Pull ISS `SPACEDOS02A-S01-2020` absorbed dose rate and flux between 2020-11-04T00:00 and 2020-11-04T00:05.*
- *Which radiation instruments were active across Earth, Moon, Mars, and BioSentinel on June 1, 2023?*
- *Get ISS US Lab radiation dose rate telemetry for January 1, 2020.*
- *Fetch Mars surface (`MSL-RAD-Surface`) and Mars orbit (`Liulin-MO`) absorbed dose rate telemetry on January 1, 2020.*
- *Run a Boolean `query=` expression combining spacecraft and timestamp bounds and return JSON output.*

The assistant will:
- choose cleanly between **Mode A (`column=value` + bare output columns)** and **Mode B (`query=...` + `columns=...`)** without ever mixing them (`HTTP 500`);
- URL-encode spaces (`US%20Lab`), operators (`%3E=`, `%3C=`), and timestamp colons (`%3A`), and always include at least one data column (`absorbed_dose_rate`);
- avoid silent 0-row pitfalls by starting with live-verified columns (`absorbed_dose_rate`, `flux`, `altitude`, `latitude`, `longitude`);
- redirect out-of-scope questions (omics/RNA-seq/`OSD-###` -> BioData API, temperature/CO2 -> EDA, astronaut clinical records -> NLSP/LSDA/LSAH, biospecimens -> NBISC, microbial isolates -> SMCC) without probing `/radlab/api`;
- report the exact RadLab URL(s) executed, row count, UTC window, active instruments, and NASA OSDR RadLab citation.

## What Is in the Package

- `package/SKILL.md` - core skill instructions and scope gate (`agentskills.io` frontmatter)
- `package/references/` - live-verified `fields.md`, `instruments.md`, `examples.md`, `scope.md`, and `network-setup.md`
- `package/scripts/radlab_query.py` - standard-library Python 3.8+ CLI helper (key-value, Boolean `query=`, `discover`, and `url` subcommands)
- `osdr-radlab-api.zip` - folder-root archive (`osdr-radlab-api/SKILL.md`) for CLI clients
- `osdr-radlab-api-flat.zip` - flat archive (`SKILL.md` at zip root) for web/desktop uploaders
- `docs/` - `evals.json`, `testing.md`, `design-notes.md`, `CHANGELOG.md`, and client install guides
- `tests/test_radlab_query.py` - standard-library `unittest` suite

## Installation

Follow the guide for your client in `docs/`:
- [Claude](docs/install-claude.md)
- [ChatGPT / Codex](docs/install-chatgpt.md)
- [Gemini / Antigravity](docs/install-gemini.md)
- [VS Code / GitHub Copilot](docs/install-vscode-copilot.md)

## Citation and Licence

Every answer produced with this skill should cite NASA OSDR RadLab (`https://visualization.osdr.nasa.gov/radlab/`) and note the specific instrument ID(s) and UTC window queried. OSDR RadLab telemetry is in the public domain; the skill text in this package is released under CC0 (matching `nasa/OSDR_Skills`).

Contributed by Gaston Dana (`@gastondana627`, ORCID: `0009-0007-1011-860X`), Volunteer Open-Science Contributor to NASA OSDR AWG.
