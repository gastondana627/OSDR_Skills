# Worked RadLab API Examples (Live-Verified)

All URLs below returned `HTTP 200` against `https://visualization.osdr.nasa.gov/radlab/api` on December 16, 2026.

## 1. ISS `SPACEDOS02A-S01-2020` Absorbed Dose Rate + Flux (1-Minute Window, CSV)
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?spacecraft=ISS&instrument_id=SPACEDOS02A-S01-2020&timestamp%3E=2020-11-04T00%3A00&timestamp%3C=2020-11-04T00%3A01&absorbed_dose_rate&flux`
- **Observed:** `HTTP 200`, 5 rows (~10-11s cadence), columns `timestamp,instrument_id,absorbed_dose_rate,flux,spacecraft`.

## 2. ISS `SPACEDOS02A-S01-2020` in JSON Format
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?spacecraft=ISS&instrument_id=SPACEDOS02A-S01-2020&timestamp%3E=2020-11-04T00%3A00&timestamp%3C=2020-11-04T00%3A01&absorbed_dose_rate&format=json`
- **Observed:** `HTTP 200` (`application/json`), pandas-split object with `columns`, `index`, and `data` (5 rows).

## 3. ISS Orbital Coordinates (`altitude`, `latitude`, `longitude`) Alongside Dose Rate
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?spacecraft=ISS&instrument_id=SPACEDOS02A-S01-2020&timestamp%3E=2020-11-04T00%3A00&timestamp%3C=2020-11-04T00%3A01&absorbed_dose_rate&altitude&latitude&longitude`
- **Observed:** `HTTP 200`, 5 rows (`altitude` ~418.13 km).

## 4. ISS US Lab Module Telemetry (Encoded Space in `US%20Lab`)
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?spacecraft=ISS&module=US%20Lab&timestamp%3E=2020-01-01T00%3A00&timestamp%3C=2020-01-01T06%3A00&absorbed_dose_rate`
- **Observed:** `HTTP 200`, returns `REM-LAB1O3-pre` and `REM-LABSSC8-pre`.

## 5. Multi-Body Discovery (`Earth | Moon | Mars` Pipe OR Filter)
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?celestial_body=Earth|Moon|Mars&timestamp%3E=2020-11-04T00%3A00&timestamp%3C=2020-11-04T00%3A02&absorbed_dose_rate`
- **Observed:** `HTTP 200`, 16 rows across `Lidal`, `SPACEDOS02A-S01-2020`, `Liulin-MO-AB-Orbit`, and `Liulin-MO-CD-Orbit`.

## 6. Lunar Orbit Telemetry (LRO `CRaTER-D1D2`)
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?celestial_body=Moon&timestamp%3E=2020-01-01T00%3A00&timestamp%3C=2020-01-01T06%3A00&absorbed_dose_rate`
- **Observed:** `HTTP 200`, 6 rows from `CRaTER-D1D2`.

## 7. Mars Orbit & Surface Telemetry (`TGO` Liulin-MO + `Curiosity` MSL-RAD)
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?celestial_body=Mars&timestamp%3E=2020-01-01T00%3A00&timestamp%3C=2020-01-02T00%3A00&absorbed_dose_rate`
- **Observed:** `HTTP 200`, 878 rows across `Liulin-MO`, `Liulin-MO-AB-Orbit`, `Liulin-MO-CD-Orbit`, and `MSL-RAD-Surface`.

## 8. Deep-Space Heliocentric Telemetry (BioSentinel `BPD` at 1 AU)
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?timestamp%3E=2023-06-01T00%3A00&timestamp%3C=2023-06-01T00%3A30&absorbed_dose_rate&celestial_body&spacecraft&module&instrument_family&trajectory`
- **Observed:** `HTTP 200`, 97 rows including `BioSentinel` (`BPD`, `Heliocentric orbit at 1 AU`), ISS `REM-Lid`, TGO `Liulin-MO`, and Curiosity `MSL-RAD-Surface`.

## 9. Boolean `query=` Expression + `columns=` Mode
- **URL:** `https://visualization.osdr.nasa.gov/radlab/api?query=(spacecraft=ISS)%20AND%20(timestamp%3E=2020-11-04T00%3A00)%20AND%20(timestamp%3C=2020-11-04T00%3A01)&columns=absorbed_dose_rate,flux`
- **Observed:** `HTTP 200`, 6 rows (`Lidal` + `SPACEDOS02A-S01-2020`).
