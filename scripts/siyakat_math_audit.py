#!/usr/bin/env python3
"""Ottoman Siyaq numeral, calendar, metrology and ledger checks.

Run with --help for encode, decode, date, units and audit. Ledger examples
and assumptions are documented in references/04_defter_genres_and_merdiven.md.
"""

import argparse
import datetime
import json
import re
import sys
from fractions import Fraction

# Official Unicode Ottoman Siyaq Numbers (U+1ED00..U+1ED4F)
PRIMARY_UNITS = {
    1: ("\U0001ED01", "vâhid (ا)"),
    2: ("\U0001ED02", "isnân (ٮ)"),
    3: ("\U0001ED03", "selâse (لٮ)"),
    4: ("\U0001ED04", "erba'a (عا)"),
    5: ("\U0001ED05", "hamse (ها)"),
    6: ("\U0001ED06", "sitte (سا)"),
    7: ("\U0001ED07", "seb'a (سعا)"),
    8: ("\U0001ED08", "semâniye (ٮما)"),
    9: ("\U0001ED09", "tis'a (ٮعا)"),
}

TENS = {
    10: ("\U0001ED0A", "aşere (ع)"),
    20: ("\U0001ED0B", "işrîn (عسـ)"),
    30: ("\U0001ED0C", "selâsîn (لٮـ)"),
    40: ("\U0001ED0D", "erba'în (عـ)"),
    50: ("\U0001ED0E", "hamsîn (هـ)"),
    60: ("\U0001ED0F", "sittîn (سـ)"),
    70: ("\U0001ED10", "seb'în (سعـ)"),
    80: ("\U0001ED11", "semânîn (ٮمـ)"),
    90: ("\U0001ED12", "tis'în (ٮعـ)"),
}

HUNDREDS = {
    100: ("\U0001ED13", "mie (م)"),
    200: ("\U0001ED14", "mieteyn (مٮ)"),
    300: ("\U0001ED15", "selâsemie (لٮم)"),
    400: ("\U0001ED16", "erba'amie (عام)"),
    500: ("\U0001ED17", "hamsemie (هام)"),
    600: ("\U0001ED18", "sittemie (سام)"),
    700: ("\U0001ED19", "seb'amie (سعام)"),
    800: ("\U0001ED1A", "semânemie (ٮمام)"),
    900: ("\U0001ED1B", "tis'amie (ٮعام)"),
}

THOUSANDS = {
    1000: ("\U0001ED1C", "elf (الف)"),
    2000: ("\U0001ED1D", "elfeyn (الفی)"),
    3000: ("\U0001ED1E", "selâsetü âlâf"),
    4000: ("\U0001ED1F", "erba'atü âlâf"),
    5000: ("\U0001ED20", "hamsetü âlâf"),
    6000: ("\U0001ED21", "sittetü âlâf"),
    7000: ("\U0001ED22", "seb'atü âlâf"),
    8000: ("\U0001ED23", "semâniyetü âlâf"),
    9000: ("\U0001ED24", "tis'atü âlâf"),
}

TEN_THOUSANDS = {
    10000: ("\U0001ED25", "aşeretü âlâf"),
    20000: ("\U0001ED26", "işrîn elf"),
    30000: ("\U0001ED27", "selâsîn elf"),
    40000: ("\U0001ED28", "erba'în elf"),
    50000: ("\U0001ED29", "hamsîn elf"),
    60000: ("\U0001ED2A", "sittîn elf"),
    70000: ("\U0001ED2B", "seb'în elf"),
    80000: ("\U0001ED2C", "semânîn elf"),
    90000: ("\U0001ED2D", "tis'în elf"),
}

ELF = "\U0001ED1C"
MARRATAN = "\U0001ED2E"       # OTTOMAN SIYAQ MARRATAN (kerre / merreten multiplier)
FRACTION_HALF = "\U0001ED3C"  # OTTOMAN SIYAQ FRACTION ONE HALF (nısf / buçuk)
FRACTION_SIXTH = "\U0001ED3D" # OTTOMAN SIYAQ FRACTION ONE SIXTH (südüs)

# CRITICAL UNICODE ALIGNMENT:
# U+1ED01 is used for 1 in compounds; U+1ED2F..U+1ED36 are ALTERNATE NUMBER TWO..NINE!
UNIT_IN_COMPOUND = {1: "\U0001ED01", **{n: chr(0x1ED2D + n) for n in range(2, 10)}}
TT_VALUES = {Fraction(v) for v in TEN_THOUSANDS}

DECODE_MAP = {}
for tbl in (PRIMARY_UNITS, TENS, HUNDREDS, THOUSANDS, TEN_THOUSANDS):
    for val, (ch, _) in tbl.items():
        DECODE_MAP[ch] = Fraction(val)
for n in range(2, 10):
    DECODE_MAP[chr(0x1ED2D + n)] = Fraction(n)
DECODE_MAP["\U0001ED37"] = Fraction(10)     # ALTERNATE NUMBER TEN
DECODE_MAP["\U0001ED38"] = Fraction(400)    # ALTERNATE NUMBER FOUR HUNDRED
DECODE_MAP["\U0001ED39"] = Fraction(600)    # ALTERNATE NUMBER SIX HUNDRED
DECODE_MAP["\U0001ED3A"] = Fraction(2000)   # ALTERNATE NUMBER TWO THOUSAND
DECODE_MAP["\U0001ED3B"] = Fraction(10000)  # ALTERNATE NUMBER TEN THOUSAND
DECODE_MAP[FRACTION_HALF] = Fraction(1, 2)
DECODE_MAP[FRACTION_SIXTH] = Fraction(1, 6)

KIST_DAYS = {
    "masar": 89,  # Muharrem (30) + Safer (29) + Rebîülevvel (30) = 89
    "recec": 88,  # Rebîülâhir (29) + Cemâziyelevvel (30) + Cemâziyelâhir (29) = 88
    "resen": 89,  # Receb (30) + Şa'bân (29) + Ramazân (30) = 89
    "lezez": 88,  # Şevvâl (29) + Zilkade (30) + Zilhicce (29, kebîse yılında 30 -> 89)
}

BASE96_FRACTIONS = {
    "nısf (1/2, buçuk)": Fraction(1, 2),
    "sülüs (1/3 = 32/96)": Fraction(1, 3),
    "sülüsân (2/3 = 64/96)": Fraction(2, 3),
    "rub' (1/4 = 24/96)": Fraction(1, 4),
    "3 rub' (3/4 = 72/96)": Fraction(3, 4),
    "südüs (1/6 = 16/96)": Fraction(1, 6),
    "5 südüs (5/6 = 80/96)": Fraction(5, 6),
    "sümün (1/8 = 12/96)": Fraction(1, 8),
    "tüs' (1/9)": Fraction(1, 9),
    "öşr (1/10)": Fraction(1, 10),
    "kırat / tassûc (1/24 = 4/96)": Fraction(1, 24),
    "habbe / şa'îre (1/96)": Fraction(1, 96),
}

LOOKALIKE_PAIRS = ((6, 8), (7, 9), (4, 6), (2, 3), (1, 2))


def parse_qty(x) -> Fraction:
    """Read a decimal, a fraction or a mixed number. Missing values are not zero."""
    if isinstance(x, bool) or x is None:
        raise ValueError(f"Sayısal değer bekleniyor: {x!r}")
    if isinstance(x, (int, Fraction)):
        return Fraction(x)
    s = str(x).strip().replace(",", ".").replace("٫", ".")
    for symbol, value in (("½", "1/2"), ("⅙", "1/6"), ("¼", "1/4"),
                          ("¾", "3/4"), ("⅓", "1/3"), ("⅔", "2/3")):
        s = s.replace(symbol, " " + value)
    s = s.strip()
    mixed = re.fullmatch(r"([+-]?)(\d+)(?:\s*\+\s*|\s+)(\d+/\d+)", s)
    if mixed:
        sign, whole, part = mixed.groups()
        return (-1 if sign == "-" else 1) * (int(whole) + Fraction(part))
    return Fraction(s)


def _yuk_string(value: Fraction) -> str:
    yuks, remainder = divmod(value, 100_000)
    return (f"{yuks} yük " if yuks else "") + f"{remainder} akçe"


def _base96(value: Fraction) -> str:
    numerator = value * 96
    return f"{numerator}/96" if numerator.denominator == 1 else str(value)


def to_eastern_arabic(n) -> str:
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def _enc_below_100k(n: int, notes: list = None, cautions: list = None) -> str:
    g = []
    tt, rest = divmod(n, 10_000)
    if tt:
        th = rest // 1000
        if th:
            g.append(UNIT_IN_COMPOUND[th] + TEN_THOUSANDS[tt * 10_000][0])
            if notes is not None:
                notes.append(f"{th * 1000 + tt * 10_000} (Arapça sıra: önce binler '{th}', sonra onbinler '{tt * 10_000}')")
            if cautions is not None:
                cautions.append("11.000–99.000 arası siyakat sayılarında ÖNCE binler (1–9), SONRA onbinler (10.000–90.000) yazılır.")
            rest %= 1000
        else:
            g.append(TEN_THOUSANDS[tt * 10_000][0])
            if notes is not None:
                notes.append(f"{tt * 10_000} ({TEN_THOUSANDS[tt * 10_000][1]})")
    th, rest = divmod(rest, 1000)
    if th:
        g.append(THOUSANDS[th * 1000][0])
        if notes is not None:
            notes.append(f"{th * 1000} ({THOUSANDS[th * 1000][1]})")
    hu, rest = divmod(rest, 100)
    if hu:
        g.append(HUNDREDS[hu * 100][0])
        if notes is not None:
            notes.append(f"{hu * 100} ({HUNDREDS[hu * 100][1]})")
        if cautions is not None and hu in (6, 8):
            cautions.append("600 (sittemie) ile 800 (semânemie) başlangıç kıvrımına dikkat edin.")
    te, un = divmod(rest, 10)
    if te and un:
        g.append(UNIT_IN_COMPOUND[un] + TENS[te * 10][0])
        if notes is not None:
            notes.append(f"{te * 10 + un} (Arapça sıra: önce birler '{un}', sonra onlar '{te * 10}')")
        if cautions is not None:
            cautions.append("11–99 arası bileşik sayılarda ÖNCE birler (sağda veya 10'un altında), SONRA onlar (solda/üstte) yazılır.")
    elif te:
        g.append(TENS[te * 10][0])
        if notes is not None:
            notes.append(f"{te * 10} ({TENS[te * 10][1]})")
    elif un:
        g.append(PRIMARY_UNITS[un][0])
        if notes is not None:
            notes.append(f"{un} ({PRIMARY_UNITS[un][1]})")
    if cautions is not None and te in (6, 8):
        cautions.append("60 (sittîn) ile 80 (semânîn) ayrımına dikkat edin.")
    return "".join(g)


def encode_whole(n: int, notes: list = None, cautions: list = None) -> str:
    if n < 0:
        raise ValueError("Negatif değer için siyakat işareti yok.")
    if n == 0:
        return ""
    if n < 100_000:
        return _enc_below_100k(n, notes, cautions)
    high, low = divmod(n, 1000)
    if high < 1000:
        if cautions is not None:
            cautions.append("100.000 ve katları 'mie elf' (100 × 1000) veya Osmanlı defterlerinde 'yük' (100.000 akçe) tertibiyle yazılır.")
        # Pandey L2/17-348R, p. 11: 110,000 = ONE HUNDRED + TEN THOUSAND.
        if high % 100 >= 10:
            hundred_k = (high // 100) * 100
            rem_k = (high % 100) * 1000
            if notes is not None:
                notes.append(f"{hundred_k}.000 ({HUNDREDS[hundred_k][1]} — {hundred_k // 100} yük bileşik başı)")
            head = HUNDREDS[hundred_k][0] + _enc_below_100k(rem_k, notes, cautions)
        else:
            sub_notes = [] if notes is not None else None
            head = _enc_below_100k(high, sub_notes, cautions) + ELF
            if notes is not None:
                notes.append(f"{high}.000 ('{high} × elf' [{', '.join(sub_notes)}] / {high // 100} yük küsuru)")
    else:
        # 1,000,000+ -> "... merreten elf"
        sub_notes = [] if notes is not None else None
        head = encode_whole(high, sub_notes, cautions) + MARRATAN + ELF
        if notes is not None:
            notes.append(f"{high}.000 ('{high} merreten elf' [{'; '.join(sub_notes)}] / {n // 100000} yük)")
        if cautions is not None:
            cautions.append("Milyonlar 'elf merreten elf' (1000 × 1000) veya 'kerre yüz bin / yük' kalıbıyla yazılır.")
    tail = _enc_below_100k(low, notes, cautions) if low else ""
    return head + tail


def encode_siyaq(raw_val: str) -> dict:
    frac = parse_qty(raw_val)
    if frac < 0:
        raise ValueError("Negatif tutarlar siyakat rakamıyla kodlanamaz.")
    whole = int(frac)
    rem = frac - whole
    notes, cautions = [], []
    glyph_str = encode_whole(whole, notes, cautions)

    if rem == Fraction(1, 2):
        glyph_str += FRACTION_HALF
        notes.append("+ 1/2 (nısf / buçuk — en küçük basamağın ALTINA konur)")
    elif rem == Fraction(1, 6):
        glyph_str += FRACTION_SIXTH
        notes.append("+ 1/6 (südüs — tam sayının altına konur)")
    elif rem > 0:
        notes.append(f"+ kesir {rem} ({_base96(rem)})")
        cautions.append("Kesir bu kodlayıcıda gösterilemiyor. Tam değer için exact_fraction alanını kullanın.")
    if not frac:
        cautions.append("Siyakat rakamları arasında sıfır işareti yoktur.")
    supported = bool(frac) and rem in (0, Fraction(1, 2), Fraction(1, 6))
    return {
        "input": str(raw_val),
        "exact_value": int(frac) if frac.denominator == 1 else str(frac),
        "exact_fraction": str(frac),
        "unicode_ottoman_siyaq": glyph_str if supported else None,
        "unicode_complete": supported,
        "eastern_arabic_indic": to_eastern_arabic(whole) + (" + " + to_eastern_arabic(rem) if rem else ""),
        "ottoman_yuk_breakdown": _yuk_string(frac),
        "fiscal_note": "Akçe varsayımıyla örnek karşılıklar. Kur ve kese değerini belgeden doğrulayın.",
        "fiscal_equivalents_akce": {
            "yuk_100k": round(float(frac) / 100000.0, 5),
            "kise_rumi_50k": round(float(frac) / 50000.0, 5),
            "gurus_at_120_akce": round(float(frac) / 120.0, 2),
        },
        "morphology_rtl": notes,
        "paleographic_cautions": list(dict.fromkeys(cautions)),
    }


def _small_group(values):
    """Parse one group below 100,000 in logical (right-to-left) input order."""
    total = sum(values)
    for i, value in enumerate(values[:-1]):
        if 1 <= value <= 9 and values[i + 1] in TT_VALUES:
            total += value * 999
    # Compare values, not glyphs, so primary and alternate forms both work.
    if total >= 100_000 or [DECODE_MAP[c] for c in _enc_below_100k(total)] != values:
        raise ValueError("Basamak sırası tanınmadı. Ayrı tutarları tek dizi olarak girmeyin.")
    return total


def _decode_whole(values):
    if MARRATAN in values:
        pos = len(values) - 1 - values[::-1].index(MARRATAN)
        rest = values[pos + 1:]
        if not pos or not rest:
            raise ValueError("Merreten çarpanının iki tarafı da gerekli.")
        if rest[:2] == [100, 1000]:
            scale, tail = 100_000, rest[2:]
        elif rest[0] == 1000:
            scale, tail = 1000, rest[1:]
        else:
            raise ValueError("Merreten sonrasında elf veya mie elf bekleniyor.")
        return _decode_whole(values[:pos]) * scale + _decode_whole(tail)
    if 1000 in values[1:]:
        pos = values.index(1000, 1)
        multiplier = _small_group(values[:pos])
        if multiplier < 100:
            raise ValueError("Elf çarpanından önce yüzlük veya daha büyük bir grup bekleniyor.")
        return multiplier * 1000 + _small_group(values[pos + 1:])
    if values and 100 <= values[0] <= 900:
        for pos in (1, 2):
            if len(values) > pos and values[pos] in TT_VALUES:
                return values[0] * 1000 + _small_group(values[1:])
    return _small_group(values)


def decode_siyaq(s: str) -> dict:
    tokens, values = [], []
    digits = "".join(s.split()).removesuffix(".")
    if not digits:
        raise ValueError("Siyakat rakamı bulunamadı.")
    for c in digits:
        token = {"char": c, "codepoint": f"U+{ord(c):04X}"}
        if c == MARRATAN:
            values.append(c)
            token["role"] = "MARRATAN (× multiplier)"
        elif c in DECODE_MAP:
            value = DECODE_MAP[c]
            values.append(value if value < 1 else int(value))
            token["value"] = str(value)
        else:
            raise ValueError(f"Tanınmayan siyakat karakteri: {c!r} (U+{ord(c):04X})")
        tokens.append(token)
    part = Fraction(0)
    if isinstance(values[-1], Fraction):
        part = values.pop()
    if any(isinstance(v, Fraction) for v in values):
        raise ValueError("Yalnız sonda tek kesir işareti desteklenir.")
    total = _decode_whole(values) + part
    return {
        "input": s,
        "numeric_value": int(total) if total.denominator == 1 else float(total),
        "exact_fraction": str(total),
        "ottoman_yuk_breakdown": _yuk_string(total),
        "tokens": tokens,
    }


def diagnose_delta(delta: Fraction, running_sum: Fraction = None, stated_total: Fraction = None) -> list:
    """Offer checks compatible with the discrepancy, without assuming a currency."""
    diff = abs(delta)
    if not diff:
        return []
    hints = []
    if diff == Fraction(1, 2):
        hints.append("Buçuk işaretinin atlanıp atlanmadığını kontrol edin.")
    elif diff.denominator != 1:
        hints.append(f"Kesirleri kontrol edin. Mutlak fark {_base96(diff)}.")
    elif running_sum is not None and stated_total is not None:
        # Only name a pair if the compared amounts actually differ at that place.
        for scale in (1, 10, 100, 1000, 10000):
            if diff not in (scale, 2 * scale):
                continue
            a, b = sorted((abs(running_sum) // scale % 10, abs(stated_total) // scale % 10))
            if (a, b) in LOOKALIKE_PAIRS and diff == (b - a) * scale:
                hints.append(f"Yazılı tutarda {a * scale} ve {b * scale} işaretlerini karşılaştırın.")
        if diff % 9 == 0 and diff <= 81 and running_sum >= 0 and stated_total >= 0:
            a, b = int(running_sum), int(stated_total)
            if a // 100 == b // 100 and a % 100 == (b % 10) * 10 + b // 10 % 10:
                hints.append("Son iki basamağın sırasını kontrol edin.")
        if running_sum > 0 and stated_total > 0:
            ratio = Fraction(stated_total, running_sum)
            if ratio in (3, 40, 120, Fraction(1, 3), Fraction(1, 40), Fraction(1, 120),
                         Fraction(3, 2), Fraction(2, 3), Fraction(4, 3), Fraction(3, 4)):
                hints.append(f"Yazılı tutarın hesaplanana oranı {ratio}. Birimleri ve varsa kuru kontrol edin.")
    return hints or ["Kalemlerin kapsamını, ekleri, düşümleri ve yazılı toplamı karşılaştırın."]


def _fmt_num(value):
    # Avoid reporting a nonzero discrepancy as 0.0 or repeating decimals as exact.
    if value.denominator == 1:
        return int(value)
    approx = round(float(value), 6)
    return approx if Fraction(str(approx)) == value else str(value)


def _count(raw, label):
    n = parse_qty(raw)
    if n < 0 or n.denominator != 1:
        raise ValueError(f"{label} negatif olmayan tam sayı olmalı.")
    return int(n)


def _first(data, *fields):
    values = [parse_qty(data[key]) for key in fields if key in data]
    if len(set(values)) > 1:
        raise ValueError(f"Çelişen alanlar: {', '.join(fields)}")
    return values[0] if values else None


def _check(report, name, computed, stated, *, fields=("computed", "stated", "delta"),
           hint=None, **details):
    delta = stated - computed
    diagnostics = []
    if delta:
        diagnostics = [hint] if hint else diagnose_delta(delta, computed, stated)
    report["checks"].append({
        "check": name, fields[0]: _fmt_num(computed), fields[1]: _fmt_num(stated),
        fields[2]: _fmt_num(delta), "delta_exact": str(delta), "passed": delta == 0,
        "diagnostics": diagnostics, **details,
    })


def _check_sum(report, name, amounts, stated):
    computed = sum((val for _, val in amounts), Fraction(0))
    if stated is not None:
        _check(report, name, computed, stated, fields=("computed_sum", "stated_total", "delta"))
        delta = abs(stated - computed)
        matches = [label for label, value in amounts if delta and abs(value) == delta]
        if matches:
            report["checks"][-1]["diagnostics"].insert(0, f"Fark şu kalemin tutarına eşit: {matches}.")
    return computed


def _line(report, item, label):
    stated = _first(item, "stated") if item.get("stated") is not None else None
    if "qty" in item and "rate" in item:
        product = parse_qty(item["qty"]) * parse_qty(item["rate"])
        if stated is None:
            report["checks"].append({"check": f"line_inferred:{label}",
                                     "inferred_amount": _fmt_num(product),
                                     "note": "Tutar miktar × fiyattan çıkarıldı."})
            return product
        _check(report, f"line_product:{label}", product, stated)
    if stated is None:
        raise ValueError(f"{label} için stated veya qty ve rate gerekli.")
    return stated


def _included(item):
    if not isinstance(item, dict) or not isinstance(item.get("include", True), bool):
        raise ValueError("Her kalem nesne, include ise true veya false olmalı.")
    return item.get("include", True)


def _tree(report, node, fallback):
    label = node.get("label", fallback)
    children = node.get("children", [])
    if not isinstance(children, list):
        raise ValueError("children bir dizi olmalı.")
    if not children:
        return _line(report, node, label)
    amounts = [(child.get("label", str(i)), _tree(report, child, f"{label}/{i}"))
               for i, child in enumerate(children, 1) if _included(child)]
    if not amounts:
        raise ValueError(f"{label} için toplama giren alt kalem yok.")
    stated = _first(node, "stated") if node.get("stated") is not None else None
    subtotal = _check_sum(report, f"merdiven_tree:{label}", amounts, stated)
    return stated if stated is not None else subtotal


def _audit_merdiven(report, data, total):
    if "stated_nefer" in data:
        count = _count(data["hane"], "hane") + _count(data["mucerred"], "mucerred")
        _check(report, "tahrir_nefer_check", count, _count(data["stated_nefer"], "nefer"),
               hint="Hâne ve mücerred dışındaki bîve, muaf vb. grupların kapsamını kontrol edin.")
    if "root" in data:
        if "items" in data or not isinstance(data["root"], dict):
            raise ValueError("root nesnesi ve items dizisini ayrı denetleyin.")
        root = data["root"]
        if not _included(root):
            raise ValueError("root toplam dışında bırakılamaz.")
        gross = _tree(report, root, "root")
        if total is not None:
            _check(report, "root_total", gross, total)
        return gross
    if "items" in data:
        amounts = []
        for i, item in enumerate(data["items"], 1):
            if _included(item):
                label = item.get("label", f"kalem_{i}")
                amounts.append((label, _line(report, item, label)))
        if not amounts:
            raise ValueError("Toplama giren kalem yok.")
        return _check_sum(report, "merdiven_or_yekun_sum", amounts, total)
    return None


def _audit_mevacib(report, data, total):
    sources = [k for k in ("yevmi_list", "groups", "sum_individual_yevmi") if k in data]
    if len(sources) > 1:
        raise ValueError("Yevmiyeler için tek veri kaynağı seçin.")
    counted = daily = None
    if "yevmi_list" in data:
        entries = data["yevmi_list"]
        counted = len(entries)
        daily = sum(map(parse_qty, entries), Fraction(0))
    elif "groups" in data:
        counted, daily = 0, Fraction(0)
        for group in data["groups"]:
            if not _included(group):
                continue
            n = _count(group["nefer"], "nefer")
            wage = _first(group, "rate", "yevmi")
            if wage is None:
                raise ValueError("Her grupta rate veya yevmi gerekli.")
            counted += n
            daily += n * wage
    elif sources:
        daily = parse_qty(data["sum_individual_yevmi"])

    nefer = _first(data, "neferen", "stated_nefer")
    if nefer is not None:
        if counted is None:
            raise ValueError("Nefer denetimi için yevmi_list veya groups gerekli.")
        individual = "yevmi_list" in data
        _check(report, "neferen_headcount" if individual else "neferen_group_sum",
               counted, _count(nefer, "neferen"),
               fields=("counted_entries", "stated_neferen", "delta") if individual else ("computed", "stated", "delta"),
               hint="Reft, terfi, vefat ve mükerrer kayıtları kontrol edin.")

    stated_daily = _first(data, "stated_yevmi_total", "stated_yevmiye")
    if stated_daily is not None and daily is not None:
        _check(report, "yevmi_sum", daily, stated_daily)
    if total is None:
        return None
    wage = stated_daily if stated_daily is not None else daily
    if wage is None:
        raise ValueError("Kıst denetimi için yevmiye tutarı gerekli.")
    kist = str(data.get("kist", "")).strip().lower().replace("ş", "s")
    quarters = _count(data.get("quarters", 1), "quarters")
    leap = data.get("leap", False)
    if not quarters or not isinstance(leap, bool) or (kist and kist not in KIST_DAYS):
        raise ValueError("Kıst adı, kıst sayısı veya leap alanı geçersiz.")
    if "days_per_quarter" in data:
        days = parse_qty(data["days_per_quarter"]) * quarters
        if days <= 0:
            raise ValueError("Kıst süresi pozitif olmalı.")
        rule = "days_per_quarter"
    elif kist:
        order = ["masar", "recec", "resen", "lezez"]
        start = order.index(kist)
        if start + quarters > 4:
            raise ValueError("Yıl aşan kıstları ayrı denetleyin veya days_per_quarter girin.")
        days = sum(KIST_DAYS[q] + int(q == "lezez" and leap) for q in order[start:start+quarters])
        rule = f"{kist}, hesabî takvim"
        report["assumptions"].append("Kıst süresi hesabî aylardan alındı. Defterdeki ödeme usulünü kontrol edin.")
    else:
        days = Fraction(177, 2) * quarters
        rule = "88,5 günlük ulûfe hesabı"
        report["assumptions"].append(rule)
    expected = wage * days
    _check(report, f"mevacib_kist_total ({rule})", expected, total,
           fields=("expected_primary", "stated", "delta_from_primary"),
           matched_day_convention=rule if expected == total else None, days=_fmt_num(days))
    if expected != total and wage:
        report["checks"][-1]["diagnostics"].insert(0, f"Yazılı tutar / yevmiye = {total / wage} gün. Kıst usulünü kontrol edin.")
    return expected


def _audit_cizye(report, data, total):
    rates, counts = data.get("rates", {}), data.get("evrak", {})
    levels = ("ala", "evsat", "edna")
    if not isinstance(rates, dict) or not isinstance(counts, dict) or set(counts).union(rates).difference(levels):
        raise ValueError("rates ve evrak alanlarında ala, evsat, edna anahtarlarını kullanın.")
    if not counts and not any("evrak_" + k in data for k in levels):
        raise ValueError("Cizye denetimi için evrak sayıları gerekli.")
    numbers = {k: _count(data.get("evrak_" + k, counts.get(k, 0)), k) for k in levels}
    if "stated_nefer" in data:
        _check(report, "cizye_evrak_nefer_sum", sum(numbers.values()),
               _count(data["stated_nefer"], "stated_nefer"), hint="Muaf ve gürîhte kayıtların kapsamını kontrol edin.")
    if total is None:
        return None
    amount = (parse_qty(data.get("maiset", 0))
              + parse_qty(data.get("kalemiyye", 0))
              + parse_qty(data.get("gulamiyye_or_harci", 0)))
    ala = data.get("rate_ala", rates.get("ala"))
    for k, divisor in zip(levels, (1, 2, 4)):
        if not numbers[k]:
            continue
        rate = data.get("rate_" + k, rates.get(k))
        if rate is None:
            if data.get("assume_421") is not True or ala is None:
                raise ValueError(f"{k} tarifesi eksik. Yalnız belgede dayanak varsa assume_421 kullanın.")
            rate = parse_qty(ala) / divisor
            report["assumptions"].append(f"{k} tarifesi 4/2/1 oranından çıkarıldı: {rate}")
        amount += numbers[k] * parse_qty(rate)
    _check(report, "cizye_total", amount, total,
           hint="Evrak sayılarını, sınıf tarifelerini ve maîşet veya kalemiyye eklerini kontrol edin.")
    return amount


def _audit_households(report, data, total):
    if report["type"] == "avariz":
        units = _first(data, "avarizhane", "avarizhanesi", "stated_avarizhanesi", "hane")
        if data.get("communities"):
            counts = [_first(c, "avarizhanesi", "avarizhane")
                      for c in data["communities"] if _included(c)]
            if not counts or None in counts:
                raise ValueError("Avârızhâne sayısı eksik.")
            computed = sum(counts, Fraction(0))
            if units is not None:
                _check(report, "avarizhanesi_community_sum", computed, units,
                       hint="Toplama giren birimleri ve kesirleri kontrol edin.")
            units = computed
        if total is None:
            return None
        rate = _first(data, "rate", "rate_per_avarizhanesi")
        if units is None or rate is None:
            raise ValueError("Avârızhâne sayısı ve birim fiyat gerekli.")
        amount = units * rate
        report["assumptions"].append("Avârızhâne vergi birimidir. Gerçek hâne sayısı ayrıca araştırılmalı.")
    else:
        amount = parse_qty(data["hane"]) * parse_qty(data["rate"])
        bive = parse_qty(data.get("bive", 0))
        if bive:
            amount += bive * parse_qty(data["bive_rate"])
    amount += (parse_qty(data.get("maiset", 0))
               + parse_qty(data.get("kalemiyye", 0))
               + parse_qty(data.get("gulamiyye_or_harci", 0)))
    if total is not None:
        _check(report, report["type"] + "_total", amount, total)
    return amount


def audit_ledger(payload: dict) -> dict:
    if not isinstance(payload, dict) or not isinstance(payload.get("type", ""), str):
        raise ValueError("Denetim girdisi bir JSON nesnesi olmalı.")
    for field in ("items", "groups", "yevmi_list", "communities"):
        if field in payload and not isinstance(payload[field], list):
            raise ValueError(f"{field} bir dizi olmalı.")
    kind = payload.get("type", "merdiven").strip().lower()
    report = {"type": kind, "checks": [], "assumptions": []}
    total = _first(payload, "stated_total", "stated_yekun")
    if kind == "mevacib":
        total = _first(payload, "stated_total", "stated_yekun", "stated_mevacib_total")
        computed = _audit_mevacib(report, payload, total)
    elif kind == "cizye":
        computed = _audit_cizye(report, payload, total)
    elif kind in ("cizye_hane", "avariz"):
        computed = _audit_households(report, payload, total)
    elif kind in ("merdiven", "tahrir", "evkaf", "mukataa"):
        computed = _audit_merdiven(report, payload, total)
    else:
        raise ValueError(f"Bilinmeyen defter türü: {kind}")
    if total is not None and computed is None and "deductions_minha" not in payload:
        raise ValueError("Yazılı yekûnu sınamak için alt kalemler gerekli.")
    if "deductions_minha" in payload or "stated_baki" in payload:
        gross = total if total is not None else computed
        if gross is None:
            raise ValueError("Bâkî için ana tutar gerekli.")
        raw = payload["deductions_minha"]
        minha = sum(map(parse_qty, raw), Fraction(0)) if isinstance(raw, list) else parse_qty(raw)
        _check(report, "minha_subtraction", gross - minha, parse_qty(payload["stated_baki"]),
               fields=("computed_baki", "stated_baki", "delta"))
    comparisons = [c["passed"] for c in report["checks"] if "passed" in c]
    report["all_passed"] = bool(comparisons) and all(comparisons)
    if not comparisons:
        report["error"] = "Karşılaştırılacak yazılı değer veya alt kalem yok."
    return report


def convert_units(amount_str: str, unit: str, gurus_akce_rate: int = 120) -> dict:
    u = unit.lower()
    if u == "fractions":
        return {"base96_fractions": {
            k: f"{v} (= {_base96(v)})" if (v * 96).denominator == 1 else f"{v} (96 paydasına tam çevrilemez)"
            for k, v in BASE96_FRACTIONS.items()}}
    qty = parse_qty(amount_str)
    if gurus_akce_rate <= 0:
        raise ValueError("--rate pozitif olmalı.")
    if u in ("hasene", "altin", "altın", "serifi"):
        return {"input": f"{qty} {unit}", "akce": _fmt_num(qty * gurus_akce_rate),
                "assumption": f"1 {unit} = {gurus_akce_rate} akçe. Defterdeki kuru kontrol edin."}
    # Keep the two historic purse bases independent even when a different exchange rate is supplied.
    rates = {
        "akce": (1, ("akce", "akçe")),
        "para": (Fraction(gurus_akce_rate, 40), ("para", "pâre")),
        "gurus": (gurus_akce_rate, ("gurus", "guruş", "kurus", "kuruş", "esedi")),
        "yuk": (100000, ("yuk", "yük", "himl")),
        "kise_50000_akce": (50000, ("kise", "kîse", "kise-rumi")),
        "kise_500_gurus": (500 * gurus_akce_rate, ("kise-500",)),
        "kise_misri_625_gurus": (625 * gurus_akce_rate, ("kise-misri", "misri")),
    }
    for factor, aliases in rates.values():
        if u in aliases:
            akce = qty * factor
            return {"input": f"{qty} {unit}",
                    "assumption": f"Örnek hesapta 1 guruş = {gurus_akce_rate} akçe = 40 para. Belge kurunu ve kese türünü doğrulayın.",
                    **{key: _fmt_num(akce / rate) for key, (rate, _) in rates.items()}}
    amount = float(qty)
    if u in ("okka", "kiyye", "kıyye", "vukiyye"):
        return {"input": f"{amount} kıyye/okka", "dirhem (×400)": amount * 400.0, "kg (×1.2828)": round(amount * 1.2828, 4), "kantar (/44)": round(amount / 44.0, 5)}
    if u == "dirhem":
        return {"input": f"{amount} dirhem", "okka (/400)": round(amount / 400.0, 5), "gram (×3.207)": round(amount * 3.207, 3), "miskal (/1.5)": round(amount / 1.5, 4)}
    if u == "kantar":
        return {"input": f"{amount} kantar", "okka (×44)": amount * 44.0, "lodra (×100)": amount * 100.0, "kg (×56.443)": round(amount * 56.4432, 3)}
    if u == "lodra":
        return {"input": f"{amount} lodra", "kantar (/100)": amount / 100.0, "dirhem (×176)": amount * 176.0, "kg (×0.5644)": round(amount * 0.56443, 4)}
    if u in ("kile", "keyl"):
        return {
            "input": f"{amount} kile-i İstanbul (UYARI: Yalnız İstanbul kilesi = 20 okka buğday esas alınmıştır! Diyarbekir, Amid, Bursa, Konya, Erzurum ve Mısır [irdeb] mahallî kileleri farklıdır; sancak kanunnâmesini kontrol edin!)",
            "sinik (×4)": amount * 4.0,
            "okka_bugday (×20)": amount * 20.0,
            "kg_bugday (×25.656)": round(amount * 25.656, 3),
            "mud_20_kile (/20)": round(amount / 20.0, 4),
        }
    if u in ("sinik", "şinik"):
        return {"input": f"{amount} şinik (1/4 İstanbul kilesi)", "kile_istanbul (/4)": amount / 4.0, "okka_bugday (×5)": amount * 5.0}
    if u in ("mud", "müd", "mudd"):
        return {"input": f"{amount} müd (20 İstanbul kilesi standardı; bazı sancaklarda 16 veya 24 kile olabilir)", "kile_istanbul": amount * 20.0, "kg_bugday (~513.12 kg)": round(amount * 513.12, 2)}
    raise ValueError(f"Bilinmeyen birim: {unit}")


def _hijri_start(year):
    return datetime.date(622, 7, 19) + datetime.timedelta(
        days=354 * (year - 1) + (11 * year + 3) // 30)


def _julian_to_gregorian(year, month, day):
    # Count from the start of the Julian month, including 29 Feb 1900.
    y = year - int(month <= 2)
    offset = y // 100 - y // 400 - 2
    days = (31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if day > days[month - 1]:
        raise ValueError("Geçersiz Jülyen gün.")
    return datetime.date(year, month, 1) + datetime.timedelta(days=offset + day - 1)


def _march_entry(year):
    """Julian year whose 1 March falls in the tabular Hijri year, if any."""
    first, end = _hijri_start(year), _hijri_start(year + 1)
    return next((y for y in range(first.year, end.year + 1)
                 if first <= _julian_to_gregorian(y, 3, 1) < end), None)


def convert_date(year: int, month: int = None, day: int = 1, cal: str = "hijri") -> dict:
    if month is None:
        month = 3 if cal == "mali" and year <= 1333 else 1
    if year < 1 or not 1 <= month <= 12 or not 1 <= day <= 31:
        raise ValueError("Geçersiz yıl, ay veya gün.")
    if cal == "hijri":
        leap = ((11 * year + 14) % 30) < 11
        if day > (30 if month % 2 or (month == 12 and leap) else 29):
            raise ValueError("Gün hesabî Hicrî takvimde yok. Hilâl gözlemi ve belge tarihini ayrıca kontrol edin.")
        days = 29 * (month - 1) + month // 2 + day - 1
        greg = _hijri_start(year) + datetime.timedelta(days=days)
        return {
            "calendar": "Hicrî (hesabî, hilâl gözlemine göre gün farkı olabilir)",
            "hijri": f"{day:02d}.{month:02d}.{year}",
            "hijri_leap_year_kebise": leap,
            "mevacib_kist": ("Masar", "Recec", "Reşen", "Lezez")[(month - 1) // 3],
            "gregorian_approx": greg.isoformat(),
            "sivis_warning": "Malî yıl bağlantısı varsa sıvış cetvelini kontrol edin." if year < 1256 and _march_entry(year) is None else None,
        }
    if cal != "mali":
        raise ValueError(f"Bilinmeyen takvim: {cal}")
    note = None
    if year < 1256:
        # Before the fixed offset, estimate the year from the Julian 1 March
        # that falls inside the given lunar year. Some years have no such day.
        start = _march_entry(year)
        if start is None:
            raise ValueError("Bu Hicrî yılda hesabî 1 Mart yok. Sıvış ihtimalini dönem cetvelinden inceleyin.")
        note = "1256 öncesi için yalnız hesabî mart girişi tahmini. Dönemin sıvış cetveliyle doğrulayın."
    else:
        start = year + 584
    if year <= 1332:
        if year == 1332 and month == 2 and day > 15:
            raise ValueError("15 Şubat 1332 sonrasındaki gün 1 Mart 1333'tür.")
        greg = _julian_to_gregorian(start + int(month < 3), month, day)
        label = "Rûmî / Malî (Jülyen, yılbaşı 1 Mart)"
    else:
        if year == 1333 and month < 3:
            raise ValueError("1333 Mart ile başlar ve Aralık ile biter.")
        greg = datetime.date(start, month, day)
        label = "Rûmî (Gregoryen günler, 1334'ten itibaren ocak yılbaşı)"
        if year > 1341:
            note = "Tarih Rûmî sivil takvimin uygulama dönemi dışına taşar. Yıl sistemini doğrulayın."
    return {"calendar": label, "mali_year": year, "month": month, "day": day,
            "gregorian_approx": greg.isoformat(), "sivis_note": note}


def main():
    ap = argparse.ArgumentParser(description="Ottoman Siyakat Numeral, Calendar, Metrology & Merdiven Math Auditor")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_enc = sub.add_parser("encode", help="Encode number or fraction ('28560.5', '12 1/2') to Unicode Ottoman Siyaq")
    p_enc.add_argument("number", help="Number or fraction string")

    p_dec = sub.add_parser("decode", help="Decode Unicode Ottoman Siyaq string")
    p_dec.add_argument("siyaq")

    p_uni = sub.add_parser("units", help="Convert Ottoman fiscal & metrology units")
    p_uni.add_argument("amount", help="Numeric/fractional amount (or 'fractions' to list base-96 fractions)")
    p_uni.add_argument("unit", nargs="?", help="akce | para | gurus | esedi | hasene | yuk | kise | kise-500 | kise-misri | okka | dirhem | kantar | lodra | kile | sinik | mud | fractions")
    p_uni.add_argument("--rate", type=int, default=120, help="Akçe per Guruş/Hasene rate (default: 120)")

    p_dt = sub.add_parser("date", help="Convert Hijri or Malî/Rûmî date to Gregorian & check Sıvış/Kıst")
    p_dt.add_argument("year", type=int)
    p_dt.add_argument("month", type=int, nargs="?", help="Hijri: 1=Muharrem..12=Zilhicce. Mali: 1=January, 3=March. Omit for the start of the year.")
    p_dt.add_argument("day", type=int, nargs="?", help="Omit for the start of the month.")
    p_dt.add_argument("--calendar", choices=["hijri", "mali"], default="hijri")

    p_aud = sub.add_parser("audit", help="Audit Merdiven, Tahrir, Mevacib, Cizye, or Avariz ledger JSON")
    p_aud.add_argument("json_payload", nargs="?", default="-", help="JSON string, '-' for stdin, or @path/to/file.json")

    args = ap.parse_args()
    try:
        if args.cmd == "encode":
            out = encode_siyaq(args.number)
        elif args.cmd == "decode":
            out = decode_siyaq(args.siyaq)
        elif args.cmd == "units":
            if args.amount.lower() == "fractions":
                out = convert_units("1", "fractions", args.rate)
            elif args.unit:
                out = convert_units(args.amount, args.unit, args.rate)
            else:
                ap.error("Birim gerekli. Örneğin units 1 akce")
        elif args.cmd == "date":
            out = convert_date(args.year, args.month, 1 if args.day is None else args.day, cal=args.calendar)
            if args.month is None:
                out["precision"] = "Yıl başlangıcı varsayıldı."
            elif args.day is None:
                out["precision"] = "Ay başlangıcı varsayıldı."
        elif args.cmd == "audit":
            raw = args.json_payload
            if raw == "-":
                raw = sys.stdin.read()
            elif raw.startswith("@"):
                with open(raw[1:], encoding="utf-8") as f:
                    raw = f.read()
            out = audit_ledger(json.loads(raw, parse_float=Fraction))
    except KeyError as exc:
        ap.error(f"Eksik alan: {exc}")
    except (ValueError, ArithmeticError, OSError, TypeError) as exc:
        ap.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if args.cmd == "audit" and not out["all_passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
