# Installing `osdr-radlab-api` in Claude

- **Claude web / desktop app:** Upload [`osdr-radlab-api-flat.zip`](../osdr-radlab-api-flat.zip) (`SKILL.md` at zip root) under Skills settings. Ensure outbound HTTPS to `visualization.osdr.nasa.gov` is allowed if network tools are enabled.
- **Claude Code CLI:** Unzip [`osdr-radlab-api.zip`](../osdr-radlab-api.zip) and copy the `osdr-radlab-api/` folder into `~/.claude/skills/osdr-radlab-api/` (or `<project>/.claude/skills/osdr-radlab-api/`).

Verify in a fresh chat: *"Pull ISS SPACEDOS02A-S01-2020 absorbed dose rate and flux from 2020-11-04T00:00 to 2020-11-04T00:01."*
