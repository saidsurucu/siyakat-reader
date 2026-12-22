#!/usr/bin/env python3
"""
siyakat_lexicon.py — Siyakat Abbreviations (Rumûzât), Unpointed Rasm Solver, Lexicon & Unicode Linter.

Usage:
  1. `python3 siyakat_lexicon.py --rasm "مسر"`     -> Loose unpointed Siyakat skeleton match (default loose; `--strict` optional).
  2. `python3 siyakat_lexicon.py --sigil "ق"`      -> All meanings of single/multi-letter Siyakat sigil by defter genre.
  3. `python3 siyakat_lexicon.py --query "evsat"`  -> Keyword search across Latin, Ottoman Unicode, and meanings.
  4. `python3 siyakat_lexicon.py --genre cizye`    -> Filter formulas/terms for a specific register genre:
                                                      hijri | mevacib | merdiven | tahrir | cizye | evkaf |
                                                      avariz | mukataa | timar | kontrol | units | ehli_hiref |
                                                      tezkire | lugat
  5. `python3 siyakat_lexicon.py --lint "<metin_veya_@dosya>"`
                                                   -> Audits Ottoman Arabic-script transcription against
                                                      `ottoman-ocr-unicode` rules (flags U+0643/064A/0649/0629/06C0/06C1/06F0-06F9).
  6. `python3 siyakat_lexicon.py --scan "دفترخانه" --scan "دفتر خانه" --prefer-genre tahrir`
                                                   -> Compare alternative readings and word boundaries.
  7. `python3 siyakat_lexicon.py --review "<metin_veya_@dosya>"`
                                                   -> Final check of a draft: lists every unread or doubtful spot
                                                      and every formula whose usual companion word is absent.
"""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import sys
import unicodedata

RASM_MAP = {
    "آ": "ا", "أ": "ا", "إ": "ا", "ٱ": "ا", "ا": "ا",
    "ب": "ٮ", "پ": "ٮ", "ت": "ٮ", "ث": "ٮ", "ٮ": "ٮ",
    "ن": "ں",
    "ی": "ی", "\u064a": "ی", "\u0649": "ی", "ئ": "ی",
    "ج": "ح", "چ": "ح", "ح": "ح", "خ": "ح",
    "د": "د", "ذ": "د",
    "ر": "ر", "ز": "ر", "ژ": "ر",
    "س": "س", "ش": "س",
    "ص": "ص", "ض": "ص",
    "ط": "ط", "ظ": "ط",
    "ع": "ع", "غ": "ع",
    "ف": "ڡ", "ق": "ڡ", "ڡ": "ڡ", "ڧ": "ڡ",
    "ک": "ک", "\u0643": "ک", "گ": "ک", "ڭ": "ک",
    "ل": "ل", "م": "م", "و": "و", "ؤ": "و",
    "ه": "ه", "\u0629": "ه", "\u06c1": "ه", "\u06c0": "ه",
}

LOOSE_MAP = {
    "ا": "A", "ٮ": "B", "ں": "B", "ی": "B",
    "ح": "J", "د": "R", "ر": "R",
    "س": "S", "ص": "S", "ط": "T", "ع": "E",
    "ڡ": "F", "ک": "K", "ل": "L", "م": "M", "و": "W", "ه": "H",
}

GENRES = [
    "hijri", "mevacib", "merdiven", "tahrir", "cizye", "evkaf",
    "avariz", "mukataa", "timar", "kontrol", "units", "ehli_hiref",
    "tezkire", "lugat",
]


def to_rasm(s: str, loose: bool = False) -> str:
    out = []
    for ch in unicodedata.normalize("NFKC", s):
        if ch.isspace() or unicodedata.category(ch) in ("Mn", "Mc", "Me", "Cf") or ch in ("ـ", "-", "/"):
            continue
        r = RASM_MAP.get(ch, ch)
        if loose:
            r = LOOSE_MAP.get(r, r)
        out.append(r)
    return "".join(out)


def _levenshtein_le1(a: str, b: str) -> bool:
    if abs(len(a) - len(b)) > 1:
        return False
    if a == b:
        return True
    if len(a) == len(b):
        return sum(1 for x, y in zip(a, b) if x != y) <= 1
    if len(a) > len(b):
        a, b = b, a
    # len(b) == len(a) + 1
    i = j = diffs = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            diffs += 1
            if diffs > 1:
                return False
            j += 1
    return True


LEXICON = [
    # --- HIJRI & MALI CALENDAR SIGILS ---
    {"sigil": "م", "ottoman": "محرم", "latin": "Muharrem (1. ay)", "genre": "hijri", "meaning": "Hicrî 1. ay tarih kısaltması."},
    {"sigil": "ص", "ottoman": "صفر", "latin": "Safer (2. ay)", "genre": "hijri", "meaning": "Hicrî 2. ay tarih kısaltması."},
    {"sigil": "را", "ottoman": "ربیع‌الاول", "latin": "Rebîülevvel (3. ay)", "genre": "hijri", "meaning": "Hicrî 3. ay tarih kısaltması."},
    {"sigil": "ر", "ottoman": "ربیع‌الاخر", "latin": "Rebîülâhir (4. ay)", "genre": "hijri", "meaning": "Hicrî 4. ay tarih kısaltması."},
    {"sigil": "جا", "ottoman": "جمادی‌الاول", "latin": "Cemâziyelevvel (5. ay)", "genre": "hijri", "meaning": "Hicrî 5. ay tarih kısaltması (noktasız حا)."},
    {"sigil": "ج", "ottoman": "جمادی‌الاخر", "latin": "Cemâziyelâhir (6. ay)", "genre": "hijri", "meaning": "Hicrî 6. ay tarih kısaltması (noktasız ح)."},
    {"sigil": "ب", "ottoman": "رجب", "latin": "Receb (7. ay)", "genre": "hijri", "meaning": "Hicrî 7. ay tarih kısaltması (noktasız tek çanak)."},
    {"sigil": "ش", "ottoman": "شعبان", "latin": "Şa'bân (8. ay)", "genre": "hijri", "meaning": "Hicrî 8. ay tarih kısaltması (noktasız س)."},
    {"sigil": "ن", "ottoman": "رمضان", "latin": "Ramazân (9. ay)", "genre": "hijri", "meaning": "Hicrî 9. ay tarih kısaltması (siyakatte küçük kapalı halka 'o' şeklindedir; sıfır sanmayın!)."},
    {"sigil": "ل", "ottoman": "شوال", "latin": "Şevvâl (10. ay)", "genre": "hijri", "meaning": "Hicrî 10. ay tarih kısaltması."},
    {"sigil": "ذا", "ottoman": "ذی‌القعده", "latin": "Zilkade (11. ay)", "genre": "hijri", "meaning": "Hicrî 11. ay tarih kısaltması (noktasız دا)."},
    {"sigil": "ذ", "ottoman": "ذی‌الحجه", "latin": "Zilhicce (12. ay)", "genre": "hijri", "meaning": "Hicrî 12. ay tarih kısaltması (üçgen tabanlı noktasız د)."},
    {"sigil": "غ / غره", "ottoman": "غره", "latin": "gurre", "genre": "hijri", "meaning": "Hicrî ayın 1. günü (`ع غ ء` = `عن غرهٔ`)."},
    {"sigil": "سلخ", "ottoman": "سلخ", "latin": "selh", "genre": "hijri", "meaning": "Hicrî ayın son günü (29 veya 30. gün)."},
    {"sigil": "فی", "ottoman": "فی", "latin": "fî", "genre": "hijri", "meaning": "1) Tarih önünde '-de/-da'; 2) Birim fiyat önünde 'beheri / birim fiyatı'."},
    {"sigil": "", "ottoman": "روز خضر", "latin": "Rûz-ı Hızır", "genre": "hijri", "meaning": "Malî yılın yaz taksiti başlangıcı (6 Mayıs / Rûmî 23 Nisan)."},
    {"sigil": "", "ottoman": "روز قاسم", "latin": "Rûz-ı Kâsım", "genre": "hijri", "meaning": "Malî yılın kış taksiti başlangıcı (8-9 Kasım / Rûmî 26 Teşrîn-i Evvel)."},
    {"sigil": "", "ottoman": "نوروز سلطانی", "latin": "Nevrûz-ı Sultânî", "genre": "hijri", "meaning": "21 Mart malî/mukâtaa tahvil başlangıcı."},
    {"sigil": "", "ottoman": "مارت ابتداسی", "latin": "Mart ibtidâsı", "genre": "hijri", "meaning": "1 Mart (Jülyen) Osmanlı malî yıl ve mukâtaa tahvil başlangıcı."},
    {"sigil": "", "ottoman": "تشرین اول / تشرین ثانی / کانون اول / کانون ثانی", "latin": "Teşrîn-i Evvel/Sânî, Kânûn-ı Evvel/Sânî", "genre": "hijri", "meaning": "Süryânî/Rûmî malî aylar: Ekim, Kasım, Aralık, Ocak."},
    {"sigil": "", "ottoman": "سنهٔ مالیه / سنهٔ هلالیه", "latin": "sene-i mâliyye / hilâliyye", "genre": "hijri", "meaning": "Güneş esaslı malî yıl ile kamerî hicrî yılı ayırın. Erken dönem malî tarihleri için sıvış cetvelini kontrol edin."},
    {"sigil": "", "ottoman": "سنهٔ حالیه / ماضیه / آتیه", "latin": "sene-i hâliye / mâziye / âtiye", "genre": "hijri", "meaning": "Cari yıl / geçen yıl / gelecek yıl."},

    # --- MEVACIB QUARTERS & YOKLAMA SIGILS ---
    {"sigil": "مصر", "ottoman": "مصر", "latin": "Masar (1. kıst mevâcib)", "genre": "mevacib", "meaning": "Hesabî takvimde Muharrem (30) + Safer (29) + Rebîülevvel (30) = 89 günlük 1. ulûfe dönemi. Ulûfede 88,5 gün hesabı da görülür. Coğrafî bağlamda Mısır olabilir."},
    {"sigil": "رجج", "ottoman": "رجج", "latin": "Recec (2. kıst mevâcib)", "genre": "mevacib", "meaning": "Hesabî takvimde Rebîülâhir (29) + Cemâziyelevvel (30) + Cemâziyelâhir (29) = 88 gün. Ulûfede 88,5 gün hesabı da görülür."},
    {"sigil": "رشن", "ottoman": "رشن", "latin": "Reşen (3. kıst mevâcib)", "genre": "mevacib", "meaning": "Hesabî takvimde Receb (30) + Şa'bân (29) + Ramazân (30) = 89 gün. Ulûfede 88,5 gün hesabı da görülür."},
    {"sigil": "لذذ", "ottoman": "لذذ", "latin": "Lezez (4. kıst mevâcib)", "genre": "mevacib", "meaning": "Hesabî takvimde Şevvâl (29) + Zilkade (30) + Zilhicce (29, kebîse yılında 30) = 88 (kebîsede 89) gün. Ulûfede 88,5 gün hesabı da görülür."},
    {"sigil": "ج", "ottoman": "جماعت", "latin": "cemâ'at", "genre": "mevacib", "meaning": "Askerî veya sanatkâr (Ehl-i Hiref) bölüğü/sınıfı (kısaltması: ج veya جع)."},
    {"sigil": "ک", "ottoman": "بلوک", "latin": "bölük", "genre": "mevacib", "meaning": "Askerî bölük (ör. `سر ک` = *ser-bölük*; Fekete s. 46)."},
    {"sigil": "ط", "ottoman": "اوطه", "latin": "oda", "genre": "mevacib", "meaning": "Yeniçeri/kale ocağı odası (kısaltması: ط veya ده; Fekete s. 44-45)."},
    {"sigil": "م", "ottoman": "موجود", "latin": "mevcûd (mimleme)", "genre": "mevacib", "meaning": "Yoklama/mevâcib defterinde ismin üstündeki tek 'م': şahsın yoklamada hazır bulunduğunu gösterir."},
    {"sigil": "∴ / ن", "ottoman": "ناموجود", "latin": "nâ-mevcûd (üçgen üç nokta)", "genre": "mevacib", "meaning": "İsmin üzerindeki üçgen üç nokta (∴): yoklamada bulunmayan şahıs."},
    {"sigil": "", "ottoman": "رفت", "latin": "reft", "genre": "mevacib", "meaning": "'Gitti / ayrıldı / terfi etti'. İsmin üstünde 'reft' varsa mahlûlât listesinde tekrar geçebilir; mükerrer saymayın!"},
    {"sigil": "م", "ottoman": "المتوفی", "latin": "el-müteveffâ", "genre": "mevacib", "meaning": "Vefat etmiş (Müslüman görevli; kısaltması bazen tek 'م')."},
    {"sigil": "", "ottoman": "مرد", "latin": "mürd / mürde", "genre": "mevacib", "meaning": "Öldü (Gayrimüslim görevli veya hayvan kaydı için; Ekici 2025 s. 93)."},
    {"sigil": "", "ottoman": "محلول", "latin": "mahlûl", "genre": "mevacib", "meaning": "Ölüm/ayrılma sonucu boşalan kadro/ulûfe."},
    {"sigil": "", "ottoman": "بجایش ولدش", "latin": "be-cây-eş veled-eş", "genre": "mevacib", "meaning": "'Onun yerine oğlu geçti'."},
    {"sigil": "تر", "ottoman": "ترقی", "latin": "terakkî", "genre": "mevacib", "meaning": "Yevmiye/maaş veya tımar zammı."},
    {"sigil": "", "ottoman": "زیاده شد", "latin": "ziyâde şüd", "genre": "mevacib", "meaning": "Ücretine zam yapıldı."},
    {"sigil": "", "ottoman": "بخود", "latin": "be-hod", "genre": "mevacib", "meaning": "Ulûfesini bizzat kendi eliyle aldı."},
    {"sigil": "", "ottoman": "بید / بدست", "latin": "be-yed-i / be-dest-i", "genre": "mevacib", "meaning": "... eliyle / vasıtasıyla."},
    {"sigil": "ی", "ottoman": "یومی", "latin": "yevmî", "genre": "mevacib", "meaning": "Günlük ücret / yevmiye."},
    {"sigil": "ن", "ottoman": "نفراً", "latin": "neferen", "genre": "mevacib", "meaning": "Nefer/kişi sayısı olarak."},

    # --- MERDIVEN YONTEMI & RUZNAMCE / MUHASEBE ---
    {"sigil": "", "ottoman": "المقرر", "latin": "el-mukarrer", "genre": "merdiven", "meaning": "Tahakkuk eden / kararlaştırılan ana tutar."},
    {"sigil": "", "ottoman": "اصل", "latin": "asıl / asl-ı mâl", "genre": "merdiven", "meaning": "Merdiven kaydının en tepesindeki ana gelir/borç toplamı."},
    {"sigil": "", "ottoman": "الایراد", "latin": "el-îrâd", "genre": "merdiven", "meaning": "Rûznâmçede günlük gelirler başlığı."},
    {"sigil": "", "ottoman": "المصارف", "latin": "el-masârif", "genre": "merdiven", "meaning": "Rûznâmçede günlük giderler başlığı."},
    {"sigil": "", "ottoman": "منها", "latin": "minhâ", "genre": "merdiven", "meaning": "'Bundan düşülen / masraflar' (1. kademe tenzil başlığı; 2. kademede `بعده` ba'dehû kullanılır)."},
    {"sigil": "", "ottoman": "وضع من‌ذلک", "latin": "vuzi'a min-zâlik", "genre": "merdiven", "meaning": "'Bundan indirildi / masraf olundu'."},
    {"sigil": "ق", "ottoman": "الباقی", "latin": "el-bâkî", "genre": "merdiven", "meaning": "'Kalan' (`Asıl - Minhâ = El-Bâkî`; kısaltması bazen tek `ق`)."},
    {"sigil": "ق", "ottoman": "قیمت", "latin": "kıymet", "genre": "merdiven", "meaning": "Parasal değer / tutar (`miktar × fî = kıymet`)."},
    {"sigil": "", "ottoman": "یکون", "latin": "yekûn", "genre": "merdiven", "meaning": "Alt kalemlerin ilk kademe toplamı."},
    {"sigil": "", "ottoman": "جمعاً", "latin": "cem'an", "genre": "merdiven", "meaning": "Birden fazla yekûnun toplamı."},
    {"sigil": "", "ottoman": "جمع المجموع", "latin": "cem'ü'l-mecmû'", "genre": "merdiven", "meaning": "Genel toplam."},
    {"sigil": "", "ottoman": "عن تحویل", "latin": "an-tahvîl-i ...", "genre": "merdiven", "meaning": "'... memuriyet/iltizam devresinden, zimmetinden'."},
    {"sigil": "", "ottoman": "عن ید", "latin": "an-yed-i ...", "genre": "merdiven", "meaning": "'... eliyle (teslim eden)'."},
    {"sigil": "", "ottoman": "عن نقد / عن حواله / ارسالیه", "latin": "an-nakd / an-havâle / irsâliye", "genre": "merdiven", "meaning": "Hazineye giriş türü: nakit tahsilat, havale mahsubu veya taşra hazinesi gönderisi."},
    {"sigil": "", "ottoman": "بجهت", "latin": "be-cihet-i ...", "genre": "merdiven", "meaning": "'... ücret/tahsisat ödemesi için'."},
    {"sigil": "", "ottoman": "بهای", "latin": "bahâ-i ...", "genre": "merdiven", "meaning": "'... satın alma bedeli'."},
    {"sigil": "", "ottoman": "برای", "latin": "berây-ı ...", "genre": "merdiven", "meaning": "'... maksadıyla / işi için'."},
    {"sigil": "", "ottoman": "برموجب", "latin": "ber-mûceb-i ...", "genre": "merdiven", "meaning": "'... gereğince'."},
    {"sigil": "دفعه", "ottoman": "دفعه", "latin": "def'a", "genre": "merdiven", "meaning": "Aynı kaleme ait ek tahsilat/ödeme satırı."},
    {"sigil": "منه", "ottoman": "سنه منه", "latin": "sene minhü", "genre": "merdiven", "meaning": "'Aynı sene / adı geçen ay veya yıl'."},
    {"sigil": "", "ottoman": "مشارالیه / مومی‌الیه / مزبور / مرقوم", "latin": "müşârün-ileyh / mûmâ-ileyh / mezbûr / merkûm", "genre": "merdiven", "meaning": "'Adı geçen' atıf zamirleri — yeni isim uydurmayın, önceki kayıttaki şahsı `[= ...]` ile bağlayın!"},

    # --- KATIP CONTROL & AUDIT MARKS ---
    {"sigil": "صح", "ottoman": "صح", "latin": "sahh", "genre": "kontrol", "meaning": "'Doğrudur' — mukâbele/kontrol sonrası kalemin üstüne konan tasdik işareti."},
    {"sigil": "", "ottoman": "رسید", "latin": "resîd", "genre": "kontrol", "meaning": "'Ulaştı / tam tahsil edildi / hesap kapandı' şerhi."},
    {"sigil": "", "ottoman": "مقابله شد / مقابله اولندی", "latin": "mukâbele şüd / olundı", "genre": "kontrol", "meaning": "Asıl defterle satır satır karşılaştırıldı."},
    {"sigil": "", "ottoman": "قید شد / ثبت شد / دفتر شد", "latin": "kayd şüd / sebt şüd / defter şüd", "genre": "kontrol", "meaning": "İlgili kalem defterine işlendi."},
    {"sigil": "", "ottoman": "تطبیق", "latin": "tatbîk", "genre": "kontrol", "meaning": "Mühür/kayıt aslına uygundur tasdiki."},
    {"sigil": "", "ottoman": "نقلت / نقل شد", "latin": "nukilet / nakl şüd", "genre": "kontrol", "meaning": "Başka deftere/sayfaya nakledildi (uzun çapraz medd çizgisiyle kesilir)."},
    {"sigil": "", "ottoman": "ترکین / ترقین / محو / باطل", "latin": "terkîn / mahv / bâtıl", "genre": "kontrol", "meaning": "Kazıntı yasak olduğundan iptal edilen kaydın üstüne yazılan şerh — YEKÛNA DAHİL EDİLMEZ (`include: false`)!"},
    {"sigil": "", "ottoman": "مکرر", "latin": "mükerrer", "genre": "kontrol", "meaning": "Çift yazılmış kayıt şerhi — biri yekûndan düşülür."},
    {"sigil": "هیچ", "ottoman": "هیچ", "latin": "hîç", "genre": "kontrol", "meaning": "Klasik dönem siyakat rakamı sonundaki 'sayı bitti / küsur yok' tahrifat kilidi."},
    {"sigil": "", "ottoman": "فقط / یالکز", "latin": "fakat / yalnız", "genre": "kontrol", "meaning": "XVIII–XIX. yy. belgelerinde rakam sonundaki tahrifat kilidi ('yalnız ... guruştur / fakat')."},
    {"sigil": "", "ottoman": "داخل یکون / خارج یکون", "latin": "dâhil-i yekûn / hâric-i yekûn", "genre": "kontrol", "meaning": "Kalemin toplama dahil olup olmadığını belirten şerh."},
    {"sigil": "", "ottoman": "حواله شد / تسلیم شد / اخراج شد", "latin": "havâle şüd / teslîm şüd / ihrâc şüd", "genre": "kontrol", "meaning": "Ödeme veya mahsup işleminin tamamlandığını bildiren derkenâr şerhleri."},

    # --- TAPU TAHRIR & CIFT-HANE SYSTEM ---
    {"sigil": "ق", "ottoman": "قریه", "latin": "karye", "genre": "tahrir", "meaning": "Köy (tahrir yerleşim başlığı)."},
    {"sigil": "", "ottoman": "مزرعه", "latin": "mezra'a", "genre": "tahrir", "meaning": "Sürekli meskûn olmayan ekili arazi."},
    {"sigil": "", "ottoman": "تابع", "latin": "tâbi'-i ...", "genre": "tahrir", "meaning": "'... kazasına/nahiyesine bağlı'."},
    {"sigil": "", "ottoman": "حاصل", "latin": "hâsıl", "genre": "tahrir", "meaning": "Vergi gelirleri dökümü başlığı."},
    {"sigil": "خ / ه", "ottoman": "خانه", "latin": "hâne", "genre": "tahrir", "meaning": "Vergi mükellefi evli hane."},
    {"sigil": "خ", "ottoman": "خالی", "latin": "hâlî", "genre": "tahrir", "meaning": "Boş / gelirsiz / meskûn olmayan (`خالی از رعیت`)."},
    {"sigil": "ج", "ottoman": "چفت / مزدوج", "latin": "çift veya müzdevic", "genre": "tahrir", "meaning": "İsim altında noktasız `ح`: Anadolu tahrirlerinde tam çift sahibi; Macar/Balkan defterlerinde evli (*müzdevic*)."},
    {"sigil": "ن", "ottoman": "نیم چفت", "latin": "nîm çift", "genre": "tahrir", "meaning": "İsim altında noktasız `ں`: yarım çiftlik sahibi mükellef (Anadolu'da genelde 11 akçe; tarih satırındaki Ramazân `ن` rumuzuyla karıştırmayın!)."},
    {"sigil": "ب / ک / بنک", "ottoman": "بناک", "latin": "bennâk (ekinlü / caba)", "genre": "tahrir", "meaning": "Yarım çiftten az toprağı olan (*ekinlü bennâk*, ~12 akçe) veya topraksız evli (*caba bennâk*, ~9 akçe). Anadolu defterlerinde çoğunlukla `ب` (Barkan), bazı Rumeli/Macar defterlerinde `ک / بنک` (Fekete s. 46; Anadolu'da `ک` *kara/caba* için de kullanılır)."},
    {"sigil": "م", "ottoman": "مجرد", "latin": "mücerred", "genre": "tahrir", "meaning": "İsim altında tek `م`: vergi çağındaki bekâr erkek."},
    {"sigil": "", "ottoman": "بیوه", "latin": "bîve", "genre": "tahrir", "meaning": "Dul kadın hane reisi (genelde 6 akçe öder)."},
    {"sigil": "", "ottoman": "نفر", "latin": "nefer", "genre": "tahrir", "meaning": "Kişi sayısı. Hâne ve mücerred dışındaki grupların dahil olup olmadığını inceleyin."},
    {"sigil": "", "ottoman": "گریخته", "latin": "gürîhte", "genre": "tahrir", "meaning": "Firarî / göçmüş mükellef."},
    {"sigil": "", "ottoman": "نو آمده / خارج از دفتر", "latin": "nev-âmede / hâric ez-defter", "genre": "tahrir", "meaning": "Yeni gelip yazılan veya önceki tahrirde kayıtlı olmayan mükellef/gelir."},
    {"sigil": "", "ottoman": "مفروز القلم و مقطوع القدم", "latin": "mefrûzü'l-kalem ve maktû'u'l-kadem", "genre": "tahrir", "meaning": "Serbest tımar/vakıf statüsü (rüsum-ı serbestiye tam olarak sahibine aittir)."},
    {"sigil": "", "ottoman": "حنطه", "latin": "hınta (gendüm)", "genre": "tahrir", "meaning": "Buğday öşrü."},
    {"sigil": "", "ottoman": "شعیر", "latin": "şa'îr (cev)", "genre": "tahrir", "meaning": "Arpa öşrü."},
    {"sigil": "ط", "ottoman": "مخلوط", "latin": "mahlût", "genre": "tahrir", "meaning": "Karışık tahıl öşrü (veya gümrükte karışık emtia; kısaltması `ط`)."},
    {"sigil": "", "ottoman": "علف / ارزن", "latin": "alef / erzen", "genre": "tahrir", "meaning": "Yulaf / darı öşrü."},
    {"sigil": "", "ottoman": "اسپنجه", "latin": "ispence", "genre": "tahrir", "meaning": "Gayrimüslim reâyâ şahsî vergisi (genelde 25 akçe, bîve 6 akçe)."},
    {"sigil": "", "ottoman": "رسم چفت / رسم دونم / رسم طابو", "latin": "resm-i çift / dönüm / tapu", "genre": "tahrir", "meaning": "Müslüman çift resmi, hariç arazi dönüm resmi ve tapu resmi."},
    {"sigil": "", "ottoman": "عادت اغنام", "latin": "âdet-i ağnâm", "genre": "tahrir", "meaning": "Koyun-keçi vergisi."},
    {"sigil": "", "ottoman": "عشر کواره", "latin": "öşr-i kevâre (kovan)", "genre": "tahrir", "meaning": "Arı kovanı / bal öşrü."},
    {"sigil": "", "ottoman": "رسم آسیاب", "latin": "resm-i âsiyâb", "genre": "tahrir", "meaning": "Değirmen resmi."},
    {"sigil": "", "ottoman": "رسم عروسانه", "latin": "resm-i arûsâne", "genre": "tahrir", "meaning": "Evlenme / gerdek resmi."},
    {"sigil": "", "ottoman": "بادهوا", "latin": "bâd-ı hevâ", "genre": "tahrir", "meaning": "Zuhûrât ve cürüm-cinayet vergileri."},
    {"sigil": "عه", "ottoman": "عبدالله", "latin": "Abdullah", "genre": "tahrir", "meaning": "Şahıs listelerinde 'Abdullah' kısaltması (`ولد عه`)."},

    # --- CIZYE (PRE-1691 & POST-1691 REFORM) ---
    {"sigil": "اعلی", "ottoman": "اعلی", "latin": "âlâ (üst kademe cizye)", "genre": "cizye", "meaning": "1691 (1102 H.) cizye reformu sonrası en yüksek gelirli gayrimüslim mükellef kademesi. 4/2/1 yaygın bir tarife örneğidir. Belgedeki tutarlar önceliklidir."},
    {"sigil": "اوسط", "ottoman": "اوسط", "latin": "evsat (orta kademe cizye)", "genre": "cizye", "meaning": "1691 sonrası orta kademe cizye mükellefi (4/2/1 tarifesinde âlâ tutarının yarısı)."},
    {"sigil": "ادنی", "ottoman": "ادنی", "latin": "ednâ (alt kademe cizye)", "genre": "cizye", "meaning": "1691 sonrası alt kademe cizye mükellefi (4/2/1 tarifesinde âlâ tutarının dörtte biri)."},
    {"sigil": "", "ottoman": "اوراق", "latin": "evrâk (cizye kâğıdı)", "genre": "cizye", "meaning": "1691 sonrası kişi başına verilen mühürlü cizye makbuzu (`evrâk-ı âlâ ... aded`); evrâk toplamı = mükellef nefer sayısı."},
    {"sigil": "ق", "ottoman": "خمسین (٥٠)", "latin": "50 akçe cizye rumuzu", "genre": "cizye", "meaning": "XVI. yy. Macar/Balkan cizye şahıs listelerinde isim yanındaki ta'lîk benzeri tek `ق` (= 50 akçe cizye borcu; Fekete s. 79)."},
    {"sigil": "", "ottoman": "بر وجه مقطوع", "latin": "ber vech-i maktû'", "genre": "cizye", "meaning": "Götürü bağlanmış cizye/vergi (nefer × kademe çarpımı uygulanmaz!)."},
    {"sigil": "", "ottoman": "معاف / پیر / معلول / اعمی", "latin": "muâf / pîr / ma'lûl / a'mâ", "genre": "cizye", "meaning": "Cizyeden muaf yaşlı, sakat ve âmâlar (evrâk/yekûn hesabına katılmaz)."},
    {"sigil": "", "ottoman": "معیشت / قلمیه / غلامیه", "latin": "maîşet / kalemiyye / gulâmiyye", "genre": "cizye", "meaning": "Cizyedâr ve kalem tahsil harçları (asıl cizye tutarına eklenir)."},

    # --- AVARIZ & SEFER TAXES ---
    {"sigil": "", "ottoman": "عوارض‌خانه", "latin": "avârızhânesi", "genre": "avariz", "meaning": "Olağanüstü vergi hesap birimi; gerçek hâne karşılığı yere ve döneme göre değişir."},
    {"sigil": "", "ottoman": "بدل نزل / سرسات / اشترا", "latin": "bedel-i nüzül / sürsat / iştirâ", "genre": "avariz", "meaning": "Ordu iaşesi için toplanan aynî veya nakde çevrilmiş sefer vergileri."},
    {"sigil": "", "ottoman": "امداد سفریه / امداد حضریه", "latin": "imdâd-ı seferiyye / hazariyye", "genre": "avariz", "meaning": "XVIII. yy. savaş ve barış dönemi taşra imdâdiye vergileri."},

    # --- MUKATAA, MALIKANE, ESHAM & GEDIK ---
    {"sigil": "", "ottoman": "مقاطعه", "latin": "mukâtaa", "genre": "mukataa", "meaning": "Sınırları belirli devlet gelir birimi."},
    {"sigil": "", "ottoman": "بر وجه امانت / التزام / مالکانه", "latin": "ber vech-i emânet / iltizâm / mâlikâne", "genre": "mukataa", "meaning": "Mukâtaanın işletilme rejimi (1695 sonrası *mâlikâne* = kayd-ı hayat şartıyla)."},
    {"sigil": "", "ottoman": "معجله", "latin": "mu'accele", "genre": "mukataa", "meaning": "Malikâne, esham veya icâreteynli vakıfta başta bir kez ödenen peşin giriş bedeli."},
    {"sigil": "", "ottoman": "مال مقاطعه", "latin": "mâl-ı mukâtaa", "genre": "mukataa", "meaning": "Mültezimin/malikânecinin her yıl hazineye ödediği sabit yıllık bedel."},
    {"sigil": "", "ottoman": "قصر ید", "latin": "kasr-ı yed", "genre": "mukataa", "meaning": "Malikâne/gedik sahibinin hakkından kendi rızasıyla feragat etmesi."},
    {"sigil": "", "ottoman": "اسهام / سهم", "latin": "eshâm / sehim", "genre": "mukataa", "meaning": "1775 sonrası büyük mukâtaa gelirlerinin dilimlere (sehim) bölünüp mu'accele karşılığı satıldığı iç borçlanma sistemi."},
    {"sigil": "", "ottoman": "گدیک", "latin": "gedik", "genre": "mukataa", "meaning": "Kadro kontenjanı veya esnafın dükkân/sanat icra tekeli hakkı."},

    # --- EVKAF (WAQF) ACCOUNTING ---
    {"sigil": "", "ottoman": "اصل مال / المحصول / غله", "latin": "asl-ı mâl / el-mahsûl / galle", "genre": "evkaf", "meaning": "Vakıf muhasebesinde geçmiş devir + cari yıl kira/ürün gelirleri toplamı."},
    {"sigil": "", "ottoman": "اجارتین / اجارهٔ مؤجله", "latin": "icâreteyn / icâre-i müeccele", "genre": "evkaf", "meaning": "Çift kiralı vakıf gayrimenkul sistemi (peşin *mu'accele* + yıllık küçük *müeccele*)."},
    {"sigil": "", "ottoman": "الاخراجات / الوظائف / مرمت", "latin": "el-ihrâcât / el-vazâif / meremmet", "genre": "evkaf", "meaning": "Vakıf giderleri: personel maaşları (*vazâif*, genelde yevmiye × 354/360 gün) ve onarım (*meremmet*)."},
    {"sigil": "", "ottoman": "مرتزقه", "latin": "mürtezika", "genre": "evkaf", "meaning": "Vakıftan maaş ve tayinat alan görevliler."},
    {"sigil": "", "ottoman": "مرابحه / استرباح / ربح", "latin": "murâbaha / istirbâh / rıbh", "genre": "evkaf", "meaning": "Para vakıflarının işletme getirisi (genelde %10–15: *onu on bir / on bir buçuk*)."},
    {"sigil": "", "ottoman": "زوائد", "latin": "zevâid", "genre": "evkaf", "meaning": "Vakıf gelirlerinden şart koşulan giderler düşüldükten sonra artan gelir fazlası."},
    {"sigil": "", "ottoman": "در ذمت متولی", "latin": "der-zimmet-i mütevellî", "genre": "evkaf", "meaning": "Vakıf mütevellisinin uhdesinde/borcunda kalan bakiye."},

    # --- TIMAR RUZNAMCE ---
    {"sigil": "", "ottoman": "قلیج", "latin": "kılıç", "genre": "timar", "meaning": "Bölünemez çekirdek tımar birimi."},
    {"sigil": "", "ottoman": "خاص / زعامت / تیمار", "latin": "hâss / ze'âmet / tımâr", "genre": "timar", "meaning": "100.000+ / 20.000–99.999 / <20.000 akçe dirlik kademeleri."},
    {"sigil": "", "ottoman": "تذکره‌لی / تذکره‌سز", "latin": "tezkereli / tezkeresiz tımâr", "genre": "timar", "meaning": "Merkez beratı gerektiren vs beylerbeyinin doğrudan verdiği tımar (sınır eyalete göre değişir, ör. 5.999 veya 4.999 akçe, Fekete s. 104)."},

    # --- UNITS & COINS ---
    {"sigil": "..", "ottoman": "اقچه", "latin": "akçe", "genre": "units", "meaning": "Temel gümüş hesap birimi (rakam sol altında yan yana iki nokta `..`)."},
    {"sigil": "غروش / رص", "ottoman": "غروش", "latin": "guruş", "genre": "units", "meaning": "Büyük gümüş sikke (klasik hesapta 1 guruş = 40 para = 120 akçe)."},
    {"sigil": "پ", "ottoman": "پاره", "latin": "pâre / para", "genre": "units", "meaning": "Para (1 guruş = 40 para; 1 para = 3 akçe)."},
    {"sigil": "حسنه", "ottoman": "سکهٔ حسنه", "latin": "sikke-i hasene", "genre": "units", "meaning": "Altın sikke."},
    {"sigil": "کیسه", "ottoman": "کیسه", "latin": "kîse-i Rûmî", "genre": "units", "meaning": "Değeri dönem ve para türüne bağlıdır. 50.000 akçelik ve 500 guruşluk keseleri ayrı hesaplayın."},
    {"sigil": "یوک / حمل", "ottoman": "یوک", "latin": "yük (himl)", "genre": "units", "meaning": "100.000 akçe."},
    {"sigil": "ک", "ottoman": "کیل / کیله", "latin": "keyl / kile", "genre": "units", "meaning": "Hububat hacim ölçüsü (İstanbul kilesi = 20 okka buğday; taşra kileleri sancak kanunnâmesine göre değişir!)."},
    {"sigil": "مد", "ottoman": "مد", "latin": "müd", "genre": "units", "meaning": "20 İstanbul kilesi (~513 kg)."},
    {"sigil": "ق", "ottoman": "قیه / وقیه", "latin": "kıyye / okka", "genre": "units", "meaning": "400 dirhem (1,2828 kg; rakam üstünde/yanında `ق`)."},
    {"sigil": "ق", "ottoman": "قطعه", "latin": "kıt'a", "genre": "units", "meaning": "Parça / adet (kumaş, silah, değerli taş, evrak, gemi sayım birimi)."},
    {"sigil": "د", "ottoman": "درهم", "latin": "dirhem", "genre": "units", "meaning": "1/400 okka (~3,207 g)."},
    {"sigil": "ط / ر", "ottoman": "قنطار", "latin": "kantar", "genre": "units", "meaning": "44 okka = 100 lodra (~56,44 kg)."},
    {"sigil": "ذ", "ottoman": "ذراع", "latin": "zirâ'", "genre": "units", "meaning": "Arşın / uzunluk ölçüsü."},
    {"sigil": "ع", "ottoman": "عدد", "latin": "aded", "genre": "units", "meaning": "Adet / sayı."},

    # --- EHL-I HIREF ---
    {"sigil": "", "ottoman": "عن شاگردان آمد / رفت به‌استادان", "latin": "an-şâkirdân âmed / reft be-üstâdân", "genre": "ehli_hiref", "meaning": "Çıraklıktan ustalığa terfi şerhleri (aynı defterde iki kez sayılmamalı!)."},
    {"sigil": "", "ottoman": "کاتبان کتب / مجلدان / نقاشان / زرگران / شمشیرگران", "latin": "kâtibân-ı kütüb / mücellidân / nakkâşân / zergerân / şemşîrgerân", "genre": "ehli_hiref", "meaning": "Başlıca Ehl-i Hiref-i Hâssa sanatkâr bölükleri."},
]

_EXTENDED_LEXICON_PATH = Path(__file__).resolve().parents[1] / "resources" / "siyakat_extended_lexicon.json"
if _EXTENDED_LEXICON_PATH.is_file():
    with _EXTENDED_LEXICON_PATH.open("r", encoding="utf-8") as _ext_f:
        LEXICON.extend(json.load(_ext_f))


_PRODUCTIVE_SUFFIXES = (
    # (strict_rasm_suffix, display_label, restore_final_heh)
    ("هکاں", "+ـه‌گان", False),
    ("کاں", "+ـگان", False),
    ("کاں", "+ـگان (ه→گان)", True),
    ("یاں", "+ـیان", False),
    ("اں", "+ـان", False),
    ("ها", "+ـها", False),
    ("اٮ", "+ـات", False),
    ("اٮ", "+ـات (ه→ات)", True),
    ("یں", "+ـین", False),
    ("سی", "+ـسی", False),
)


def _iter_stemmed_queries(skeleton: str):
    """Yields (stem_strict, stem_loose, suffix_label) for productive Ottoman/Persian suffixes."""
    for sfx_rasm, label, restore_heh in _PRODUCTIVE_SUFFIXES:
        if skeleton.endswith(sfx_rasm):
            base = skeleton[: -len(sfx_rasm)]
            if restore_heh:
                base = base + "ه"
            if len(base) >= 3:
                base_loose = "".join(LOOSE_MAP.get(ch, ch) for ch in base)
                yield base, base_loose, label


@lru_cache(maxsize=4096)
def _entry_forms(ottoman):
    """Keep the actual matching form separate from its parent entry."""
    phrases = [p.strip() for p in ottoman.split("/") if p.strip()]
    words = [w for p in phrases for w in p.split() if w not in phrases]
    return tuple((form, to_rasm(form), to_rasm(form, loose=True), partial)
                 for partial, forms in ((False, phrases), (True, words))
                 for form in dict.fromkeys(forms))


def _match_rasm_entry(query, skeleton, loose, stems, ottoman):
    best = None
    for form, key, broad, partial in _entry_forms(ottoman):
        # Slash-separated alternatives can share a rasm. Preserve the queried
        # spelling while the full entry still displays the other possibilities.
        if not partial and query == form:
            return 1, False, "exact_strict_phrase", form
        kind = "word" if partial else "phrase"
        if skeleton == key:
            rank, tier = (3 if partial else 1), f"exact_strict_{kind}"
        elif loose == broad:
            rank, tier = (4 if partial else 2), f"exact_loose_{kind}"
        else:
            rank, tier = None, None
            if loose and len(loose) >= 3 and _levenshtein_le1(loose, broad):
                rank, tier = 7, "near_edit_distance_1"
            for base, base_loose, label in stems:
                if base == key:
                    rank, tier = 5, f"stemmed_strict ({label})"
                    break
                if loose and base_loose == broad and rank != 6:
                    rank, tier = 6, f"stemmed_loose ({label})"
                # Allow just one damaged letter after removing a known suffix.
                # Short roots and incidental words in long entries are too noisy.
                elif (loose and rank is None and not partial and len(base) >= 4
                      and len(key) >= 4 and _levenshtein_le1(base_loose, broad)):
                    rank, tier = 8, f"stemmed_near ({label})"
        if tier and (best is None or (rank, partial) < best[:2]):
            best = (rank, partial, tier, form)
    return best


def _search_key(text: str) -> str:
    # Search with or without Turkish diacritics. Preserve Arabic letters.
    text = unicodedata.normalize("NFKC", text).casefold().replace("ı", "i")
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if not ("\u0300" <= c <= "\u036f"))


def search_lexicon(rasm_q: str = None, sigil_q: str = None, text_q: str = None,
                   genre_q: str = None, strict: bool = False, prefer_genres=()) -> list:
    scored = []
    if rasm_q:
        skeleton = to_rasm(rasm_q)
        if not skeleton:
            return []
        loose = None if strict else to_rasm(rasm_q, loose=True)
        stems = list(_iter_stemmed_queries(skeleton))
    for entry in LEXICON:
        if genre_q and entry["genre"].lower() != genre_q.lower():
            continue

        if rasm_q:
            match = _match_rasm_entry(rasm_q, skeleton, loose, stems, entry["ottoman"])
            if not match:
                continue
            rank, partial, tier, form = match
            priority = (rank, partial, entry["genre"] not in prefer_genres)
            scored.append((priority, dict(entry, match_tier=tier, matched_form=form, partial=partial)))
            continue

        item = dict(entry)

        if sigil_q:
            sq = to_rasm(sigil_q, loose=False)
            sig_tokens = [to_rasm(tok.strip(), loose=False) for tok in entry["sigil"].split("/") if tok.strip()]
            raw_tokens = [tok.strip() for tok in entry["sigil"].split("/") if tok.strip()]
            if sigil_q.strip() in raw_tokens:
                item["match_tier"] = "exact_sigil"
                scored.append((1, item))
            elif not strict and sq and sq in sig_tokens:
                item["match_tier"] = "rasm_sigil"
                scored.append((2, item))
            continue

        if text_q:
            q = _search_key(text_q)
            blob = f"{entry['sigil']} {entry['ottoman']} {entry['latin']} {entry['meaning']} {entry['genre']}".lower()
            if q in _search_key(blob):
                scored.append((1, item))
            continue

        scored.append((1, item))

    scored.sort(key=lambda pair: pair[0])
    for _, item in scored:
        item["rasm_strict"] = to_rasm(item["ottoman"])
        item["rasm_loose"] = to_rasm(item["ottoman"], loose=True)
    return [it for _, it in scored]


def _scan_candidates(hits, *, joined, length):
    """Keep different interpretations visible, with context for partial hits."""
    seen = set()
    for hit in hits:
        if joined and (hit["partial"] or (length < 5 and "near" in hit["match_tier"])):
            continue
        identity = (hit["matched_form"], hit["genre"])
        if identity in seen:
            continue
        seen.add(identity)
        row = {k: hit[k] for k in ("matched_form", "genre", "match_tier")}
        if hit["matched_form"] == hit["ottoman"]:
            row["latin"] = hit["latin"]
        else:
            row.update(entry_ottoman=hit["ottoman"], entry_latin=hit["latin"])
        yield row


def scan_rasm(query, *, genre_q=None, strict=False, prefer_genres=()):
    """Compare local boundaries without committing to a single transcription."""
    fragments = query.split()
    spans, splits = [], []
    # A split needs two independent, exact headwords. Do not match stray words
    # inside longer entries or combine fuzzy evidence on either side of a cut.
    headwords = {}
    for entry in sorted(LEXICON, key=lambda e: e["genre"] not in prefer_genres):
        if genre_q and entry["genre"] != genre_q:
            continue
        for form, key, _, partial in _entry_forms(entry["ottoman"]):
            if not partial and len(key) >= 3 and len(form.split()) == 1:
                headwords.setdefault(key, {}).setdefault(form, entry["genre"])

    for i, fragment in enumerate(fragments):
        key = to_rasm(fragment)
        for cut in range(3, len(key) - 2):
            left, right = headwords.get(key[:cut]), headwords.get(key[cut:])
            if left and right:
                parts = []
                for forms, aligns in ((left, fragment.startswith), (right, fragment.endswith)):
                    form = next((f for f in forms if aligns(f)), next(iter(forms)))
                    parts.append({"matched_form": form, "genre": forms[form],
                                  "alternatives": [f for f in forms if f != form]})
                splits.append({"fragment": i + 1, "cut": cut, "parts": parts})

        for end in range(i + 1, min(len(fragments), i + 3) + 1):
            text = " ".join(fragments[i:end])
            gap = "?" in text or "؟" in text
            hits = [] if gap else search_lexicon(
                rasm_q=text, genre_q=genre_q, strict=strict, prefer_genres=prefer_genres)
            joined = end > i + 1
            candidates = list(_scan_candidates(hits, joined=joined, length=len(to_rasm(text))))
            if candidates or not joined:
                spans.append({"start": i + 1, "end": end, "text": text,
                              "count": len(candidates), "matches": candidates[:3]})
            if gap:
                break
    return {"query": query, "spans": spans, "splits": splits}


def lint_ottoman_unicode(text: str) -> dict:
    """Enforces `ottoman-ocr-unicode` rules on Arabic-script transcriptions."""
    FORBIDDEN = {
        "\u0643": ("Arabic Kaf (U+0643)", "Use Ottoman Keheh ک (U+06A9)"),
        "\u064a": ("Arabic Yeh (U+064A)", "Use Farsi/Ottoman Yeh ی (U+06CC)"),
        "\u0649": ("Alef Maksura (U+0649)", "Use Ottoman Yeh ی (U+06CC) unless verbatim Qur'anic/Arabic quote"),
        "\u0629": ("Teh Marbuta (U+0629)", "Use Heh ه (U+0647) unless verbatim Arabic phrase"),
        "\u06c0": ("Deprecated Heh with Yeh (U+06C0)", "Use هٔ (U+0647 + U+0654)"),
        "\u06c1": ("Urdu Heh Goal (U+06C1)", "Use standard Heh ه (U+0647)"),
    }
    for d in range(0x06F0, 0x06FA):
        FORBIDDEN[chr(d)] = (f"Persian digit {chr(d)} (U+{d:04X})", f"Use Arabic-Indic digit {chr(d - 0x90)} (U+{d - 0x90:04X})")

    violations = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for col, ch in enumerate(line, 1):
            if ch in FORBIDDEN:
                bad_desc, fix_desc = FORBIDDEN[ch]
                violations.append({
                    "line": lineno,
                    "column": col,
                    "char": ch,
                    "issue": bad_desc,
                    "fix": fix_desc,
                    "context": line[max(0, col - 15):min(len(line), col + 15)],
                })
    return {"passed": len(violations) == 0, "violation_count": len(violations), "violations": violations[:50]}


# Companion words that normally accompany a formula in single-sheet treasury
# documents. A miss is a place to look at again, never text to insert.
FORMULA_CHECKS = (
    # (trigger words, companions, tokens to look before, tokens to look after, last occurrence only, note)
    (("شده",), ("فرموده",), 0, 1, True,
     "Son `شده / داده / نوشته` yükleminden sonra `فرموده` ara."),
    (("داده",), ("فرموده",), 0, 1, True,
     "Son `شده / داده / نوشته` yükleminden sonra `فرموده` ara."),
    (("نوشته",), ("فرموده", "برموجب"), 0, 1, True,
     "Son `شده / داده / نوشته` yükleminden sonra `فرموده` ara. Hazine tezkiresinde doğrudan `برموجب` da gelebilir."),
    (("در", "سنه"), ("الواقع", "المؤرخ", "تحریراً", "فی"), 5, 0, False,
     "`در سنه` önünde `الواقع` gibi bir tarih bağlacı ara."),
    (("تمسک",), ("ممهور",), 2, 2, False,
     "`تمسک` yanında `ممهور` ara."),
    (("با", "فرمان"), ("شریف", "عالی", "همایون"), 0, 1, False,
     "`با فرمان` ardından `شریف` veya `عالی` ara."),
)
_FINAL_PREDICATES = ("شده", "داده", "نوشته")
_UNREAD = re.compile(r"\[[^\]]*[?؟][^\]]*\]")
_DOUBTFUL = re.compile(r"\(\s*[?؟]\s*\)")
_DRAFT_TOKEN = re.compile(rf"{_UNREAD.pattern}|{_DOUBTFUL.pattern}|[^\s\[\]()]+")


def review_draft(text: str) -> dict:
    """List what still has to be compared with the image before delivery."""
    tokens = []  # (kind, text, line)
    for lineno, line in enumerate(text.splitlines(), 1):
        for found in _DRAFT_TOKEN.findall(line):
            if _UNREAD.fullmatch(found):
                kind = "unread"
            elif _DOUBTFUL.fullmatch(found):
                kind = "doubtful"
            else:
                kind, found = "word", found.strip(".,،؛;:")
                if not found:
                    continue
            tokens.append((kind, found, lineno))

    def neighbour(index, step):
        index += step
        while 0 <= index < len(tokens) and tokens[index][0] == "doubtful":
            index += step
        return tokens[index][1] if 0 <= index < len(tokens) else None

    open_spots = []
    for i, (kind, found, lineno) in enumerate(tokens):
        if kind == "word":
            continue
        spot = {"line": lineno, "kind": kind}
        if kind == "unread":
            spot.update(before=neighbour(i, -1), after=neighbour(i, 1))
        else:
            word = tokens[i - 1][1] if i and tokens[i - 1][0] == "word" else None
            spot.update(word=word, before=neighbour(i - 1, -1) if word else None, after=neighbour(i, 1))
            others = {}
            for hit in search_lexicon(rasm_q=word) if word else ():
                if hit["matched_form"] != word:
                    others.setdefault(hit["matched_form"], hit["match_tier"])
            spot["same_or_near_skeleton"] = [
                {"matched_form": form, "match_tier": tier} for form, tier in list(others.items())[:5]]
        open_spots.append(spot)

    # Formula lookups skip the doubt marks but keep unread gaps as real gaps.
    words = [(w.replace("\u0654", "").replace("\u200c", ""), lineno)
             for kind, w, lineno in tokens if kind != "doubtful"]
    plain = [w for w, _ in words]
    last_predicate = max((i for i, w in enumerate(plain) if w in _FINAL_PREDICATES), default=None)
    formula_gaps = []
    for trigger, companions, back, ahead, last_only, note in FORMULA_CHECKS:
        size = len(trigger)
        for i in range(len(plain) - size + 1):
            if tuple(plain[i:i + size]) != trigger or (last_only and i != last_predicate):
                continue
            window = plain[max(0, i - back):i] + plain[i + size:i + size + ahead]
            if not any(c in window for c in companions):
                formula_gaps.append({
                    "line": words[i][1], "found": " ".join(trigger), "look_for": list(companions),
                    "context": " ".join(plain[max(0, i - 3):i + size + 3]), "note": note})
    return {"passed": not open_spots and not formula_gaps, "open_spots": open_spots, "formula_gaps": formula_gaps}


def main():
    ap = argparse.ArgumentParser(description="Siyakat Rasm Solver, Rumûzât Lexicon & Ottoman Unicode Linter")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--rasm", help="Unpointed or pointed Arabic-script skeleton (loose Siyakat mode by default)")
    mode.add_argument("--scan", action="append", help="Compare adjacent fragments and possible splits. Repeat for alternative readings")
    ap.add_argument("--strict", action="store_true", help="Require strict skeletons for --rasm/--scan or literal spelling for --sigil")
    mode.add_argument("--sigil", help="Single/multi-letter Siyakat abbreviation (e.g. 'م', 'ق', 'ن', 'ج', 'ط', 'ب')")
    mode.add_argument("--query", help="Keyword search across Latin, Turkish, and Ottoman fields")
    genres = ap.add_mutually_exclusive_group()
    genres.add_argument("--genre", choices=GENRES, help="Filter by register genre")
    genres.add_argument("--prefer-genre", choices=GENRES, action="append", default=[],
                        help="Prefer these genres on tied --rasm/--scan matches without excluding others. Repeatable")
    mode.add_argument("--lint", help="Check Ottoman text (or @path/to/file) for forbidden Arabic/Persian Unicode characters")
    mode.add_argument("--review", help="Check a draft (or @path/to/file) for unread/doubtful spots and absent formula companions")
    ap.add_argument("--json", action="store_true", help="Output JSON (default behavior)")
    args = ap.parse_args()

    if args.strict and not (args.rasm or args.scan or args.sigil):
        ap.error("--strict requires --rasm, --scan or --sigil.")
    if args.prefer_genre and not (args.rasm or args.scan):
        ap.error("--prefer-genre requires --rasm or --scan.")
    if any(q is not None and not q.strip() for q in (args.rasm, args.sigil, args.query, *(args.scan or []))):
        ap.error("Empty search term.")
    if args.lint is not None or args.review is not None:
        option, raw = ("--lint", args.lint) if args.lint is not None else ("--review", args.review)
        if args.genre:
            ap.error(f"--genre cannot be combined with {option}.")
        if raw.startswith("@"):
            try:
                with open(raw[1:], encoding="utf-8") as f:
                    raw = f.read()
            except (OSError, UnicodeError) as exc:
                ap.error(str(exc))
        if option == "--review" and not raw.strip():
            ap.error("Empty draft.")
        res = lint_ottoman_unicode(raw) if option == "--lint" else review_draft(raw)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(0 if res["passed"] else 1)

    if args.scan:
        scans = [scan_rasm(q, genre_q=args.genre, strict=args.strict, prefer_genres=args.prefer_genre)
                 for q in args.scan]
        print(json.dumps({"scans": scans}, ensure_ascii=False, indent=2))
        return

    matches = search_lexicon(rasm_q=args.rasm, sigil_q=args.sigil, text_q=args.query,
                             genre_q=args.genre, strict=args.strict, prefer_genres=args.prefer_genre)
    print(json.dumps({"count": len(matches), "matches": matches}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
