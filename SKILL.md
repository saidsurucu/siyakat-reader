---
name: siyakat-paleography
description: >-
  Osmanlı siyakat (siyâkat) yazısını ve divan rakamlarını (erkâm-ı divâniyye,
  Ottoman Siyaq Numbers) oku, çeviriyazıya aktar ve hesaplarını denetle.
  Siyakatli arşiv belgeleri, tahrir, mevâcib, cizye, avârız, evkâf ve maliye
  defterlerinde harf, rumuz, tutar, tarih veya merdiven hesabı çözümlerken kullan.
---

# Osmanlı siyakatı ve divan rakamları

İstenen satır, işaret veya hesapla başla. Tam defter incelemesinde aşağıdaki adımları birleştir. Okuma için görüntü yoksa mevcut transkripsiyonu ya da hesabı inceleyebilir, görsel doğrulama için gereken sayfa veya kesiti belirtebilirsin. Sözlük eşleşmesini ve hesap tutarlılığını tek başına okuma kanıtı sayma.

## Kaynak seçimi

| İhtiyaç | Başvuru |
|---|---|
| Harf biçimi, bitişme, harf ve rakam ayrımı | [Harfler ve Fekete dizini](references/01_letter_anatomy_and_ligatures.md) · Levha 01–06, 11–12 |
| Rakam dizilişi, Unicode, kesir, benzer şekiller | [Divan rakamları](references/02_divan_rakamlari_and_fractions.md) · Levha 07–09, 11 |
| Kısaltma, ay, kıst, tarih, iptal şerhi ve tek varak tahvîl/tezkire şablonları | [Rumuzlar, takvim ve tezkire şablonları](references/03_abbreviations_and_formulas.md) |
| Defter düzeni, vergi, ücret, hesap türleri ve JSON girdileri | [Defter türleri ve denetim örnekleri](references/04_defter_genres_and_merdiven.md) · Levha 10, 12–13 |
| Kararsız harf, kelime sınırı, ekli biçim veya bağımsız ikinci okuma | [Alternatif okumaları sınama](references/05_alternative_readings.md) · `--scan` |
| Tek varak tezkirede şekli şekle karşılaştırma, uzun çizgilerin sahibi, sık karışan harfler | [Çözümlü teslîm tezkiresi](references/06_solved_teslim_tezkiresi_1132.md) · Levha 14 |

İlgili başlıktaki levhayı bir görsel görüntüleyiciyle aç. Önce aynı kâtibin açık örneklerini ara. Sonra levhadaki harf, rakam veya örnek numarasıyla karşılaştır. Yalnız inceleyebildiğin levha ve hücreye atıf yap.

Levhalar 2.000–4.000 piksel genişliğindedir ve bütün hâlinde açıldığında küçük hücreler okunmayabilir. Hücre seçilemiyorsa levhayı belge gibi kes: önce `--raw --mode overview` ile ızgarayı çıkar, sonra ilgili hücreyi `--raw --mode crop --box ...` ile büyüt.

Komutları bu `SKILL.md` dosyasının bulunduğu dizinde çalıştır. Belge ve çıktı için mutlak yollar kullan. Sözlük ve hesap aracı Python 3.9+ ile çalışır. Görüntü aracı için güncel Pillow, PDF için ayrıca PyMuPDF gerekir. Gerekirse görüntü komutlarında `python3` yerine `uv run --isolated --no-project --with pillow --with pymupdf python` kullan. Araç çalışmazsa hangi denetimin yapılamadığını belirt.

## Belgeyi konumlandır

- Özgün renkli görüntüyü koru; sert kontrast artışı bitişik siyakat harflerini birbirine yapıştırabileceği için kesitleri daima **ham (kontrastsız) yakın büyütmeyle** birlikte incele. Başlık, satır ve sütun sınırları, derkenâr, mühür, terkin, alt toplam ve devir işaretlerini ayır. Varak kenar ve köşelerindeki şerh/imzalar sayfaya eğik, yan veya **baş aşağı** atılmış olabilir; kesiti döndürüp `صح` işaretindeki `ح` ağzının sağa açıklığı ve `ک` değneğinin `45°` sağa-yukarı eğimiyle gerçek yazı yönünü doğrula. Tek işaret için çevresindeki satırın bir bölümünü de incele.
- Çift sayfada genellikle önce sağ, sonra sol sayfayı izle. Dosya adlarındaki `sag_varak_b` ve `sol_varak_a` birer çalışma etiketidir. Gerçek varak numarası ve yüzü için numaralamayı ve metin devamını kontrol et.
- Sıkışık sayfayı örtüşen şeritlerde oku. Örtüşmedeki satırları bir kez say. Çok sütunlu sayfalarda `--mode columns --columns 3` gibi bir seçimle sağdan sola ilerle.
- `--page` PDF sayfasını veya TIFF karesini **sıfırdan** sayar. Aşağıdaki örneklerde `BELGE` kaynak dosyanın tam yolu, `CIKTI` bu çalışma için ayrı bir klasördür.

```bash
python3 scripts/siyakat_image_prep.py "$BELGE" --out-dir "$CIKTI" \
  --page 0 --split-spread both --deskew --mode all --strips 5 --overlap 0.15
python3 scripts/siyakat_image_prep.py "$BELGE" --out-dir "$CIKTI" \
  --page 0 --split-spread right --deskew --mode crop --box "55,30,95,48" --upscale 2.5
```

Tek sayfada iki komuttan da `--split-spread` seçeneğini kaldır. Cilt kesimini kontrol et, yanlışsa iki komutta da örneğin `--gutter-pct 51.5` ile düzelt. `--box` yüzdeleri seçili ve düzeltilmiş sayfanın sol üstünden sağa ve aşağıya ölçülür. Genel görünüm ve kesitte sayfa, taraf, kesim, DPI ve eğim ayarlarını aynı tut. Kritik okumada bunları ve kutu koordinatlarını kaydet. `--channel red --bg-normalize` arka yüz izini azaltabilir, kırmızı şerhleri de silebilir. Özgün renklerle karşılaştır.

Araç varsayılan olarak kontrastı ve keskinliği artırır. Ham kesit için aynı komuta `--raw` ekle. Bu seçenek kanal, zemin, kontrast ve keskinlik adımlarının hepsini atlar, dosya adına `_raw` ekler ve `--channel` ya da `--bg-normalize` ile birlikte kullanılamaz. Baş aşağı şerh için `--rotate 180` ekle. Döndürme saat yönündedir (`90`, `180`, `270`). Kesitte kutu döndürülmemiş sayfada ölçülür, sonra kesit çevrilir. Diğer modlarda bütün sayfa çevrilir.

```bash
python3 scripts/siyakat_image_prep.py "$BELGE" --out-dir "$CIKTI" \
  --page 0 --mode crop --box "70,82,98,98" --upscale 2.5 --raw --rotate 180
```

## Satırı ve hesabı oku

1. **Önce görüntü.** Sözlük ve şablonlara bakmadan ham kesitte seçilen harf iskeletini (*rasm*) ve olası kelime sınırlarını belirle. Tereddütlü yerde hangi çizginin hangi harfe ait olduğu değişiyorsa iki olasılığı da koru. Kâtip boşluk bırakmış olsa bile bir parçanın önceki kelimeye veya sonraki satıra bağlanıp bağlanmadığını denetle.
   - **Uzun çizgilerin sahibi:** Harfleri okumadan önce satırdaki her uzun yatay veya çapraz çizgiyi tek bir kelimeye bağla. Sağ ucunda yukarı diş olan çizgi çoğu kez son `ل / ی / ب / ت` harfidir ve üstündeki yazı başka kelimelerdir. Sahibi bulunamayan çizgiyi açık bırak, altındaki veya üstündeki harfe katma. Örnekler için `plate_14`.
2. **Sonra bağlam.** Başlığa ve düzene göre geçici bir belge türü seç. Tek varak ortasında 2–6 satırlık müstakil kayıtlarda `--genre tezkire` ile şablonlara bak. Belge türü kelime dağarcığını sınırlamaz. Bir satırda farklı kalemlere ait terimler, takvimler ve birimler bulunabilir.
   - **Belirsiz okumalar.** Kelime sınırı şüpheliyse veya görünen harfler kalıba uymuyorsa [alternatif okuma adımlarını](references/05_alternative_readings.md) uygula. Aynı kesitin farklı iskeletlerini tekrarlı `--scan` ile karşılaştır. `--prefer-genre` eşdeğer adayları sıralar, `--genre` diğer türleri eler. Özellikle ad, unvan, tutar veya tarih sonucu değiştiriyorsa ilk tahmini görmeyen ikinci bir okuyucudan yararlanabilirsin. Tek ajanla da karşı okuma yapabilirsin.
   - **İlk kelimeye ve tek mali çerçeveye kilitlenme:** Çift kanatlı `تحویل` başlığının hemen altına sıkışan ilk ibarede tek bir tahmin veya bağlama saplanıp tüm satırı ona göre kurgulama; `ع اقچه =` (`عن اقچهٔ ...`), `عن مال ...` ve `[Şahıs adı + unvan]` kalıplarını, tamlayanlarda ise **evkâf**, **mukâtaa/gümrük**, **cizye** ve **avârız/sefer** çerçevelerini paralel sına.
   - **Halkasız yatay `ـف`, zincirleme keşîdeler ve satır sonu izâfeti (`:`):** `ب، س، ف، ق، ک، ن، ی` sonlarının sola düz uzanan yatay kuyruklarını üstüne geri dönülerek yazılmış sonraki ibareden ayır. Sonda **`ف` (`ـف`; ör. `مصرف`, `سیف`, `اوقاف`)** çoğu kez baş halkasını kaybedip `ـی / ـن` gibi düz yatay çizgiye dönüşür; halka yok diye `ـف` adaylarını eleme. Bir kelimenin yatay keşîdesi üstündeki istifi yalnız tek kelimelik unvan sanma; iki kelimelik muhasebe zarflarının da keşîde üstüne binip kendi son kuyruğunu sonraki ibarenin altına basamaklı uzatabileceğini hesaba kat ve birleşik `--rasm` sorgusu koştur. Satır sol uçta `:` veya `=` ile bitiyorsa alt satırın ilk kelimesini tamlayan olarak bağla.
   - **Üstten örten `سنه` çizgisi:** Yıl rakamından önceki yatay `سنه` keşîdesinin altında iki küçük harf varsa `فی <gün> <ay>` yanında `در` ihtimalini de sına.
   - `--rasm` aramasında gerekirse `--strict` ile başla, ardından gevşek (*loose*) adaylara ve Fekete `plate_06` (1–105) hücrelerine bak. Noktasız kişi ve yer adlarını kesinleştirme. `مزبور` gibi göndermeleri metinde koru, açıklamada dayanağı varsa `[= yukarıda geçen …]` biçiminde çöz.
3. **Kalemleri toplamadan önce** yazılı `اصل مال`, `یکون`, `منها` ve `الباقی` tutarlarını bağımsız kaydet. Belirsiz, çok basamaklı veya kritik rakamları yakın kesitte kontrol et. Sıfır işareti bulunmayan divan rakamlarını aynı sayfadaki `٠١٢٣٤٥٦٧٨٩` dizisinden ayır. Bir rakamın başı üstteki veya yandaki çizgiye değiyorsa önce o çizginin sahibini bul. Sahibi başka bir kelimeyse çizgiyi rakama katma. Belirlenemiyorsa bütün adayları (ör. `١١٣٢` / `١٢٣٢`) eşit ağırlıkla ver, hiçbirini metinde öne çıkarma ve belgeyi tek yıla tarihleme.
4. Miktarı, fiyatı, tutarı ve para birimini ayrı tut. Kileyi akçeye ekleme. Sikke dökümünü ikinci kez toplama. Açıkça iptal edilen, mükerrer veya hâric-i yekûn kalemini `"include": false` ile dışarıda bırak ve sebebini sakla. Okunamayan tutara sıfır verme.
5. Fark çıkarsa önce kapsam, devir, düşümler, birim, kur ve kesirleri, ardından `60/80`, `600/800`, `7/9` ve `4/6` gibi benzer şekilleri yeniden incele. İlk okumayı koru. Düzeltme yaparsan görsel dayanağını göster. Sebebi kanıtlanamayan farkı açık bırak.

```bash
python3 scripts/siyakat_lexicon.py --rasm "فرموده"
python3 scripts/siyakat_lexicon.py --genre tezkire
python3 scripts/siyakat_lexicon.py --rasm "حاصل" --strict
python3 scripts/siyakat_lexicon.py --scan "عوارض خانه" --scan "عوارضخانه" --prefer-genre avariz
python3 scripts/siyakat_lexicon.py --sigil "ق" --genre tahrir
python3 scripts/siyakat_lexicon.py --query "narh"
python3 scripts/siyakat_math_audit.py date 1300 3 31 --calendar mali
python3 scripts/siyakat_math_audit.py encode "28560+1/2"
python3 scripts/siyakat_math_audit.py decode "𞴵𞴦𞴗𞴏𞴼"
python3 scripts/siyakat_math_audit.py units 1 kise-500 --rate 120
python3 scripts/siyakat_math_audit.py audit '{"type":"merdiven","stated_total":"100+1/3","items":[{"stated":67},{"stated":"33+32/96"},{"label":"Terkîn","stated":500,"include":false}]}'
```

`--query` sözlükte Latin harfli okunuş, anlam ve Osmanlıca alanlarında arar, Türkçe işaretler yazılmasa da eşleşir. `date` komutunda ay numarası Hicrî takvimde 1 Muharrem ile 12 Zilhicce arasındadır, `--calendar mali` ile 1 ocak ve 3 marttır. `audit` çıkış kodu 0 uyum, 1 fark veya karşılaştırma yokluğu, 2 geçersiz girdi demektir. Kod 1 geldiğinde çıktıyı hata sayma, `checks` ve `diagnostics` alanlarını oku.

## Teslimden önce zorunlu tarama

Bu adımı tek satırlık işler dışında atlama. Taslağı Arap harfleriyle bir dosyaya yaz, okunamayan yere `[؟]`, tereddütlü kelimenin ardına `(؟)` koy.

```bash
python3 scripts/siyakat_lexicon.py --review "@/tam/yol/taslak.txt"
```

1. `open_spots` içindeki her yer için ham kesite dön. Çizgilerin sahibini yeniden belirle, en az iki farklı iskelet yaz ve ikisini tek komutta `--scan` ile karşılaştır. `(؟)` için araç aynı veya yakın iskeletli başka biçimleri `same_or_near_skeleton` alanında verir. Liste boşsa iskeletin kendisi yanlış olabilir.
2. `formula_gaps` içindeki her eksik için görüntüde `look_for` kelimesini ara. Çoğu kez hemen yanındaki, başka okuduğun kelimedir (ör. `شده` ardında `برموجب` sanılan `فرموده`). **Görüntüde karşılığı yoksa metne ekleme**, eksik bırak.
3. Metin değiştiyse taramayı yinele. Kod 1 metnin yanlış olduğunu değil, bakılacak yer kaldığını gösterir. Sınadığın hâlde açık kalan yerde hangi okumaları neden elediğini sonuçta kısaca belirt.

## Sonucu sun

Kullanıcının istediği dili, yazı sistemini ve kapsamı izle. Tam sayfa için künye ve yer bilgisi, satır sırasıyla aktarım, varsa hesap karşılaştırması ve tereddütlü okumaları ver. Belirsiz noktada satırı veya kesiti, güven gerekçesini ve desteklenen alternatifleri belirt.

- `[okundu]` görüntüde seçilen veriyi, `[çıkarım]` hesap veya bağlamdan elde edilen sonucu, `[varsayım]` sınanacak öneriyi gösterir. Okunamayan yeri `[?]` bırak. Hesapla bulunan tutarı diplomatik metne ekleme.
- Son kontrolde her kelimeyi kesitteki yerine geri bağla. Bir çizgiyi iki kelime için kullanma. Başlığı, eki veya izâfeti yalnız kalıptan tamamladıysan eklediğin kısmı köşeli parantezle göster. Görüntü iki okumayı da destekliyorsa ayrımı sağlayamayan harfi belirt.
- Osmanlıca metinde kef `ک`, ye `ی`, gâf `گ`, he `ه`, izafet `هٔ` (U+0647 ve U+0654), gerekli yerlerde ZWNJ (U+200C) ve olağan rakamlar için `٠١٢٣٤٥٦٧٨٩` kullan. Siyakat işaretlerini, doğrudan Arapça alıntıları ve kullanıcının özel çevriyazı tercihlerini koru.
- Arap harfli aktarımı `python3 scripts/siyakat_lexicon.py --lint "@/tam/yol/metin.txt"` ile denetle. Uyarıları kaynakla karşılaştır. Bu denetim seçili kod noktalarını tarar, imlayı ve okumanın doğruluğunu ayrıca incele.
