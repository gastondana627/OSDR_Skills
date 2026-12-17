"""Unit tests for package/scripts/radlab_query.py (standard library only)."""

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent.parent / "package" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import radlab_query  # noqa: E402


class TestRadLabUrlBuilders(unittest.TestCase):
    def test_build_kv_url_encodes_spaces_and_operators(self):
        url = radlab_query.build_kv_url(
            [
                "spacecraft=ISS",
                "module=US Lab",
                "timestamp>=2020-11-04T00:00",
                "timestamp<=2020-11-04T00:05",
            ],
            ["absorbed_dose_rate", "flux"],
            fmt="csv",
        )
        self.assertIn("spacecraft=ISS", url)
        self.assertIn("module=US%20Lab", url)
        self.assertIn("timestamp%3E=2020-11-04T00%3A00", url)
        self.assertIn("timestamp%3C=2020-11-04T00%3A05", url)
        self.assertIn("&absorbed_dose_rate&flux&format=csv", url)

    def test_build_kv_rejects_query_param(self):
        with self.assertRaises(ValueError):
            radlab_query.build_kv_url(["query=(spacecraft=ISS)"], ["absorbed_dose_rate"])

    def test_build_query_url_uses_columns_param(self):
        url = radlab_query.build_query_url(
            "(spacecraft=ISS) AND (timestamp>=2020-11-04T00:00) AND (timestamp<=2020-11-04T00:01)",
            ["absorbed_dose_rate", "flux"],
            fmt="json",
        )
        self.assertIn("?query=", url)
        self.assertIn("&columns=absorbed_dose_rate,flux&format=json", url)
        self.assertNotIn("&absorbed_dose_rate&", url)

    def test_build_query_rejects_lowercase_boolean_operators(self):
        with self.assertRaises(ValueError):
            radlab_query.build_query_url(
                "(spacecraft=ISS) and (celestial_body=Earth)", ["absorbed_dose_rate"]
            )

    def test_build_rejects_unsupported_format(self):
        with self.assertRaises(ValueError):
            radlab_query.build_kv_url(["spacecraft=ISS"], ["absorbed_dose_rate"], fmt="json.records")


class TestRadLabSummariseAndCli(unittest.TestCase):
    def test_summarise_csv_and_discover(self):
        csv_body = (
            "timestamp,instrument_id,absorbed_dose_rate,celestial_body,trajectory,spacecraft,module,instrument_family\n"
            '"2020-11-04T00:00:09","SPACEDOS02A-S01-2020",2.33,"Earth","LEO","ISS","SM","SPACEDOS"\n'
        ).encode("utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = radlab_query.summarise(radlab_query.BASE, 200, csv_body, "csv", 5, discover=True)
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("ROWS: 1", out)
        self.assertIn("SPACEDOS02A-S01-2020", out)
        self.assertIn("body=Earth | traj=LEO | craft=ISS", out)

    def test_summarise_json_split_layout(self):
        payload = json.dumps(
            {
                "columns": ["timestamp", "instrument_id", "absorbed_dose_rate"],
                "index": [0],
                "data": [["2020-11-04T00:00:09", "SPACEDOS02A-S01-2020", 2.33]],
            }
        ).encode("utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = radlab_query.summarise(radlab_query.BASE, 200, payload, "json", 5)
        self.assertEqual(rc, 0)
        self.assertIn("SPACEDOS02A-S01-2020", buf.getvalue())

    def test_summarise_html_200_returns_nonzero(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = radlab_query.summarise(radlab_query.BASE, 200, b"<html>Maintenance</html>", "csv", 5)
        self.assertEqual(rc, 1)
        self.assertIn("HTML page", buf.getvalue())

    def test_summarise_500_mixture_hint(self):
        buf = io.StringIO()
        body = b"<h3>500</h3><pre>Error: Mixture of 'column=value' and 'query=...' syntax</pre>"
        with redirect_stdout(buf):
            rc = radlab_query.summarise(radlab_query.BASE, 500, body, "csv", 5)
        self.assertEqual(rc, 1)
        self.assertIn("HINT:", buf.getvalue())

    def test_flag_only_cli_returns_nonzero(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = radlab_query.main(["--limit", "5"])
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
