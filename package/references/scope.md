# Scope & Redirect Rules for `osdr-radlab-api`

`osdr-radlab-api` handles **space radiation dosimetry telemetry** hosted in NASA OSDR RadLab (`https://visualization.osdr.nasa.gov/radlab/api`).

When a request falls into another NASA biological/physical data system, answer in the **first sentence** with the redirect link below and do **not** probe `/radlab/api`:

| User Request | Redirect System | Official URL |
|---|---|---|
| Omics datasets, RNA-seq, differential expression, mice/plants/microbes, `OSD-###`, `GLDS-###` | OSDR Biological Data API (`osdr-biodata-api` skill) | `https://visualization.osdr.nasa.gov/biodata/api/` |
| ISS/mission environmental telemetry (temperature, humidity, CO2, cabin pressure) | OSDR Environmental Data Application (EDA) | `https://visualization.osdr.nasa.gov/eda/` |
| Human astronaut medical, clinical, or longitudinal health records | NASA Life Sciences Portal (NLSP / LSDA / LSAH) | `https://nlsp.nasa.gov/` |
| Physical biological tissue / biospecimen requests | NASA Biological Institutional Scientific Collection (NBISC) | `https://science.nasa.gov/biological-physical/data/osdr/nbisc/` |
| Microbial isolate collections | Space Microbial Culture Collection (SMCC) | `https://science.nasa.gov/biological-physical/data/osdr/smcc/` |
