# Network Setup for `osdr-radlab-api`

The RadLab Data API is public (no API key and no login). Outbound HTTPS (`GET`, port 443) is required to:

- `visualization.osdr.nasa.gov`

If your client runs in a restricted sandbox where outbound network calls are blocked:
1. Allow-list `visualization.osdr.nasa.gov` in your client/sandbox network policy, OR
2. Run `python3 scripts/radlab_query.py ... --url-only` (which requires no network access) and hand the verified HTTPS `GET` URL directly to the user to open or download with `curl -g`.
