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


class DraftReview(unittest.TestCase):
    FIRST_DRAFT = (
        "[؟] در ید الحاج عیسی (؟) ابن محمد [؟] عطاران\n"
        "خزینهٔ بیرونی و قید (؟) و تسلیم شده برموجب اخراج (؟) در سنه ١٢٣٢ (؟)\n"
        "برموجب تمسک (؟) الحاج احمد سر خزینهٔ بیرونی و با فرمان شریف")
    CORRECT = (
        "به قرال اسوج اهدا و ارسال شده و بعد ازین\n"
        "خزینهٔ بیرونی وضع و تسلیم شده فرموده الواقع در سنه ١١٣٢\n"
        "برموجب ممهور تمسک الحاج احمد سر خزینهٔ بیرونی و با فرمان شریف")

    def test_missing_companions_are_reported_at_their_line(self):
        gaps = lex.review_draft(self.FIRST_DRAFT)["formula_gaps"]
        self.assertEqual([(g["line"], g["found"], g["look_for"][0]) for g in gaps],
                         [(2, "شده", "فرموده"), (2, "در سنه", "الواقع"), (3, "تمسک", "ممهور")])

    def test_open_spots_keep_kind_line_and_context(self):
        spots = lex.review_draft(self.FIRST_DRAFT)["open_spots"]
        self.assertEqual([s["kind"] for s in spots],
                         ["unread", "doubtful", "unread", "doubtful", "doubtful", "doubtful", "doubtful"])
        self.assertEqual((spots[0]["before"], spots[0]["after"]), (None, "در"))
        self.assertEqual((spots[1]["word"], spots[1]["before"], spots[1]["after"]), ("عیسی", "الحاج", "ابن"))
        self.assertEqual((spots[-1]["line"], spots[-1]["word"], spots[-1]["after"]), (3, "تمسک", "الحاج"))

    def test_complete_text_passes_and_only_the_last_predicate_is_checked(self):
        self.assertEqual(lex.review_draft(self.CORRECT), {"passed": True, "open_spots": [], "formula_gaps": []})

    def test_an_unread_gap_does_not_satisfy_a_formula(self):
        gaps = lex.review_draft("تسلیم شده [؟] الواقع در سنه")["formula_gaps"]
        self.assertEqual([g["found"] for g in gaps], ["شده"])
        self.assertFalse(lex.review_draft("تسلیم شده (؟) فرموده")["formula_gaps"])

    def test_doubtful_word_lists_other_forms_of_the_same_skeleton(self):
        spot = lex.review_draft("جماعت (?)\nحاسل (?)")["open_spots"][1]
        self.assertIn("حاصل", [c["matched_form"] for c in spot["same_or_near_skeleton"]])

    def test_cli(self):
        cmd = [sys.executable, "-B", "scripts/siyakat_lexicon.py", "--review"]
        for draft, code in ((self.FIRST_DRAFT, 1), (self.CORRECT, 0), ("  ", 2)):
            run = subprocess.run([*cmd, draft], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(run.returncode, code, run.stderr)

    def test_guides_only_link_to_existing_files(self):
        for page in (ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md"))):
            for link in re.findall(r"\]\(([^)#]+)\)", page.read_text(encoding="utf8")):
                if "://" not in link:
                    self.assertTrue((page.parent / link).resolve().exists(), f"{page.name}: {link}")


class UncertainReadings(unittest.TestCase):
    def test_one_missing_letter_in_an_inflected_root(self):
        for query, root in (("مزعه‌ها", "مزرعه"), ("متویان", "متولی"), ("مقاعه‌ها", "مقاطعه")):
            with self.subTest(query=query):
                matches = lex.search_lexicon(rasm_q=query)
                roots = [m for m in matches if m["ottoman"] == root]
                self.assertTrue(roots)
                self.assertIn("stemmed_near", roots[0]["match_tier"])
                self.assertFalse(any(m["ottoman"] == root for m in
                                     lex.search_lexicon(rasm_q=query, strict=True)))

    def test_no_fuzzy_expansion_of_short_or_twice_damaged_stems(self):
        for query, unexpected in (("درها", "دفتر"), ("مخطعه‌ها", "مقاطعه"), ("مرها", "مرد")):
            self.assertNotIn(unexpected, [m["ottoman"] for m in lex.search_lexicon(rasm_q=query)])

    def test_preference_breaks_ties_without_removing_other_genres(self):
        hits = lex.search_lexicon(rasm_q="چفت", prefer_genres=["cizye"])
        self.assertEqual(hits[0]["genre"], "cizye")
        self.assertIn("tahrir", {h["genre"] for h in hits})
        hits = lex.search_lexicon(rasm_q="خانه", prefer_genres=["avariz"])
        self.assertEqual(hits[0]["ottoman"], "خانه")
        self.assertTrue(all(h["genre"] == "tahrir" for h in
                            lex.search_lexicon(rasm_q="چفت", genre_q="tahrir")))

    def test_derived_match_distinguishes_root_from_surrounding_phrase(self):
        hits = lex.search_lexicon(rasm_q="متولیان")
        self.assertEqual(hits[0]["ottoman"], "متولی")
        self.assertEqual(next(m for m in hits if m["ottoman"] == "در ذمت متولی")["matched_form"], "متولی")

    def test_same_skeleton_does_not_overwrite_the_supplied_spelling(self):
        for query in ("خلیل", "جلیل", "سبت", "سبب"):
            with self.subTest(query=query):
                match = lex.search_lexicon(rasm_q=query, strict=True)[0]
                self.assertEqual(match["matched_form"], query)
                self.assertIn("/", match["ottoman"])


class RasmScan(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(ROOT / "scripts/siyakat_lexicon.py"), *args],
                              text=True, capture_output=True)

    def test_scan_compares_boundaries_and_separate_hypotheses(self):
        proc = self.run_cli("--scan", "چوقه دار چفت", "--scan", "دفترخانه", "--prefer-genre", "cizye")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        first, second = json.loads(proc.stdout)["scans"]
        spans = {(row["start"], row["end"]): row["matches"] for row in first["spans"]}
        self.assertEqual(spans[1, 1][0]["matched_form"], "چوقه")
        self.assertEqual(spans[1, 2][0]["matched_form"], "چوقه‌دار")
        self.assertEqual(spans[3, 3][0]["genre"], "cizye")
        self.assertEqual(second["spans"][0]["matches"][0]["matched_form"], "دفتر خانه")
        self.assertIn(["دفتر", "خانه"], [[part["matched_form"] for part in s["parts"]]
                                       for s in second["splits"]])

    def test_missing_fragment_blocks_joins_and_short_splits_are_not_guessed(self):
        proc = self.run_cli("--scan", "چوقه [?] دار", "--scan", "چفت", "--strict")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        gap, short = json.loads(proc.stdout)["scans"]
        self.assertTrue(all(span["start"] == span["end"] for span in gap["spans"]))
        self.assertEqual(gap["spans"][1]["matches"], [])
        self.assertEqual(short["splits"], [])

    def test_strict_scan_keeps_three_part_phrase_and_excludes_near_matches(self):
        proc = self.run_cli("--scan", "خارج از دفتر", "--scan", "مزعه‌ها", "--strict")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        phrase, imperfect = json.loads(proc.stdout)["scans"]
        self.assertIn("خارج از دفتر", [m["matched_form"] for s in phrase["spans"]
                                      if s["end"] - s["start"] == 2 for m in s["matches"]])
        self.assertFalse(imperfect["spans"][0]["matches"])

    def test_soft_genre_preference_in_single_query(self):
        proc = self.run_cli("--rasm", "چفت", "--prefer-genre", "cizye")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        hits = json.loads(proc.stdout)["matches"]
        self.assertEqual(hits[0]["genre"], "cizye")
        self.assertIn("tahrir", [m["genre"] for m in hits])

    def test_incompatible_filters_and_empty_scans_are_rejected(self):
        for options in (("--scan", "  "), ("--scan", "چفت", "--genre", "cizye", "--prefer-genre", "units"),
                        ("--query", "cift", "--prefer-genre", "cizye")):
            self.assertEqual(self.run_cli(*options).returncode, 2)

    def test_scan_does_not_label_one_word_with_a_whole_phrases_reading(self):
        hits = lex.scan_rasm("دار", strict=True)["spans"][0]["matches"]
        word = next(h for h in hits if h["matched_form"] == "دار")
        self.assertNotIn("latin", word)
        self.assertEqual(word["entry_ottoman"], "مهمان دار")
        self.assertEqual(word["entry_latin"], "mihmân-dâr")

    def test_split_does_not_hide_other_spellings_with_the_same_skeleton(self):
        splits = lex.scan_rasm("جلیلخانه", strict=True)["splits"]
        part = next(s for s in splits if s["cut"] == 4)["parts"][0]
        self.assertIn("alternatives", part)
        self.assertEqual({part["matched_form"], *part["alternatives"]}, {"خلیل", "جلیل"})

    def test_scan_avoids_duplicate_lexemes_and_joins_on_weak_evidence(self):
        hits = lex.scan_rasm("مزعهها")["spans"][0]["matches"]
        self.assertEqual([h["matched_form"] for h in hits].count("مزرعه"), 1)
        weak = lex.scan_rasm("در بر")["spans"]
        self.assertFalse(any(s["start"] != s["end"] for s in weak))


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

