# Siyakat Kısaltmaları (*Rumûzât*), Takvim/Sıvış Şifreleri, Kâtip Kontrol İşaretleri ve Mali Klişeler

*(Kaynak Sentezi: Lajos Fekete 1955 s. 43–63, Halil Sahillioğlu [Sıvış Yılı], Zafer Şık 2019 s. 54–94, Sakine Akcan Ekici 2025, İsmail Otar [Risâle-i Felekiyye])*

Noktasız bir iskeleti (*rasm*), tek harfli kısaltmayı veya Unicode uyumluluğunu denetlemek için:
```bash
python3 scripts/siyakat_lexicon.py --rasm "<noktasız_iskelet>"
python3 scripts/siyakat_lexicon.py --sigil "<harf>"
python3 scripts/siyakat_lexicon.py --genre kontrol
python3 scripts/siyakat_math_audit.py date 1121 1 1 --calendar hijri
```

---

## 1. Hicrî Aylar, 4 Mevâcib Kıstı ve Osmanlı Malî / Rûmî Takvimi (*Sıvış Yılı*)

### A. Tarih Satırlarındaki Tek/Çift Harfli Hicrî Ay Rumuzları (`فی ٢٥ ن سنه ١١٠٤`)
Siyakatte bu rumuzlar **noktasız** yazıldığı için bağlamdan (`فی <gün> <rumuz> سنه <yıl>`) tanınır:

| Ay No | Hicrî Ay | Standart Rumuz | Siyakatteki Noktasız Görünümü |
|---|---|---|---|
| 1 | Muharrem (`محرم`) | **`م`** | Küçük `م` |
| 2 | Safer (`صفر`) | **`ص`** | Gözlü `ص` |
| 3 | Rebîülevvel (`ربیع‌الاول`) | **`را`** | Bitişik veya ayrık `را` |
| 4 | Rebîülâhir (`ربیع‌الاخر`) | **`ر`** | Köşeli tek `ر` |
| 5 | Cemâziyelevvel (`جمادی‌الاول`) | **`جا`** | Noktasız `حا` |
| 6 | Cemâziyelâhir (`جمادی‌الاخر`) | **`ج`** | Noktasız `ح` |
| 7 | Receb (`رجب`) | **`ب`** | Noktasız tek çanak/yatay çizgi `ٮ` |
| 8 | Şa'bân (`شعبان`) | **`ش`** | Noktasız `س` |
| 9 | Ramazân (`رمضان`) | **`ن`** | **Tam kapalı küçük daire (`o`)** veya çanak! (Sıfır DEĞİLDİR!) |
| 10 | Şevvâl (`شوال`) | **`ل`** | Dik/kancalı `ل` |
| 11 | Zilkade (`ذی‌القعده`) | **`ذا`** | Noktasız `دا` |
| 12 | Zilhicce (`ذی‌الحجه`) | **`ذ`** | Üçgen tabanlı noktasız `د` |

- **Ay Günleri:** `غره` (*gurre*, kısaltması `غ` veya `عن غرهٔ` = ayın 1'i), `سلخ` (*selh* = ayın son günü, 29/30), `غایت` (*gâyet* = ay sonu), `اوائل` (*evâil* = 1–10), `اواسط` (*evâsıt* = 11–20), `اواخر` (*evâhir* = 21–30).

### B. Üç aylık ulûfe ve mevâcib dönemleri

Aşağıdaki günler hesabî Hicrî takvimdeki ay toplamlarıdır. [TDV, Ulûfe](https://islamansiklopedisi.org.tr/ulufe) her kıst için 88,5 gün üzerinden yapılan ödeme hesabını da anlatır. Belgenin ödeme usulünü ayrıca belirleyin.

| Rumuz | Dönem | Aylar | Hesabî gün |
|---|---|---|---|
| `مصر` | Masar | Muharrem, Safer, Rebîülevvel | 89 |
| `رجج` | Recec | Rebîülâhir, Cemâziyelevvel, Cemâziyelâhir | 88 |
| `رشن` | Reşen | Receb, Şâban, Ramazan | 89 |
| `لذذ` | Lezez | Şevval, Zilkade, Zilhicce | 88, artık yılda 89 |

`در واجب مصر` ifadesinde ulûfe bağlamı Masar okumasını destekler. Coğrafî bağlamda Mısır ihtimalini koruyun. `audit` için ilgili [kıst örneklerine](04_defter_genres_and_merdiven.md) bakın.

### C. Osmanlı Malî / Rûmî Takvimi, Süryânî Ayları ve *Sıvış Yılı* Tuzağı
Osmanlı maliyesinde kimi **gelirler** (mukâtaa, aşar, gümrük) güneş yılına (`365` gün, **1 Mart** yılbaşı), **maaş giderleri** (mevâcib, vazâif) ise kamerî Hicrî yıla (`354` gün) bağlı olabilirdi.
1. **Malî / Süryânî Aylar (1 Mart Başlangıçlı):** `مارت / آذار` (*Mart / Âzâr*), `نیسان` (*Nîsân*), `مایس / ایار` (*Mayıs / Eyyâr*), `حزیران` (*Hazîrân*), `تموز` (*Temmûz*), `اغستوس / آب` (*Ağustos / Âb*), `ایلول` (*Eylûl*), `تشرین اول` (*Teşrîn-i Evvel*), `تشرین ثانی` (*Teşrîn-i Sânî*), `کانون اول` (*Kânûn-ı Evvel*), `کانون ثانی` (*Kânûn-ı Sânî*), `شباط` (*Şubât*). Mevsimsel taksitler: `نوروز سلطانی` (*Nevrûz* = 21 Mart), `روز خضر` (*Rûz-ı Hızır* = 6 Mayıs), `روز قاسم` (*Rûz-ı Kâsım* = 8/9 Kasım).
2. **Sıvış yılı.** Kamerî ve güneş yıllarının uzunluk farkı nedeniyle bazı malî yıl numaraları atlanmıştır. [TDV, Takvim](https://islamansiklopedisi.org.tr/takvim) mart girişi hesabını açıklar. Erken tarihleri tek bir sabit yıl farkıyla çevirmeyin. Araç 1256 öncesinde ilgili hesabî Hicrî yıla düşen Jülyen 1 Mart’ı arar. Bu tahmini dönemin cetvelinden doğrulayın. O yıl 1 Mart bulunamadığında araç tarih üretmez. Hicrî tarih kendi başına geçerli olabilir.
3. **Rûmî çevrim.** `date 1300 3 31 --calendar mali` komutunda 1 ocak, 2 şubat, 3 marttır. 1256–1332 aralığında yıl martta başlar, ocak ve şubat sonraki Jülyen yıla aittir. 15 Şubat 1332’yi 1 Mart 1333 izler. 1333 on aydır. 1334’ten itibaren yıl ocakta başlar ([İTÜ, takvim değişikliği](https://astronomi.itu.edu.tr/genel/takvimler-ii/)). Yalnız yıl veya ay verilirse aracın kullandığı ilk günü belgede yazılıymış gibi aktarmayın. Hicrî çevrimde hilâl farkı olabilir ([TTK Tarih Çevirme Kılavuzu](https://ttk.gov.tr/tarih-cevirme-kilavuzu/)).
4. **Aynı Belgede Çift Takvim:** Bir mukâtaa mahsup belgesinde gelir dönemi `عن اول مارت سنه ... الی غایت شباط` (güneş yılı) iken, aynı belgedeki mahsup edilen ulûfe gideri `در واجب مصر سنه ...` (kamerî kıst) olabilir; ikisini tek takvime indirgemeyin!

---

## 2. Kâtip Kontrol, Mukâbele ve İptal İşaretleri (`--genre kontrol`)

Defter kenarlarındaki ve satır üstlerindeki bürokratik denetim işaretleri muhasebe toplamını doğrudan etkiler:

| İşaret / İbare | Okunuşu | Diplomatik ve Matematiksel İşlevi |
|---|---|---|
| **`صح`** | *Sahh* | Kalem şefinin/halifenin kaydı kontrol edip doğruladığını gösteren onay işareti (uzatılmış yatay veya çengelli `صح`). |
| **`مقابله شد`** | *Mukâbele şüd / olundı* | İki kâtibin asıl defterle sureti satır satır okuyup karşılaştırdığını gösterir. |
| **`قید شد / ثبت شد / دفتر شد`** | *Kayd / Sebt / Defter şüd* | Belgenin ilgili kalem defterine işlendiğini bildirir (`plate_12` Yazır 1983 s. 156'daki *Kayd şüde* örneklerine bakın). |
| **`تطبیق`** | *Tatbîk* | Mühür veya kaydın kalemdeki aslına uygunluğu tasdiki. |
| **`نقلت / نقل شد`** | *Nukilet / Nakl şüd* | Kaydın başka bir deftere veya sayfaya aktarıldığını gösterir (genellikle üstü uzun eğik çizgiyle kesilir). |
| **`ترکین / ترقین / محو / باطل`** | *Terkîn / Mahv / Bâtıl* | Resmi defterde kazıntı (*hakk*) yasak olduğundan iptal edilen kaydın üstüne düşülen şerhtir. **`audit` JSON'unda mutlaka `"include": false` yapılır; yekûna katılmaz!** |
| **`مکرر`** | *Mükerrer* | Yanlışlıkla çift yazılmış kalem; biri toplamdan düşülür (`"include": false`). |
| **`داخل یکون / خارج یکون`** | *Dâhil-i / Hâric-i yekûn* | Derkenâr kaleminin ana toplama katılıp katılmadığını açıkça bildirir. |
| **`هیچ`** vs **`فقط / یالکز`** | *Hîç* / *Fakat / Yalnız* | Klasik dönemde `هیچ`, XVIII–XIX. yy.'da `فقط / یالکز` rakam sonunu kilitleyen tahrifat önleyicidir. |
| **`جائزه / خوب`** vs **`عائده / جائزه`** | *Câize* ayrımı | İlhanlı *Risâle-i Felekiyye* geleneğinde satır başı `جائزه / خوب` kontrol tikidir; Osmanlı defterlerinde ise metin içi `عائده / جائزه` memur harcı/caizesi tutarıdır — ikisini karıştırmayın! |

---

## 3. Çok Anlamlı Tek Harfli Siyakat Rumuzları ve Atıf Zamirleri

### A. Tek Harfli Rumuzların Bağlama Göre Çözümü (`--sigil`)
- **`م`**: 1) Tarihte: **Muharrem** (`محرم`), 2) Tahrir şahıs altında: **Mücerred** (`مجرد`), 3) Mevâcib isim üstünde: **Mevcûd** (`موجود` - *mimleme*), 4) Mevâcib şerhinde: **Müteveffâ** (`متوفی`), 5) İbarede: **Mezbûr / Mezkûr** (`ولد م` = *veled-i mezbûr*), 6) Vakıf başlığında: **Merhûm** (`وقف م` = *vakf-ı merhûm*, `plate_12`), 7) Kesir yanında: **Nîm / Tamâm**.
- **`ن` (noktasız çanak veya kapalı küçük daire `o`)**: 1) Tarihte: **Ramazân** (`رمضان`), 2) Tahrir şahıs altında: **Nîm çift** (`نیم چفت` - yarım çift sahibi), 3) Sayım özetinde: **Nefer / Neferen** (`نفراً`), 4) Yoklamada: **Nâ-mevcûd** (`ناموجود`).
- **`ب` ve `ک` (*Bennâk* Bölgesel Ayrımı!)**:
  - **Anadolu Tahrir Defterlerinde (Ö. L. Barkan geleneği):** `ب` = **Bennâk** (`بناک`), `ک` = **Kara / Caba** (topraksız) veya hububatta **Keyl / Kile** (`کیل`).
  - **Rumeli / Macar Tahrir Defterlerinde (Fekete 1955 s. 46):** `ک` (veya `بنک`) = **Bennâk**, tarih satırındaki tek `ب` ise **Receb** (`رجب`) ayıdır!
  - Ayrıca `ک`: Gümrükte **Gümrük** (`گمرک`), askerî kayıtta **Bölük** (`سر ک` = *ser-bölük*).
- **`ق`**: 1) Yerleşim başında: **Karye** (`قریه`), 2) Ağırlıkta: **Kıyye / Okka** (`قیه`), 3) Sayımda: **Kıt'a** (`قطعه`), 4) Muhasebe sonunda: **El-Bâkî** (`الباقی`) veya **Kıymet** (`قیمت`), 5) XVI. yy. Macar/Balkan cizye listesinde isim yanında: **50 akçe** (*hamsîn*; Fekete s. 79).
- **`ج` (noktasız `ح`)**: 1) Tahrirde isim altında: **Çift** (`چفت`) veya **Müzdevic** (`مزدوج`), 2) Askerî/vakıf başlığında: **Cemâ'at** (`جماعت`), 3) Tarihte: **Cemâziyelâhir**.
- **`خ` veya `ه`**: Tahrir özetinde **Hâne** (`خانه`); boş vergi sütununda `خ` = **Hâlî** (`خالی`).
- **`ط`**: 1) Tahılda/gümrükte: **Mahlût** (`مخلوط`), 2) Ağırlıkta: **Kantar** (`قنطار`), 3) Yeniçeride: **Oda** (`اوطه`).
- **`ع`**: **Aded** (`عدد`), **Osmanî** (`عثمانی`), veya `عه` = **Abdullah** (`عبدالله`). **`د`**: **Dirhem / Deste / Dâhil**. **`ذ`**: **Zirâ' / Zilhicce**. **`پ`**: **Pâre / Para**. **`..`**: **Akçe**.

### B. Bürokrasi Atıf Sıfatları (metindeki gönderme)
Siyakat metinlerinde bir kez yazılan şahıs, köy veya vakıf adı alt satırlarda rütbe sırasına göre şu zamirlerle anılır:
- **`مشارالیه`** (*müşârün-ileyh* — vezir/paşa), **`مومی‌الیه`** (*mûmâ-ileyh* — orta rütbeli memur), **`مزبور / مرقوم / مسطور / مذکور`** (*mezbûr / merkûm / mestûr / mezkûr* — sıradan mükellef, eşya, köy veya tarih).
- **Kural:** Diplomatik metinde kelimeyi olduğu gibi (`مزبور`) bırakın; anlam açıklamasında köşeli parantezle **`[= yukarıda geçen ...]`** şeklinde bağlayın, metinde yazmayan ismi asla doğrudan metne eklemeyin!

---

## 4. Siyakat Maliyesinin Farsça-Arapça İskelet Klişeleri ve Kadı Tasdiki

- **Gelir / Tahsilat:** `عن تحویل ...` (*an-tahvîl-i* — memuriyet/iltizam döneminden), `عن مال ...` (*an-mâl-ı*), `عن محصول ...` (*an-mahsûl-i*), `عن ید / بدست / بمعرفت ...` (*... eliyle / marifetiyle*), `در ذمت ...` (*der-zimmet-i* — zimmetinde kalan).
- **Gider / Mahsup:** `وضع من‌ذلک` (*vuzi'a min-zâlik* — bundan düşülen), `منها` (*minhâ*), `بجهت ...` (*be-cihet-i* — ücret/tahsisat için), `بهای ...` (*bahâ-i* — satın alma bedeli), `برای ...` (*berây-ı* — ... için), `برموجب ...` (*ber-mûceb-i* — ... gereğince).
- **Farsça Durum Fiilleri:** `آمد / نیامد` (*âmed / ne-âmed*), `رفت` (*reft*), `شد / شده / نشده` (*şüd / şüde / ne-şüde*), `شده فرموده / داده فرموده / نوشته فرموده` (*şüde / dâde / nüvişte fermûde* — "... olması/verilmesi/yazılması buyruldu"), `داده / ستاده` (*dâde / sitâde*), `رسید` (*resîd* — tam kapandı), `مقرر کرده` (*mukarrer kerde*).
- **Kadı Tasdik İbareleri (*İbâre-i Tasdîk* — Siyakat Değil, Ta'lîk Kırması!):** Defter sonundaki müfettiş kadı onayları Arapça ve *ta'lîk* kırmasıyla yazılır: `حرره العبد الفقیر ... القاضی بـ... المفتش` (Fekete s. 53).

---

## 5. Tek Varaklık BOA Maliye Evrakı: Tahvîl, İrsâliye, Hazine Tezkiresi ve Ruûs Şablonları (`--genre tezkire`)

Çok sütunlu defterlerden farklı olarak müstakil bir varak ortasına 2–6 satır halinde yazılan BOA tahvîl, irsâliye, mahsup makbuzu ve ruûs kayıtlarında şu düzenler görülür. Buradaki kalıplar okuma adayıdır. Her kelimeyi belgedeki çizgiyle ayrıca doğrulayın.

1. **Çift Kanatlı `تحویل` Başlığı ve İlk Kelime Tuzağı:**
   - Yalnız hazineye gelir/bakiye girişini bildiren evrak sağ üstte **`[عن] تحویل`** (*[an-] tahvîl-i*) başlığıyla açılır; `یـل` uzantısı orta tepede kırılıp bütün ilk satırın üstünü örten çift kanatlı uzun bir keşîde (`︶︿︶`) oluşturur.
   - **`تحویل` gövdesinin hemen altına sıkışan ilk ibareyi tek tahmine ve tek mali çerçeveye kilitlemeyin!** Bu dar alanda en sık şu iki kalıptan biri bulunur:
     - **`ع اقچه =` (`عن اقچهٔ ...`)**: Ör. `عن اقچهٔ جزیهٔ گبران ادرنه و توابعها`, `عن اقچهٔ مقاطعهٔ ...` veya vakıf, gümrük ve avârız/sefer gelirleri. İlk tamlayanda tek bir anlam çerçevesine saplanıp satırın geri kalanını ona uydurmayın; evkâf, mukâtaa ve vergi/zahire adaylarını paralel sınayın.
     - **`[Şahıs Adı + Unvan]`**: Ör. `احمد اغا محصل جزیهٔ گبران سلانیک`, `حسن اغا سرغلام باقی امین گمرک ...`.
2. **Satır Düzeni, Zincirleme Keşîde Üstü İstifler ve Satır Sonu İzâfet (`:`) Zinciri:**
   - **Geriye Dönen ve Zincirleme (*Basamaklı*) Keşîde Üstü İstifler:** Bir kelimenin son harfi (`ـی`, `ـف`, `ـن`, `ـب`, `ـک`) sola düz yatay çizgi halinde uzatılır; kâtip bu çizginin **üstüne geri dönerek** tamlamanın veya cümlenin devamını yazar. Çizginin üstündeki kelimeleri alttaki kelimenin parçası saymayın. Şahıs adının yatay keşîdesi üstünde her zaman unvan bulunmaz; iki kelimelik muhasebe zarfları (`عن تحویل`, `بر وجه ...`, `در ذمت`, `در باقی` vb.) da doğrudan keşîde üstüne yazılıp kendi son kuyruğunu sonraki ibarenin altına ikinci bir basamak olarak uzatabilir. Keşîde üstündeki istifi yalnız tek kelimelik unvan varsaymayın; birleşik `--rasm` sorgusuyla çok kelimeli mali zarfları da tarayın.
   - **Satır Sonu İzâfet (`:` / `=`) Kuralı:** Satır en sol uçta üst üste iki nokta (`:`) ile bitiyorsa bir sonraki satırın ilk kelimesi bu izâfetin tamlayanıdır. Hazine adından sonra merkez ve taşra hazinesi adaylarını birlikte sınayın.
   - **Boş *Bâriz* Durumu:** Metinde tutara gönderme yapıldığı halde alt boşlukta Divan veya Arap-Hint rakamı yoksa belge tutarı henüz işlenmemiş kalem sureti/müsveddesi olabilir; metne tahmini sayı eklemeyin.
3. **Mahsup ve Başmuhasebe Hazine Tezkiresi Şablonu:**
   - Taşrada yerinde sarf edilip hazinece hem gelir hem gider kaydedilen mahsup makbuzlarında standart kapanış:
     > `... تسلیم کرده و خزانهٔ عامره ایراد و مصرف عن محاسبهٔ اول تذکرهٔ خزانه نوشته برموجب امر شریف المؤرخ فی [Tarih] و حجت ظهریهٔ مولانا [Kadı Adı] قاضیٔ [Kaza] و درکنار قلم محاسبهٔ اول و با فرمان شریف`
4. **Teslîm Tezkiresi Şablonu** (çözümlü örnek: [Levha 14](06_solved_teslim_tezkiresi_1132.md)):
   > `تسلیم به [alan kişi + görevi] که پیش ازین ... و به خزینهٔ بیرونی وضع و تسلیم شده فرموده الواقع در سنه [yıl] برموجب ممهور تمسک [alan kişi] و با فرمان شریف`
   - `تسلیم` ardındaki küçük kanca alıcıyı gösteren `به` olabilir. `عن` ile birlikte sına, çünkü para veya eşyanın yönünü değiştirir.
   - **Birlikte gelen kelimeler:** `شده → فرموده`, `الواقع → در سنه`, `ممهور ↔ تمسک`, `با فرمان → شریف / عالی`. Biri okunup öteki okunmadıysa eşini görüntüde ara. `--review` bu çiftleri denetler. Görünmeyen eşi metne ekleme.
5. **Üstten Örten `سنه` Keşîdesi (`در سنه` vs `فی <gün> <ay> سنه`):**
   - XVII–XVIII. yy. tezkirelerinde tarih sonundaki **`سنه`** kelimesi çoğu kez sola düz yatay bir çizgi halinde çekilip sol uçta aşağı çengellenir ve Hicrî yıl sol uca yazılır.
   - Bu yatay `سنه` çizgisinin hemen altında iki küçük harf varsa **`در`** (gün/ay belirtilmeyen yıl kaydı) ile önünde `فی` bulunan **`<gün> <ay rumuzu>`** ihtimallerini birlikte kontrol edin.
6. **Ters Yazılmış Kenar ve Köşe Şerhleri:**
   - Tek varaklık evrakın kenar ve köşelerindeki imza/şerhler sayfaya yan veya baş aşağı atılmış olabilir. Kesiti okumadan önce döndürün (`--rotate`) ve 2. bölümdeki kontrol işaretleri tablosundaki adaylarla karşılaştırın.
7. **Vakıf Cihet ve Ruûs Kayıt Şablonları:**
   - `قید شده — مجدداً از آن سبب که برای توجیه ... با عرض ... و رؤوس همایون` (*Kayd şüde: müceddeden ez-ân sebeb ki...*, Yazır 1983 s. 156).
   - `برات جدید ستاده به نام ... بر وجه مشروطه آمد با عرض ...` (*Berât-ı cedîd sitâde be-nâm-ı...*, Yazır 1983 s. 157).
