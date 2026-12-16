# Defter Türlerine Göre Siyakat Sayfa Mimarisi, Merdiven Yöntemi ve Muhasebe Denklemleri

*(Kaynak Sentezi: Elitaş-Güvemli vd. 2008 [Merdiven Yöntemi], Lajos Fekete 1955 s. 75–114, Ö. L. Barkan [Kanunnâmeler], Sakine Akcan Ekici 2025, İsmail Otar [Risâle-i Felekiyye])*

Belge türüne uygun çözümlü örneği seçin.
- [plate_10_cozumlu_arsiv_belgesi_ornekleri.png](../resources/plates/plate_10_cozumlu_arsiv_belgesi_ornekleri.png) (BOA arşiv belge çözümleri)
- [plate_12_yazir_siyakat_kayit_ornekleri_ve_okunuslari.png](../resources/plates/plate_12_yazir_siyakat_kayit_ornekleri_ve_okunuslari.png) (Vakıf tevliyet, cihet ve muhasebe siyakat kayıtları + tam okunuşları)
- [plate_13_merdiven_cizye_ve_evkaf_cozumlu_ornekler.png](../resources/plates/plate_13_merdiven_cizye_ve_evkaf_cozumlu_ornekler.png) (**Sofya Cizyesi H. 894** ve **Kemankeş Ahmed Ağa Vakfı H. 1132** orijinal siyakat + Merdiven transkripsiyonları)

---

## 1. Merdiven Yöntemi (*Merdibân-ı Pâye*) — Rûznâmçe, Başmuhâsebe ve İcmâl

Abbasî-İlhanlı geleneğinden alınıp Osmanlı maliyesinde 1879'a kadar 500 yıl kullanılan devlet muhasebesi kayıt tekniğidir.

1. **Madde Ayırıcı Uzun Keşîde (*Medd*):** Her muhasebe maddesinin ilk kelimesinin (`محاسبهٔ`, `الایراد`, `المصارف`, `عن المحصولات`, `وضع من‌ذلک`, `عن تحویل`, `بجهت`) son harfi sayfa boyunca düz yatay çizgi halinde çekilir; kâtip adını veya yevmiye bağlantı sıra numarasını bu çizginin üstüne yazar (`plate_13` hücre 2, 5, 6).
2. **Yukarıdan Aşağıya Merdiven Denklemi (Toplam Tepededir!):**
   - Modern muhasebenin tersine **ANA TUTAR (*Asl-ı Mâl / Cem'an / El-Mukarrer*) EN ÜSTTE** yer alır; onu oluşturan alt kalemler aşağıya doğru kademeli (*merdiven basamağı*) dizilir:
     $$\text{Ana Tutar (Üstte)} = \sum \text{Alt Basamak Kalemleri}$$
   - Masraf / Hazine teslimatı düşümü varsa (`منها` veya `وضع من‌ذلک`):
     $$\text{Asl-ı Mâl} - \text{Vuzi'a min-zâlik / Minhâ} = \text{El-Bâkî}$$
   - Çok kademeli düşümlerde birinci düşüm `منها` (*minhâ*), ikincisi `بعده` (*ba'dehû*), kalan `باقی بعده` (*bâkî ba'dehû*) adını alır.
3. **Sikke Dökümü ve *Terkîn* Kuralı (`"include": false`):** Ana tutarın hemen altında paranın hangi sikke cinslerinden (*hasene, esedî guruş, pâre, sağ akçe*) oluştuğunu gösteren döküm veya üstünde `ترکین / مکرر / خارج یکون` yazan satırlar **ikinci kez toplama katılmaz** (`siyakat_math_audit.py audit` içinde `"include": false` işaretleyin).
4. **Kur Farkı (*Tefâvüt-i Hasene*):** Hazine tahsilat kuru ile tediye kuru arasındaki farkı *tefâvüt-i hasene / kesr-i mîzân* kalemiyle kaydeder; farkın kaynağını belge üzerinden sınayın.

---

## 2. Tapu Tahrir (*Mufassal / İcmâl*), Çift-Hâne Oranları ve Bölgesel Kile Uyarısı

1. **Mufassal Köy (*Karye*) Akışı:** `قریهٔ [Köy] تابع [Nahiye]` -> Tımar/Zeâmet/Hâss başlığı -> Yatay mükellef sıraları -> `حاصل` (*Hâsıl*) vergi kalemleri -> En altta `یکون` (*Yekûn*).
2. **Yalnız kapsamı bu iki gruptan oluşan kayıtlarda nefer denetimi (`tahrir_nefer_check`)**
   $$\text{Nefer} = \text{Hâne (Evli)} + \text{Mücerred (Bekâr)}$$
   *(Bîve [dul kadın] ve muâf [imam, kenez, sipâhizâde] kayıtlarının nefer toplamına dahil edilip edilmediğini kontrol edin.)*
3. **Klasik XVI. Yüzyıl Anadolu *Çift-Hâne* Baz Vergi Oranları (ve Kanunnâme Şartı!):**
   - Klasik orta Anadolu sancaklarında sık görülen baz oranlar: *Tam çift* = `22–50` akçe (sancağa göre `22, 33, 36, 42, 50`), *nîm çift* = tam çiftin yarısı (`11–25` akçe), *ekinlü bennâk* = `12` (veya `18`) akçe, *caba/kara bennâk* = `9` (veya `6–12`) akçe, *mücerred* = `6` akçe (bazı sancaklarda muaf), *gayrimüslim ispencesi* = `25` akçe, *bîve* = `6` akçe.
   - **ZORUNLU UYARI:** Bu oranlar imparatorluk genelinde sabit değildir! Defterin başındaki **Sancak Kanunnâmesi** okunmadan oran ezbere çarpılmaz; daima belgedeki `فی` birim fiyatını veya `حاصل` satırındaki yazılı tutarı esas alın.
4. **Aynî Öşür ve Bölgesel *Kile* Tuzağı:**
   - Hububat kalemleri (`حنطه` buğday, `مخلوط / ط` mahlût, `شعیر` arpa) çoğu kez **`[Ürün] -> کیل (miktar) -> قیمت (akçe tutarı)`** şeklinde yazılır. **`یکون` hesabına yalnız `قیمت` (akçe) değerleri girer; `کیل` miktarlarını akçe toplamına karıştırmayın!**
   - **Bölgesel Kile Uyarısı:** Yalnızca *kile-i İstanbul* `20 okka` (~`25,656 kg` buğday) ağırlığındadır; Bursa, Konya, Amid/Diyarbekir, Erzurum kileleri ve Mısır *irdeb*i farklı ağırlıktadır!

---

## 3. Cizye Defterleri: 1691 Öncesi *Hâne* vs 1691 (*1102 H.*) Sonrası *Evrâk* Sistemi

Cizye belgelerinde önce belgenin **H. 1102 / M. 1691 Cizye Reformu** öncesi mi sonrası mı olduğunu belirleyin:

1. **1691 Öncesi Klasik *Hâne & Bîve* Cizyesi (`type: "cizye_hane"` — Örnek: `plate_13` Sofya Cizyesi, H. 894):**
   - Bu örnekte cizye **`خانه` (*hâne*)** ve **`بیوه` (*bîve* - dul hane)** birimleri üzerinden hesaplanır; buna `رسم کتابت / حساب / غلامیه` harçları eklenerek `جمعاً مع رسوم` (*cem'an ma'a rüsûm*) bulunur, altından `وضع من‌ذلک` ile `تسلیم خزانهٔ عامره` ve yerel `وظیفه` ödemeleri düşülür (`plate_13` hücre 1–3).
2. **1691 (H. 1102) Sonrası *Şer'î 3 Kademeli Nefer & Evrâk* Sistemi (`type: "cizye"`):**
   - Köprülüzâde Fâzıl Mustafa Paşa reformuyla hâne usulü kaldırılıp yetişkin erkek (**nefer**) başına mühürlü cizye kâğıdı (**`اوراق`**) sistemine geçilmiştir.
   - **Tarifeyi belgeden okuyun.** `اعلی / اوسط / ادنی` için 4/2/1 sık görülen bir orandır. [TDV’nin cizye tablosunda](https://islamansiklopedisi.org.tr/cizye) 1108 (1696) tarifesi 10, 5 ve 2,25’tir. Aşağıdaki ikinci denklemi yalnız oran 4/2/1 olduğunda kullanın. Diğer durumlarda her sınıfı kendi tarifesiyle çarpın.
     $$\text{Toplam Evrâk (Nefer)} = N_{\text{âlâ}} + N_{\text{evsat}} + N_{\text{ednâ}}$$
     $$\text{Yekûn Cizye} = (N_{\text{âlâ}} \times 4R) + (N_{\text{evsat}} \times 2R) + (N_{\text{ednâ}} \times R) + \text{Maîşet/Kalemiyye}$$
   - **İstisnalar:** `معاف` (*pîr / معلول / اعمی* — yaşlı, sakat, âmâ) olanlar evrâk toplamına girmez; `بر وجه مقطوع` (*maktû'*) cemaatlerde ise kademe çarpımı değil sabit götürü tutar uygulanır.

---

## 4. Evkâf (Vakıf) Muhasebe Defterleri (`plate_13` Kemankeş Ahmed Ağa Vakfı, H. 1132)

Vakıf muhasebe (*muhâsebe-i mahsûlât ve ihrâcât-ı evkâf*) defterleri Merdiven yönteminin en saf örneğidir (`plate_13` hücre 4–6):
1. **`اصل مال` (*Asl-ı Mâl*):** Geçmiş yıl devri (`عن بقیهٔ محاسبهٔ سنهٔ ماضیه`) + cari yıl gelirleri (`عن المحصولات`):
   - **Kira ve Mukâtaa Gelirleri:** `اجارات خانه‌ها و دکاکین` (*icâre-i vâhide*), `اجارتین` (peşin `معجله` + yıllık küçük `اجارهٔ مؤجله`), `مقاطعهٔ زمین` (vakıf arsası üst hakkı kirası).
   - **Para Vakfı Gelirleri:** `عن مرابحه / استرباح / ربح` (genellikle yıllık %10–15: *onu on bir / onu on bir buçuk*).
   - Tahsil edilen kısım `مقبوض` (*makbûz*), kiracı/mütevelli zimmetinde kalan kısım `باقی در ذمم` olarak ayrılabilir (`Asl-ı Mâl = Makbûz + Bâkî`).
2. **`وضع من‌ذلک / الاخراجات` (*Düşülen Vakıf Giderleri*):**
   - `الوظائف` (*El-Vazâif*): Vakıf görevlilerinin (*mürtezika*: imam, hatip, müezzin, muallim, kayyım, ferrâş, mütevelli, câbî) günlük yevmiyeleri (`فی یوم`) × yıl gün sayısı (`354` veya `360` gün -> `فی سنه`).
   - `عن المرمات` (*El-Meremmât*): Camii, çeşme, su yolu, dükkân tamir ve aydınlatma (`شمع‌بها / روغن زیت`) giderleri.
3. **`الباقی / زوائد` (*El-Bâkî / Zevâid*):** Gelirden gider düşüldükten sonra kalan vakıf fazlası (`در ذمت متولی` veya Haremeyn/hazineye irsâliye).

---

**Levha 13’te denetim örneği.** Beşinci paneldeki basılı transkripsiyonda (`--box "34,65,66,73"`, tam levha) asl-ı mâl 44.137, makbûz 30.087, bâkî 7.050 olarak görünüyor. Bu iki kalemin bütünü oluşturduğu varsayımıyla toplam 37.137 ve fark +7.000 çıkar. Kapsamı, devri ve asıl belgedeki rakamları incelemeden farkı kâtibe veya yayına yüklemeyin. Yazılı tutarı koruyun.

## 5. Avârız-ı Divâniyye ve Sefer Vergisi Defterleri (`type: "avariz"`)

- **`عوارض‌خانه` (*Avârızhânesi*) ≠ Demografik Hâne!** Avârız, *bedel-i nüzül*, *sürsat*, *iştirâ* ve XVIII. yy. *imdâd-ı seferiyye / hazariyye* defterlerinde vergi birimi gerçek ev değil, mükelleflerin ödeme gücüne göre yöre ve döneme göre değişen sayıda gerçek hânenin birleştirilmesiyle oluşturulan itibari **`avârızhânesi`** birimidir (`2 + 1/2` veya `1/4` gibi kesirli yazılabilir!):
  $$\text{Toplam Vergi} = \left(\sum \text{Mahalle/Karye Avârızhâneleri}\right) \times \text{Hâne Başı Vergi Haddi}$$
- Demografik nüfus tahmini yaparken `avârızhânesi` sayısını asla doğrudan `× 5` ile çarpıp gerçek hâne gibi sunmayın!

---

## 6. Mukâtaa, Malikâne (1695+), Eshâm (1775+), Gümrük ve Timar Rûznâmçe

- **Mukâtaa -> Malikâne -> Eshâm Evrimi:** Klasik `التزام / امانت` mukâtaalarında 1–3 yıllık `تحویل` (*tahvîl*) bedeli izlenir; **1695** sonrasında kayd-ı hayat şartıyla **`مالکانه`** usulüne (peşin **`معجله`** + yıllık sabit **`مال مقاطعه`** + **`قلمیه`**; feragat = `قصر ید`, ölümle hazineye dönüş = `محلول`), **1775** sonrasında ise mukâtaa gelirinin **`سهم` (*eshâm*)** dilimlerine bölünüp satılmasına geçilmiştir.
- **Gümrük ve İhtisâb Defterleri:** `[Gemi/Tüccar gelişi: آمد عن ...] -> [Emtia cinsi + قنطار/قیه/قطعه/ذراع miktarı] -> [فی tarife × miktar = رسم گمرک / آمدیه / رفتیه / مصدریه]` düzenini izler.
- **Tımar rûznâmçesi.** Tezkeresiz tevcih sınırını eyalet ve dönem üzerinden inceleyin. Örneğin 5.999 veya 4.999 akçeyi gerekçesiz yuvarlamayın (Fekete s. 104).

## 7. Hesap denetimi için girdi örnekleri

`python3 scripts/siyakat_math_audit.py audit @/tam/yol/hesap.json` ile bir JSON nesnesi verin. Doğrudan komut satırından veya standart girdiden de alır. Her örnek bağımsızdır ve sayılar temsîlidir.

- Binlik ayırıcı kullanmayın. `1.000` ondalık olarak **1** demektir. Bin için `1000`, kesir için `"2+1/2"` veya `"32/96"` kullanın. Önce birimleri eşitleyin. Araç miktardan birim tespiti yapmaz.
- `stated` ve `stated_total` belgede yazılı satır tutarı ve yekûndur. Yazılı değer yoksa alanı atlayın. Tutarı belirsiz ve hesaba dahil bir satırda yeterli veri yoksa kısmi hesabı ayırın. `"include": false` kalemi ve alt kalemlerini dışarıda bırakır.
- `delta_exact` yazılı değer eksi hesaplanan değerdir. `all_passed` yalnız yapılan karşılaştırmaları kapsar. `assumptions` ve `line_inferred` kayıtlarını ayrıca bildirin. Çıkış kodu 0 uyum, 1 fark veya karşılaştırma yokluğu, 2 geçersiz girdi anlamına gelir.

**Merdiven, evkâf, mukâtaa ve tahrir** için düz liste veya iç içe basamaklar kullanın. `deductions_minha` toplamdan bir kez düşülür. Alt kalem tutarı eksikse `qty` ve `rate` üzerinden çıkarılabilir.

```json
{"type":"tahrir","hane":8,"mucerred":2,"stated_nefer":10,"items":[{"qty":4,"rate":15,"stated":60},{"stated":40},{"label":"Mükerrer","stated":40,"include":false}],"stated_total":100,"deductions_minha":[3,7],"stated_baki":90}
```

```json
{"type":"evkaf","root":{"stated":90,"children":[{"stated":60,"children":[{"stated":20},{"stated":40}]},{"stated":30}]},"deductions_minha":15,"stated_baki":75}
```

**Mevâcib** için `yevmi_list` yerine `"groups":[{"nefer":2,"rate":5}]` de kullanılabilir. `days_per_quarter` belgedeki ödeme usulünü belirtir ve önceliklidir. Verilmezse adlandırılan kısttan başlayarak `quarters` adet ardışık kıstın hesabî günleri kullanılır. `leap: true` ile lezez bir gün uzar. Kıst ve gün bilgisi yoksa araç 88,5 gün varsayar.

```json
{"type":"mevacib","kist":"masar","quarters":1,"days_per_quarter":"88,5","neferen":2,"yevmi_list":[4,6],"stated_yevmi_total":10,"stated_mevacib_total":885}
```

**Cizye** için yalnız mevcut sınıfları girin. Atlanan sınıfın sayısı sıfır kabul edilir. Tarife biliniyorsa her sınıfı ayrı yazın. Belge 4/2/1 oranını destekliyorsa `"assume_421":true` ve `"rate_ala"` ile eksik tarifeleri türetebilirsiniz. `maiset`, `kalemiyye` ve `gulamiyye_or_harci` toplam ek tutarlardır.

```json
{"type":"cizye","evrak":{"ala":2,"evsat":3,"edna":4},"rates":{"ala":10,"evsat":5,"edna":"2,25"},"stated_nefer":9,"stated_total":44}
```

```json
{"type":"cizye_hane","hane":10,"rate":20,"bive":2,"bive_rate":5,"gulamiyye_or_harci":1,"stated_total":211}
```

**Avârız** için kesirli vergi birimlerini ayrı ayrı koruyun.

```json
{"type":"avariz","communities":[{"avarizhane":"1+1/2"},{"avarizhane":"1/4"}],"stated_avarizhanesi":"7/4","rate":40,"stated_total":70}
```
