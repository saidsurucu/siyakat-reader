# Siyakat Reader — Osmanlı Siyakat Paleografyası ve Divan Rakamları Agent Skill'i

Osmanlı arşiv belgelerindeki **siyakat (siyâkat) yazısını** ve **divan rakamlarını (*erkâm-ı divâniyye*, Unicode `U+1ED00–U+1ED4F`)** okumak, çeviriyazıya aktarmak ve muhasebe/merdiven hesaplarını matematiksel olarak denetlemek için hazırlanmış kapsamlı AI Agent Skill paketi.

Tapu tahrir, rûznâmçe, başmuhâsebe (*merdiven yöntemi*), mevâcib/ulûfe, ehl-i hiref, cizye (1691 öncesi *hâne* ve 1691 sonrası *evrâk* sistemi), avârız, mukâtaa, mâlikâne, eshâm ve evkâf muhasebe defterleri ile tek varaklık BOA *tahvîl, irsâliye, hazine tezkiresi ve ruûs* evrakını kapsar. Arap harfli Osmanlıca çıktılarda [osmanlica-transkripsiyon](https://github.com/saidsurucu/osmanlica-transkripsiyon) Unicode standardını uygular.

---

## İçerik ve Dizin Yapısı

```text
siyakat-reader/
├── SKILL.md                                         # Ajan iş akışı ve doğrulama kuralları
├── references/
│   ├── 01_letter_anatomy_and_ligatures.md           # Siyakat harf anatomisi, çakışma tuzakları ve Fekete 1-105 ligatür anahtarı
│   ├── 02_divan_rakamlari_and_fractions.md          # Divan rakamları, Unicode U+1ED00 tablosu, yüzyıl evrimi ve 96 paydalı kesirler
│   ├── 03_abbreviations_and_formulas.md             # Rumûzât, Hicrî/Malî takvim, Sıvış yılı, kontrol şerhleri ve tek varak tahvîl/tezkire şablonları
│   ├── 04_defter_genres_and_merdiven.md             # Defter türleri, Merdiven yöntemi ve JSON muhasebe denetim şablonları
│   ├── 05_alternative_readings.md                   # Kelime sınırları, ekli biçimler ve bağımsız ikinci okuma
│   └── 06_solved_teslim_tezkiresi_1132.md           # Kelime kelime çözümlü tezkire, çizgi sahipliği ve karışan şekiller
├── resources/
│   ├── plates/                                      # 14 yüksek çözünürlüklü paleografik karşılaştırma levhası (plate_01..14.png)
│   └── siyakat_extended_lexicon.json                # Fekete 1-105 ligatürleri, tezkire şablonları ve Zafer Şık siyakat lügati (toplam 1.358 madde)
├── scripts/
│   ├── siyakat_image_prep.py                        # 16-bit TIFF güvenli okuma, çift varak ayırma, deskew, bleed-through bastırma, ham (--raw) ve döndürülmüş (--rotate) 2.5x kesit
│   ├── siyakat_lexicon.py                           # Noktasız rasm çözücü, 1.358 maddelik siyakat sözlüğü (14 belge türü), taslak denetimi (--review) ve Unicode linter
│   └── siyakat_math_audit.py                        # Unicode Ottoman Siyaq kodlayıcı/çözücü, rasyonel Merdiven/defter denetçisi ve takvim/ölçü çevirici
└── tests/
    └── test_siyakat.py                              # Birim ve CLI doğrulama test paketi (unittest)
```

---

## Komut Satırı Araçları (`scripts/`)

### 1. Görüntü Ön-İşleme ve Bölgeleme (`siyakat_image_prep.py`)
`numpy` gerektirmez; yalnızca Python standart kütüphanesi + `Pillow` (PDF girdileri için isteğe bağlı `pymupdf`) kullanır:

```bash
# Çift varaklı defter taramasını sağ (1_sag_varak_b) ve sol (2_sol_varak_a) olarak ayır,
# eğriliği düzelt, arka sayfa mürekkep kusmasını bastır ve ızgaralı şeritler üret:
python3 scripts/siyakat_image_prep.py belge.tif \
  --out-dir /tmp/siyakat_out --split-spread both --deskew \
  --channel red --bg-normalize --mode all --strips 5 --overlap 0.15

# İzole ortamda PDF sayfası işleme (uv ile):
uv run --isolated --no-project --with pillow --with pymupdf python \
  scripts/siyakat_image_prep.py defter.pdf --page 0 --out-dir /tmp/siyakat_out --mode overview

# Şüpheli bir Divan rakamı veya yekûn satırı için 2.5x büyütülmüş kesit:
python3 scripts/siyakat_image_prep.py belge.tif \
  --out-dir /tmp/siyakat_out --mode crop --box "55,30,95,48" --upscale 2.5

# Aynı kesitin özgün renkli (kontrast ve keskinlik uygulanmamış) hâli; baş aşağı şerh için 180° çevrilmiş:
python3 scripts/siyakat_image_prep.py belge.tif \
  --out-dir /tmp/siyakat_out --mode crop --box "70,82,98,98" --upscale 2.5 --raw --rotate 180
```

### 2. Noktasız İskelet (*Rasm*) Çözücü, Rumûzât Sözlüğü ve Unicode Linter (`siyakat_lexicon.py`)

```bash
python3 scripts/siyakat_lexicon.py --rasm "حاسل"          # Noktasız siyakat iskeletiyle arama (حاصل)
python3 scripts/siyakat_lexicon.py --scan "دفترخانه" --scan "دفتر خانه" --strict
python3 scripts/siyakat_lexicon.py --rasm "مزعه‌ها" --prefer-genre tahrir
python3 scripts/siyakat_lexicon.py --rasm "فرموده"        # Fekete plate_06 ligatür ve tezkire kalıbı eşleşmeleri
python3 scripts/siyakat_lexicon.py --sigil "ق"            # Tek/çok harfli kısaltmanın defter türlerine göre anlamları
python3 scripts/siyakat_lexicon.py --query "narh"         # Latin harfli okunuş ve anlam alanlarında anahtar kelime araması
python3 scripts/siyakat_lexicon.py --genre tezkire        # Tek varak tahvîl, irsâliye, hazine tezkiresi ve ruûs şablonları
python3 scripts/siyakat_lexicon.py --genre evkaf          # Defter türüne göre mali klişeler (tahrir, cizye, mevacib, evkaf, kontrol, lugat...)
python3 scripts/siyakat_lexicon.py --review @taslak.txt   # Teslimden önce: okunamayan/tereddütlü yerler ve eşi eksik kalıplar
python3 scripts/siyakat_lexicon.py --lint @transkript.md  # Arapça U+0643/064A/0649/0629 ve Farsça rakam (U+06F0-06F9) denetimi
```

`--scan` aynı kesit için farklı harf ve kelime sınırı önerilerini karşılaştırır. `--prefer-genre` eşit düzeydeki sonuçları sıralarken diğer türleri korur. `--genre` yalnız seçilen türü getirir. Ek ayrıldıktan sonra kökte bir harflik farkla bulunan adaylar `stemmed_near` olarak işaretlenir. Bu adaylar `--strict` modunda gösterilmez. Ayrıntılar ve isteğe bağlı ikinci okuyucu için [alternatif okuma rehberine](references/05_alternative_readings.md) bakın.

### 3. Divan Rakamları, Takvim/Sıvış ve Muhasebe Denetçisi (`siyakat_math_audit.py`)

Tam rasyonel (`fractions.Fraction`) aritmetikle `merdiven`, `tahrir`, `evkaf`, `mukataa`, `mevacib`, `cizye`, `cizye_hane` ve `avariz` hesaplarını denetler:

```bash
# Sayı/kesir <-> Unicode Ottoman Siyaq (U+1ED00..U+1ED4F) dönüşümü
python3 scripts/siyakat_math_audit.py encode "28560+1/2"
python3 scripts/siyakat_math_audit.py decode "𞴵𞴦𞴗𞴏𞴼"

# Hicrî ve Rûmî/Malî (1 Mart yılbaşı, Sıvış yılları ve 1333 Takvim-i Garbî geçişi) tarih dönüşümü
python3 scripts/siyakat_math_audit.py date 1300 3 31 --calendar mali

# Osmanlı para ve ölçü birimleri (akçe, para, guruş, kîse, yük, okka, dirhem, kantar, İstanbul kilesi, 96 tabanlı kesirler)
python3 scripts/siyakat_math_audit.py units 10 kile

# Merdiven / Defter yekûn sağlaması (uyuşmazlıkta 60↔80, 600↔800, 7↔9, 4↔6 ve buçuk farklarını teşhis eder)
python3 scripts/siyakat_math_audit.py audit '{
  "type": "merdiven",
  "stated_total": "100+1/3",
  "items": [
    {"label": "Kalem 1", "stated": 67},
    {"label": "Kalem 2 (sülüs)", "stated": "33+32/96"},
    {"label": "Terkîn (iptal)", "stated": 500, "include": false}
  ]
}'
```

---

## Testler

```bash
python3 -B -m unittest discover -s tests -v
```

---

## Kurulum

### Google Antigravity
```bash
git clone https://github.com/saidsurucu/siyakat-reader.git \
  ~/.gemini/config/skills/siyakat-paleography
```

### Claude Code
```bash
git clone https://github.com/saidsurucu/siyakat-reader.git \
  ~/.claude/skills/siyakat-paleography
```

### OpenAI Codex CLI
```bash
git clone https://github.com/saidsurucu/siyakat-reader.git \
  ~/.codex/skills/siyakat-paleography
```

### Claude.ai / Claude Desktop
Depoyu `.git` geçmişi olmadan ve skill adını taşıyan bir klasörle paketleyip Claude'un Skills bölümünden yükleyin:

```bash
git archive --format=zip --prefix=siyakat-paleography/ -o siyakat-paleography.zip HEAD
```

Hesaba yüklenen kopya depoyla eşitlenmez. Güncellemeden sonra paketi yeniden oluşturup yükleyin.

---

## Başlıca Paleografik Kaynakça

- Mahmud Bedreddin Yazır, *Siyakat Yazısı* (1941) ve *Eski Yazıları Okuma Anahtarı* (1983), Vakıflar Genel Müdürlüğü Yayınları.
- Lajos Fekete, *Die Siyāqat-Schrift in der türkischen Finanzverwaltung* (1955), Budapeşte.
- Said Öztürk, *Osmanlı Arşiv Belgelerinde Siyakat Yazısı ve Tarihi Gelişimi* (1994/1996) ve TDV İA *Siyakat* maddesi.
- Halil Sahillioğlu, TDV İA *Divan Rakamları* maddesi ve *Sıvış Yılı Buhranları* araştırmaları.
- İsmail Otar, *Muhasebede Siyakat Rakamları* (1991) ve *Risâle-i Felekiyye (Kitâbü's-Siyâkat)* incelemeleri.
- Cemal Elitaş, Oktay Güvemli vd., *Osmanlı İmparatorluğu'nda 500 Yıl Boyunca Kullanılan Muhasebe Yöntemi: Merdiven Yöntemi* (2008), Maliye Bakanlığı Yayınları.
- Anshuman Pandey, *Proposal to Encode Ottoman Siyaq Numbers in Unicode* (`L2/17-348R`) ve Unicode Standardı `U+1ED00–U+1ED4F`.
- Sakine Akcan Ekici, *Ehl-i Hiref Defterlerini Okuma Notları: Siyakat Yazısı* (2025).
- Zafer Şık, *Görüntülü Konuşan Kitap: Siyakat Yazısı Videolu Okumalar* (2019/2020) — arşiv belgeleri lügati ve tahvîl/tezkire örnekleri.

## Lisans

Kod ve dokümantasyon [MIT](LICENSE) lisansı altındadır; `resources/plates/` altındaki paleografik referans levhaları ilgili akademik kaynaklardan araştırma ve eğitim amaçlı görsel karşılaştırma için derlenmiştir.
