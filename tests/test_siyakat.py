"""Run from the skill directory with python3 -B -m unittest discover -s tests."""

import json
import re
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import siyakat_lexicon as lex
from scripts import siyakat_math_audit as audit

try:
    from PIL import Image
    from scripts import siyakat_image_prep as prep
except ModuleNotFoundError as exc:
    if exc.name != "PIL":
        raise
    Image = None

ROOT = Path(__file__).resolve().parents[1]


class Numerals(unittest.TestCase):
    def test_known_forms(self):
        for codes, value in [
            ([0x1ED02, 0x1ED0A], "12"),
            ([0x1ED35, 0x1ED26, 0x1ED3C], "56001/2"),
            ([0x1ED13, 0x1ED25], "110000"),
            ([0x1ED1C, 0x1ED1C], "1000000"),
            ([0x1ED0A, 0x1ED2E, 0x1ED13, 0x1ED1C], "1000000"),
        ]:
            self.assertEqual(audit.decode_siyaq("".join(map(chr, codes)))["exact_fraction"], value)

    def test_round_trip(self):
        for n in [*range(1, 101), 999, 1000, 11111, 28000, 99999, 100000,
                  101000, 120300, 1000000, 112345678, 1234567890, "1/6", "12½"]:
            encoded = audit.encode_siyaq(n)
            decoded = audit.decode_siyaq(encoded["unicode_ottoman_siyaq"])
            self.assertEqual(decoded["exact_fraction"], str(audit.parse_qty(n)))
        enc_128k = audit.encode_siyaq(128000)
        self.assertTrue(any("11.000–99.000" in c for c in enc_128k["paleographic_cautions"]))
        self.assertFalse(any("× elf" in m for m in enc_128k["morphology_rtl"]))
        enc_16m = audit.encode_siyaq(16000000)
        self.assertTrue(any("11.000–99.000" in c for c in enc_16m["paleographic_cautions"]))
        enc_1016k = audit.encode_siyaq(1016000)
        self.assertTrue(any("11–99" in c for c in enc_1016k["paleographic_cautions"]))

    def test_no_partial_or_fake_zero(self):
        for n in [0, "1/3", "33+32/96"]:
            self.assertIsNone(audit.encode_siyaq(n)["unicode_ottoman_siyaq"])
        self.assertEqual(audit.encode_siyaq("33+32/96")["exact_fraction"], "100/3")
        for s in ("", ".", "٠", audit.MARRATAN, audit.ELF + audit.MARRATAN):
            with self.assertRaises(ValueError):
                audit.decode_siyaq(s)
        with self.assertRaises(ValueError):
            audit.encode_siyaq("-1/2")

    def test_units(self):
        self.assertEqual(audit.convert_units("1", "kise")["akce"], 50000)
        self.assertEqual(audit.convert_units("1", "kise-500")["akce"], 60000)
        self.assertEqual(audit.convert_units("40", "para", 80)["akce"], 80)
        self.assertEqual(audit._base96(Fraction(1, 9)), "1/9")
        self.assertEqual(audit._base96(Fraction(1, 10)), "1/10")
        with self.assertRaises(ValueError):
            audit.convert_units("1", "unknown")


class Ledgers(unittest.TestCase):
    def test_examples(self):
        guide = next((ROOT / "references").glob("04_*.md")).read_text(encoding="utf8")
        for block in re.findall(r"```json\n(.*?)\n```", guide, re.S):
            result = audit.audit_ledger(json.loads(block))
            self.assertTrue(result["all_passed"], result)
        cizye_extra = audit.audit_ledger({
            "type": "cizye", "evrak": {"ala": 1}, "rates": {"ala": 10},
            "maiset": 1, "kalemiyye": 2, "gulamiyye_or_harci": 3, "stated_total": 16,
        })
        self.assertTrue(cizye_extra["all_passed"], cizye_extra)

    def test_plate_13_printed_figures(self):
        # Panel 5 at --box 34,65,66,73. Check the proposed breakdown only.
        result = audit.audit_ledger({"type": "evkaf", "stated_total": 44137,
                                     "items": [{"stated": 30087}, {"stated": 7050}]})
        self.assertFalse(result["all_passed"])
        self.assertEqual(result["checks"][0]["delta"], 7000)

    def test_no_unearned_pass(self):
        for data in ({}, {"items": [{"qty": 3, "rate": 7}]}, {"type": "avariz"}):
            self.assertFalse(audit.audit_ledger(data)["all_passed"])
        for data in ({"type": "other"}, {"items": [{}], "stated_total": 0},
                     {"items": [{"include": "false", "stated": 5}]},
                     {"type": "cizye", "evrak": {"edna": 1}, "stated_total": 0}):
            with self.assertRaises(ValueError):
                audit.audit_ledger(data)

    def test_nested_inference_and_exclusion(self):
        result = audit.audit_ledger({"root": {"stated": "1/3", "children": [
            {"qty": 2, "rate": "1/6"}, {"stated": 200, "include": False}]},
            "deductions_minha": "1/6", "stated_baki": "1/6"})
        self.assertTrue(result["all_passed"])
        self.assertEqual(result["checks"][0]["inferred_amount"], "1/3")

    def test_daily_pay(self):
        data = {"type": "mevacib", "kist": "masar", "yevmi_list": [10], "stated_total": 3540}
        self.assertFalse(audit.audit_ledger(data)["all_passed"])
        self.assertTrue(audit.audit_ledger(dict(data, quarters=4))["all_passed"])
        self.assertTrue(audit.audit_ledger(dict(data, quarters=2, stated_total=1770))["all_passed"])
        self.assertTrue(audit.audit_ledger(dict(data, days_per_quarter="88,5", stated_total=885))["all_passed"])
        self.assertFalse(audit.audit_ledger(dict(data, days_per_quarter="88,5", stated_total=890))["all_passed"])

    def test_cli_exit_codes_and_decimal_precision(self):
        for raw, status in [('{"items":[{"stated":0.1},{"stated":0.2}],"stated_total":0.3}', 0),
                            ('{"items":[{"stated":1}],"stated_total":1.00000001}', 1),
                            ('{"type":"cizye_hane","stated_total":1}', 2), ("[", 2)]:
            cmd = [sys.executable, "-B", str(ROOT / "scripts/siyakat_math_audit.py"), "audit"]
            proc = subprocess.run(cmd, input=raw, text=True, capture_output=True)
            self.assertEqual(proc.returncode, status, proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)
            if status == 1:
                self.assertEqual(json.loads(proc.stdout)["checks"][0]["delta_exact"], "1/100000000")


class DatesAndSearch(unittest.TestCase):
    def test_dates(self):
        for stamp, expected in [
            ((1300, 3, 31), "1884-04-12"), ((1315, 2, 29), "1900-03-13"),
            ((1332, 2, 15), "1917-02-28"), ((1333, 3, 1), "1917-03-01"),
            ((1334, 1, 1), "1918-01-01"),
        ]:
            self.assertEqual(audit.convert_date(*stamp, cal="mali")["gregorian_approx"], expected)
        self.assertEqual(audit.convert_date(1445, 9, 1)["gregorian_approx"], "2024-03-11")
        for stamp in [(1445, 2, 30), (1300, 4, 31, "mali"), (1332, 2, 16, "mali"),
                      (1333, 1, 1, "mali"), (1255, 3, 1, "mali")]:
            with self.assertRaises(ValueError):
                audit.convert_date(*stamp)

    def test_rasm_and_lint(self):
        self.assertGreaterEqual(len(lex.LEXICON), 1300)
        self.assertFalse(lex.search_lexicon(rasm_q="حاسل", strict=True))
        self.assertEqual(lex.search_lexicon(rasm_q="حاسل")[0]["ottoman"], "حاصل")
        self.assertEqual(lex.search_lexicon(text_q="hasil")[0]["ottoman"], "حاصل")
        self.assertEqual(lex.search_lexicon(sigil_q="ق", genre_q="tahrir")[0]["latin"], "karye")
        for term in ("فرموده", "اوقاف", "عن تحویل", "تذکرهٔ خزینه"):
            self.assertTrue(lex.search_lexicon(rasm_q=term), term)
        self.assertTrue(lex.search_lexicon(genre_q="tezkire"))
        self.assertFalse(lex.search_lexicon(rasm_q="از عن سبب", strict=True))
        self.assertEqual(lex.search_lexicon(text_q="narh")[0]["ottoman"], "اسعار")
        # Productive Persian/Arabic suffix stemming on strict & loose rasm
        for derived, root in (("مرٮرڡهکاں", "مرتزقه"), ("مرٮرڡکاں", "مرتزقه"), ("حاںهها", "خانه")):
            hits = lex.search_lexicon(rasm_q=derived, strict=True)
            self.assertTrue(any(h["ottoman"] == root and h["match_tier"].startswith("stemmed_") for h in hits), derived)
        readme = (ROOT / "README.md").read_text(encoding="utf8")
        sample = re.search(r'audit\.py decode "([^"]+)"', readme).group(1)
        self.assertEqual(audit.decode_siyaq(sample)["exact_fraction"], "57121/2")
        all_ottoman = "\n".join(entry["ottoman"] for entry in lex.LEXICON)
        self.assertTrue(lex.lint_ottoman_unicode(all_ottoman)["passed"])
        self.assertEqual(lex.lint_ottoman_unicode("كی ۴")["violation_count"], 2)
        self.assertTrue(lex.lint_ottoman_unicode("کی ٤")["passed"])


@unittest.skipUnless(Image, "Pillow required for image tests")
class Scans(unittest.TestCase):
    def test_blank_and_sparse(self):
        blank = Image.new("RGB", (200, 100), "white")
        self.assertEqual(prep.split_spread(blank)["gutter_x_pct"], 50)
        self.assertEqual(prep.split_spread(blank, 52)["sag_varak_b"].width, 96)
        self.assertEqual(prep.deskew_image(blank)[1], 0)
        for mode in ("I;16", "I;16B", "F"):
            scan = Image.new(mode, (100, 100), 65535)
            self.assertEqual(prep._normalize_high_bitdepth(scan).getextrema(), (255, 255))
            scan.putpixel((5, 5), 0)
            self.assertEqual(prep._normalize_high_bitdepth(scan).getextrema(), (0, 255))

    def test_pages_and_crop(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "scan.tif"
            first = Image.new("RGB", (100, 120), "white")
            first.save(path, save_all=True, append_images=[Image.new("RGB", (100, 120), "red")])
            self.assertEqual(prep.load_page_image(path, 1).getpixel((0, 0)), (255, 0, 0))
            with self.assertRaises(ValueError):
                prep.load_page_image(path, 2)
            enhanced = prep.enhance_ink(first, channel="red", bg_normalize=True)
            result = prep.make_crop(enhanced, str(Path(tmp) / "crop.png"), "10,20,50,80")
            self.assertEqual(result["size"], [100, 180])
            columns = prep.make_columns(first, tmp, "check", 2, 0)["columns"]
            self.assertEqual(columns[0]["x_pct"], [50, 100])

    def test_raw_and_rotate(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "scan.png"
            scan = Image.new("RGB", (100, 60), (200, 180, 150))
            scan.putpixel((0, 0), (10, 20, 30))
            scan.save(path)
            script = str(ROOT / "scripts/siyakat_image_prep.py")
            base = [sys.executable, "-B", script, str(path), "--out-dir", tmp, "--mode", "crop",
                    "--box", "0,0,50,50", "--upscale", "1", "--raw"]
            report = json.loads(subprocess.run(base + ["--rotate", "180"], text=True, capture_output=True,
                                               check=True).stdout)
            crop = report["folios"][0]["outputs"][0]
            self.assertIn("_raw_rot180_", crop["output"])
            with Image.open(crop["output"]) as out:
                # Colours are untouched and the top-left pixel moves to the bottom-right.
                self.assertEqual(out.size, (50, 30))
                self.assertEqual(out.getpixel((49, 29)), (10, 20, 30))
                self.assertEqual(out.getpixel((0, 0)), (200, 180, 150))
            quarter = json.loads(subprocess.run(base[:6] + ["--mode", "overview", "--raw", "--rotate", "90"],
                                                text=True, capture_output=True, check=True).stdout)
            self.assertEqual(quarter["folios"][0]["size"], [60, 100])
            clash = subprocess.run(base + ["--channel", "red"], text=True, capture_output=True)
            self.assertEqual(clash.returncode, 2)
        self.assertEqual(prep.rotate_clockwise(Image.new("L", (4, 2)), 90).size, (2, 4))
        with self.assertRaises(ValueError):
            prep.rotate_clockwise(Image.new("L", (4, 2)), 45)

