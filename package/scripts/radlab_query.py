#!/usr/bin/env python3
"""
radlab_query.py - build, run, and summarize NASA OSDR RadLab Data API calls.

Standard library only (Python 3.8+). No API key needed.

USAGE
  python3 radlab_query.py kv [filter ...] [--cols col1,col2] [options]
  python3 radlab_query.py query "<boolean expression>" [--cols col1,col2] [options]
  python3 radlab_query.py discover [filter ...] [options]
  python3 radlab_query.py url "<full or relative RadLab API URL>" [options]

SUBCOMMANDS
  kv        Key-value filter mode (e.g. spacecraft=ISS "timestamp>=2020-11-04T00:00")
            Supports '|' OR alternatives (e.g. celestial_body=Earth|Moon|Mars).
  query     Boolean expression mode using uppercase AND / OR / NOT and --cols.
  discover  Discover active spacecraft, trajectories, modules, and instruments in a time window.
  url       Run a pre-built RadLab API URL directly with retries and summary output.

OPTIONS
  --cols C1,C2    Comma-separated data/context columns (default: absorbed_dose_rate)
  --format F      csv (default) | tsv | json
  --limit N       Data rows to preview (default: 10)
  --out PATH      Save the raw response body to PATH
  --url-only      Print the built URL and exit (no network call)
  --retries N     Retry attempts on HTTP 502/503/504 or HTML responses (default: 3)
  --wait S        Seconds between retries (default: 8)
  --timeout S     Per-request timeout in seconds (default: 120)

EXAMPLES
  python3 radlab_query.py kv spacecraft=ISS instrument_id=SPACEDOS02A-S01-2020 \
    "timestamp>=2020-11-04T00:00" "timestamp<=2020-11-04T00:05" --cols absorbed_dose_rate,flux

  python3 radlab_query.py query "(spacecraft=ISS) AND (timestamp>=2020-11-04T00:00) AND (timestamp<=2020-11-04T00:01)" \
    --cols absorbed_dose_rate,flux --format json

  python3 radlab_query.py discover spacecraft=ISS "timestamp>=2020-11-04T00:00" "timestamp<=2020-11-04T00:10"
"""

import csv
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://visualization.osdr.nasa.gov/radlab/api"
TIMEOUT = 120
RETRIES = 3
WAIT = 8.0
VALID_FORMATS = ("csv", "tsv", "json")
OP_RE = re.compile(r"^([A-Za-z0-9_.-]+)(<=|>=|!=|<|>|=)(.*)$")
LOWER_BOOL_RE = re.compile(r"\b(and|or|not)\b")


def enc_token(value):
    """URL-encode a RadLab key/value while keeping readable safe characters."""
    return urllib.parse.quote(str(value), safe="|-_.")


def enc_filter(expr):
    """Encode a key-value or comparison filter such as timestamp>=2020-11-04T00:00."""
    m = OP_RE.match(expr.strip())
    if not m:
        return enc_token(expr.strip())
    key, op, val = m.group(1), m.group(2), m.group(3)
    if key.lower() == "query":
        raise ValueError("Do not pass query=... inside 'kv' mode; use the 'query' subcommand instead.")
    if key.lower() == "format":
        return f"format={urllib.parse.quote(val, safe='')}"
    op_enc = urllib.parse.quote(op, safe="=")
    val_enc = urllib.parse.quote(val, safe="|-_.T")
    return f"{enc_token(key)}{op_enc}{val_enc}"


def build_kv_url(filters, cols, fmt="csv"):
    """Build a Mode A (key-value) RadLab API URL."""
    if fmt not in VALID_FORMATS:
        raise ValueError(f"Unsupported format '{fmt}'; expected one of {', '.join(VALID_FORMATS)}.")
    parts = [enc_filter(f) for f in filters if f.strip()]
    clean_cols = [c.strip() for c in cols if c.strip()]
    if not clean_cols:
        clean_cols = ["absorbed_dose_rate"]
    existing_keys = {
        OP_RE.match(f.strip()).group(1).lower()
        for f in filters
        if OP_RE.match(f.strip())
    }
    for col in clean_cols:
        if col.lower() not in existing_keys:
            parts.append(enc_token(col))
    if not any(p.startswith("format=") for p in parts):
        parts.append(f"format={fmt}")
    return f"{BASE}?" + "&".join(parts)


def build_query_url(expression, cols, fmt="csv"):
    """Build a Mode B (Boolean query= + columns=) RadLab API URL."""
    if fmt not in VALID_FORMATS:
        raise ValueError(f"Unsupported format '{fmt}'; expected one of {', '.join(VALID_FORMATS)}.")
    expr = str(expression or "").strip()
    if not expr:
        raise ValueError("Boolean query expression cannot be empty.")
    if LOWER_BOOL_RE.search(expr):
        raise ValueError(
            "RadLab Boolean operators are case-sensitive and must be uppercase (AND, OR, NOT)."
        )
    clean_cols = [c.strip() for c in cols if c.strip()]
    if not clean_cols:
        clean_cols = ["absorbed_dose_rate"]
    q_enc = urllib.parse.quote(expr, safe="()=!-_.T")
    cols_enc = urllib.parse.quote(",".join(clean_cols), safe=",_.-")
    return f"{BASE}?query={q_enc}&columns={cols_enc}&format={fmt}"


def fetch(url, out=None):
    """GET with retries on HTTP 502/503/504 or HTML maintenance/gateway pages."""
    code, body = 0, b""
    for attempt in range(1, RETRIES + 1):
        req = urllib.request.Request(url, headers={"User-Agent": "osdr-radlab-api/1.0.0"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = r.read()
                code = r.status
        except urllib.error.HTTPError as e:
            body = e.read()
            code = e.code
        except Exception as e:
            code, body = 0, str(e).encode("utf-8", errors="replace")
        looks_html = body.lstrip()[:1] == b"<"
        if code == 200 and not looks_html:
            break
        if code and code < 500 and not looks_html:
            break
        if attempt < RETRIES:
            print(
                f"attempt {attempt}: HTTP {code or 'no response'}; retrying in {WAIT}s ...",
                file=sys.stderr,
            )
            time.sleep(WAIT)
    if code == 0:
        print(
            f"ERROR: could not reach NASA OSDR RadLab ({body.decode('utf-8', errors='replace')[:200]}).\n"
            "Check outbound HTTPS access to visualization.osdr.nasa.gov (see references/network-setup.md)."
        )
        print("URL:", url)
        sys.exit(2)
    if out:
        with open(out, "wb") as fh:
            fh.write(body)
    return code, body


def _parse_rows(text, fmt):
    if fmt == "json":
        obj = json.loads(text)
        cols = list(obj.get("columns", []))
        rows = [dict(zip(cols, vals)) for vals in obj.get("data", [])]
        return cols, rows
    delim = "\t" if fmt == "tsv" else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delim)
    cols = list(reader.fieldnames or [])
    rows = [dict(r) for r in reader if any(v not in (None, "") for v in r.values())]
    return cols, rows


def summarise(url, code, body, fmt, limit, discover=False):
    print("URL:", url)
    print("HTTP:", code, f"({len(body):,} bytes)")
    txt = body.decode("utf-8", errors="replace")
    if code != 200:
        err_clean = re.sub(r"<[^>]+>", " ", txt)
        err_clean = re.sub(r"\s+", " ", err_clean).strip()[:320]
        if code == 500 and "Mixture of" in err_clean:
            err_clean += " | HINT: Use 'query' subcommand with --cols, never mix query= with bare columns."
        elif code == 500 and "No columns specified" in err_clean:
            err_clean += " | HINT: Pass at least one column via --cols absorbed_dose_rate."
        print("ERROR:", err_clean)
        return 1
    if txt.lstrip().startswith("<"):
        print("ERROR: received an HTML page instead of RadLab data (possible maintenance window).")
        print(txt[:300])
        return 1
    try:
        cols, rows = _parse_rows(txt, fmt)
    except Exception as exc:
        print(f"ERROR: failed to parse {fmt} response ({exc}).")
        print(txt[:400])
        return 1

    print("ROWS:", len(rows))
    print("COLUMNS:", ", ".join(cols))
    if not rows:
        print(
            "No data rows returned. Remember: RadLab silently returns 0 rows when any requested "
            "column is unrecognized or unpopulated for the matched instrument(s), or when the "
            "timestamp window has no coverage. Retry with --cols absorbed_dose_rate first."
        )
        return 0

    timestamps = [str(r.get("timestamp", "")) for r in rows if r.get("timestamp")]
    if timestamps:
        print(f"TIME SPAN: {min(timestamps)} to {max(timestamps)}")

    if "instrument_id" in cols:
        insts = sorted({str(r.get("instrument_id", "")) for r in rows if r.get("instrument_id")})
        print(f"INSTRUMENTS ({len(insts)}): " + ", ".join(insts[:30]) + (" ..." if len(insts) > 30 else ""))

    if discover:
        combos = sorted(
            {
                (
                    str(r.get("celestial_body") or ""),
                    str(r.get("trajectory") or ""),
                    str(r.get("spacecraft") or ""),
                    str(r.get("module") or ""),
                    str(r.get("instrument_family") or ""),
                    str(r.get("instrument_id") or ""),
                )
                for r in rows
            }
        )
        print(f"DISCOVERED COMBINATIONS ({len(combos)}):")
        for c in combos[: max(limit, 25)]:
            print(
                f"  body={c[0] or '-'} | traj={c[1] or '-'} | craft={c[2] or '-'} | "
                f"module={c[3] or '-'} | family={c[4] or '-'} | instrument_id={c[5] or '-'}"
            )
        return 0

    print(f"FIRST {min(limit, len(rows))} ROWS:")
    for r in rows[:limit]:
        print("  " + json.dumps(r, ensure_ascii=False)[:400])
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    global RETRIES, WAIT, TIMEOUT
    cols = ["absorbed_dose_rate"]
    fmt = "csv"
    limit = 10
    out = None
    url_only = False
    args = []

    it = iter(argv)
    for a in it:
        if a == "--cols":
            cols = [c.strip() for c in next(it).split(",") if c.strip()]
        elif a == "--format":
            fmt = next(it).strip().lower()
        elif a == "--limit":
            limit = int(next(it))
        elif a == "--out":
            out = next(it)
        elif a == "--url-only":
            url_only = True
        elif a == "--retries":
            RETRIES = int(next(it))
        elif a == "--wait":
            WAIT = float(next(it))
        elif a == "--timeout":
            TIMEOUT = float(next(it))
        else:
            args.append(a)

    if not args:
        print("Missing subcommand (expected: kv | query | discover | url).", file=sys.stderr)
        print(__doc__)
        return 1

    cmd, rest = args[0], args[1:]
    discover = False
    try:
        if cmd == "kv":
            url = build_kv_url(rest, cols, fmt=fmt)
        elif cmd == "query":
            if not rest:
                raise ValueError("query subcommand requires a Boolean expression string.")
            url = build_query_url(rest[0], cols, fmt=fmt)
        elif cmd == "discover":
            discover = True
            disc_cols = [
                "absorbed_dose_rate",
                "celestial_body",
                "trajectory",
                "spacecraft",
                "module",
                "instrument_family",
            ]
            url = build_kv_url(rest, disc_cols, fmt=fmt)
        elif cmd == "url":
            if not rest:
                raise ValueError("url subcommand requires a RadLab URL.")
            url = rest[0]
            if not url.startswith("http"):
                url = BASE + ("" if url.startswith("?") else "?") + url
            if "format=json" in url:
                fmt = "json"
            elif "format=tsv" in url:
                fmt = "tsv"
            else:
                fmt = "csv"
        else:
            print(f"Unknown subcommand: {cmd}", file=sys.stderr)
            print(__doc__)
            return 1
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if url_only:
        print(url)
        return 0
    code, body = fetch(url, out=out)
    rc = summarise(url, code, body, fmt, limit, discover=discover)
    if out:
        print("Saved raw response to", out)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
