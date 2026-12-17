# Live-Verified RadLab Instruments, Missions & Trajectories

All combinations below were directly observed in HTTP `200` responses from `https://visualization.osdr.nasa.gov/radlab/api` on December 16, 2026. Coverage spans vary by instrument deployment; use `radlab_query.py discover` for a target UTC window to see every active instrument in that interval.

| Celestial Body | Trajectory | Spacecraft | Module | Instrument Family | Verified `instrument_id` | Example Verified UTC Window |
|---|---|---|---|---|---|---|
| `Earth` | `LEO` | `ISS` | `SM` | `SPACEDOS` | `SPACEDOS02A-S01-2020` | `2020-11-04T00:00` - `00:10` |
| `Earth` | `LEO` | `ISS` | `Columbus` | `Lidal` | `Lidal` | `2020-11-04`, `2021-06-01`, `2022-06-01` |
| `Earth` | `LEO` | `ISS` | `Columbus` | `Timepix` | `REM-Lid` | `2022-06-01`, `2023-06-01` |
| `Earth` | `LEO` | `ISS` | `US Lab` | `Timepix` | `REM-LAB1O3-pre`, `REM-LABSSC8-pre` | `2020-01-01T00:00` - `06:00` |
| `Earth` | `LEO` | `ISS` | `Columbus` | `DosTel` | `DosTel1`, `DosTel2` | `2012-10-01`, `2015-01-01`, `2018-06-01`, `2021-06-01` |
| `Earth` | `LEO` | `ISS` | `SM` | `TriTel` | `TriTel-SM` | `2018-06-01T00:00` - `00:30` |
| `Earth` | `LEO` | `ISS` | `SM` | `Liulin` | `Liulin-5-D1`, `Liulin-5-D3` | `2012-10-01T00:00` - `01:00` |
| `Moon` | `Lunar orbit` | `LRO` | *(none)* | `CRaTER` | `CRaTER-D1D2` | `2012-10-01`, `2020-01-01` |
| `Mars` | `Mars orbit` | `TGO` | *(none)* | `Liulin` | `Liulin-MO`, `Liulin-MO-AB-Orbit`, `Liulin-MO-CD-Orbit` | `2018-06-01`, `2020-01-01`, `2021-06-01`, `2023-06-01` |
| `Mars` | `Mars surface` | `Curiosity` | *(none)* | `RAD` | `MSL-RAD-Surface` | `2018-06-01`, `2020-01-01`, `2021-06-01`, `2023-06-01` |
| `Sun` | `Heliocentric orbit at 1 AU` | `BioSentinel` | *(none)* | `Timepix` | `BPD` | `2023-06-01T00:00` - `00:30` |

## Practical Discovery Pattern

To discover which instruments were active during any date range before requesting full telemetry:

```bash
python3 scripts/radlab_query.py discover \
  "timestamp>=2023-06-01T00:00" "timestamp<=2023-06-01T00:30"
```

Or directly via `curl -g`:

```bash
curl -g -s "https://visualization.osdr.nasa.gov/radlab/api?timestamp%3E=2023-06-01T00%3A00&timestamp%3C=2023-06-01T00%3A30&absorbed_dose_rate&celestial_body&spacecraft&module&instrument_family&trajectory" | head -n 20
```
