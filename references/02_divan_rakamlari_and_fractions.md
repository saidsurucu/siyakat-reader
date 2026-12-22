# Divan (Siyakat) Rakamları (*Erkâm-ı Divâniyye*), Yüzyıl Evrimi, Unicode Eşlemesi ve Kesirler

*(Kaynak Sentezi: Halil Sahillioğlu TDV İA, Lajos Fekete 1955 s. 31–42, Mahmud Bedreddin Yazır 1941 s. 69–72, İsmail Otar 1991 & Risâle-i Felekiyye, Said Öztürk 1996, Anshuman Pandey Unicode L2/17-348)*

Soruya göre aşağıdaki cetvellerden seçim yapın.
- [plate_07_otar_ve_unicode_divan_rakamlari_yuzyillar.png](../resources/plates/plate_07_otar_ve_unicode_divan_rakamlari_yuzyillar.png) (XIV–XIX. yy. karşılaştırmalı tablo ve Unicode `U+1ED00` blok şeması)
- [plate_08_ozturk_1_100_siyakat_rakamlari.png](../resources/plates/plate_08_ozturk_1_100_siyakat_rakamlari.png) (**`1–99` arası** el yazısı varyant matrisi; `100+` basamakları için `plate_09`'a bakın!)
- [plate_09_yuzler_binler_milyonlar_ve_kesirler.png](../resources/plates/plate_09_yuzler_binler_milyonlar_ve_kesirler.png) (`100`–Milyonlar, buçuklu sayılar ve 96 tabanlı kesirler)
- [plate_11_yazir_1941_siyakat_rakamlari_ve_yanlis_dogru.png](../resources/plates/plate_11_yazir_1941_siyakat_rakamlari_ve_yanlis_dogru.png) (Vakıf Kayıtlar Arşivi `1–10.000` orijinal siyakat rakamları cetveli — Yazır 1941 s. 70)

Hesaplama ve doğrulama için: `python3 scripts/siyakat_math_audit.py encode <sayı>` / `decode <siyakat>` / `audit '<json>'`.

---

Kodlama ve çözme için [Unicode Standardı, Bölüm 22](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-22/), [resmî kod çizelgesi](https://www.unicode.org/charts/PDF/U1ED00.pdf) ve [Pandey’in örnekleri, s. 10–13](https://www.unicode.org/L2/L2017/17348r-ottoman-siyaq.pdf) kullanılabilir. [TDV, Divan Rakamları](https://islamansiklopedisi.org.tr/divan-rakamlari) geleneksel sayı yazımını açıklar.

- `encode` olası bir Unicode dizisi verir. Belgede görülen varyantı koruyun. `decode` tek sayıyı Unicode mantıksal sırasıyla alır. Ekran yönü nedeniyle diziyi ters çevirmeyin. Desteklenmeyen bir diziyi parçalarına bakarak değerlendirin.
- `encode` sıfır ve doğrudan gösteremediği kesirler için `unicode_complete: false`, `unicode_ottoman_siyaq: null` döndürür. Hesapta her zaman `exact_fraction` alanını kullanın. Harf biçimli tüm tarihî varyantlar ve kesir birleşimleri desteklenmez.
- `units 1 kise` örneği 50.000 akçeyi, `units 1 kise-500` ise 500 guruşu esas alır. `--rate` guruş başına akçeyi, hasenede ise hasene başına akçeyi belirler. Varsayılan kur 120 akçedir. Guruş için 40 para varsayılır. [Kese karşılıkları döneme ve para türüne göre değişir](https://islamansiklopedisi.org.tr/kese).

## 1. Yapısal Mantık ve Sözdizimi Kuralları

Divan rakamları konumsal (sıfırlı Hint-Arap rakamı) **değildir**; Arapça sayı isimlerinin (`vâhid, isnân, selâse, erba'a, hamse, sitte, seb'a, semâniye, tis'a, aşere, işrîn... mie, elf`) noktasız siyakat harfleriyle kısaltılıp tek bir grafik kütle halinde dondurulmuş şekilleridir. **Sistemde sıfır (`0`) sembolü yoktur!**

### Okuma Yönü ve İki Altın İstisna
1. **Büyükten Küçüğe Genel Sıra:** Sağdan sola doğru `[Milyon / Yük (100.000)] -> [Binler / Onbinler] -> [Yüzler] -> [Birler + Onlar]` sırasıyla yazılır.
2. **İSTİSNA 1 (`11–99` Arası Bileşik Sayılar):** Arapça sayı okunuşuna (*ehad aşer*, *erba'a ve işrîn*) uyularak **ÖNCE BİRLER (sağda veya `10`'un altında), SONRA ONLAR (solda/üstte)** yazılır!
   - `11, 12, 13`: `1, 2, 3` işaretleri `10` (*aşere*) işaretinin **altına** veya sağ altına konur (Fekete s. 35).
   - `14–19` ve `21–99`: `2–9` arası birler basamağının sonundaki dikey *elif* uzantısı düşebilir (*Alternate Number Two..Nine*, `U+1ED2F–1ED36`; `1` için *alternate* yoktur, doğrudan `U+1ED01` kullanılır!), sağdan doğrudan onlar işaretine bitişir. `6` (*sitte*) bazen onlar işaretinin altına yatık eğik çizgi (`/`) olarak atılır (`16, 26, 66`; Fekete s. 36).
3. **İSTİSNA 2 (`11.000–99.000` Arası Onbinler):** Aynı Arapça kural gereği **ÖNCE BİNLER (`1–9` birler gövdesi), SONRA ONBİNLER (`10.000–90.000`)** yazılır! (Ör. `28.000` = sağda `8` [`U+1ED35`], ona bitişik solda `20.000` [`U+1ED26`].)
4. **`100.000` (*Mie Elf / Yük*) vs `1.000.000` (*Elf Merreten Elf*):**
   - `100.000`–`999.999` aralığı **çarpımsal `mie elf`** (`100` [`U+1ED13`] + `1.000` [`U+1ED1C`]) kalıbıyla, bileşik biçimlerle (ör. 110.000 için `100` ve `10.000`) veya Osmanlı defter usulünde **`yük` (`100.000` akçe)** hanesi ayrılarak yazılır.
   - `U+1ED2E` (*OTTOMAN SIYAQ MARRATAN* — `مرتین / مره`) çarpanı **milyonlar ve üst basamaklar** (*elf merreten elf* = `1.000 × 1.000` = `U+1ED1C + U+1ED2E + U+1ED1C`) için kullanılır. Bir milyon ayrıca `10 × 100.000` olarak `1ED0A + 1ED2E + 1ED13 + 1ED1C` dizisiyle yazılabilir.

---

## 2. Doğrulanmış Unicode Ottoman Siyaq (`U+1ED00–U+1ED4F`) Kod Tablosu

| Kod Aralığı | Unicode Resmi Tanımı | Sayısal Değer / Kullanım |
|---|---|---|
| `U+1ED01` – `U+1ED09` | `OTTOMAN SIYAQ NUMBER ONE..NINE` | Müstakil birler `1–9` (Bileşik `11, 21..91` ve `11.000` içinde `1` daima `U+1ED01` ile kodlanır; `Alternate One` yoktur!) |
| `U+1ED0A` – `U+1ED12` | `OTTOMAN SIYAQ NUMBER TEN..NINETY` | Onlar `10, 20, 30, 40, 50, 60, 70, 80, 90` |
| `U+1ED13` – `U+1ED1B` | `OTTOMAN SIYAQ NUMBER ONE HUNDRED..NINE HUNDRED` | Yüzler `100, 200..900` (`800` = `U+1ED1A`) |
| `U+1ED1C` – `U+1ED24` | `OTTOMAN SIYAQ NUMBER ONE THOUSAND..NINE THOUSAND` | Binler `1.000, 2.000..9.000` |
| `U+1ED25` – `U+1ED2D` | `OTTOMAN SIYAQ NUMBER TEN THOUSAND..NINETY THOUSAND` | Onbinler `10.000, 20.000..90.000` |
| `U+1ED2E` | `OTTOMAN SIYAQ MARRATAN` | Milyon çarpanı (`1.000 × 1.000` = `1ED1C + 1ED2E + 1ED1C`) |
| `U+1ED2F` – `U+1ED36` | `OTTOMAN SIYAQ ALTERNATE NUMBER TWO..NINE` | Bileşik sayılardaki (`12–99`, `12.000–99.000`) kuyruksuz `2–9` şekilleri (`U+1ED2F` = **2**, `U+1ED36` = **9**) |
| `U+1ED37` | `OTTOMAN SIYAQ ALTERNATE NUMBER TEN` | Alternatif `10` şekli |
| `U+1ED38`, `U+1ED39` | `OTTOMAN SIYAQ ALTERNATE NUMBER FOUR/SIX HUNDRED` | Alternatif `400` ve `600` şekilleri |
| `U+1ED3A` | `OTTOMAN SIYAQ ALTERNATE NUMBER TWO THOUSAND` | Alternatif **`2.000`** (*elfeyn*) şekli (`800` değildir!) |
| `U+1ED3B` | `OTTOMAN SIYAQ ALTERNATE NUMBER TEN THOUSAND` | Alternatif `10.000` şekli |
| `U+1ED3C`, `U+1ED3D` | `OTTOMAN SIYAQ FRACTION ONE HALF / ONE SIXTH` | `1/2` (*nısf / buçuk*) ve `1/6` (*südüs*) kesirleri |

---

## 3. Yüzyıllara Göre Paleografik Evrim (XIV–XIX. Yüzyıl)

Belgenin tarihine ilişkin ipuçlarını `plate_07` ile, el yazısı biçimlerini `plate_08` ile karşılaştırın. Aşağıdaki eğilimlerden tek başına kesin tarih çıkarmayın.
1. **XIV–XV. Yüzyıl (İlhanlı *Risâle-i Felekiyye* & Erken Osmanlı Tahrirleri — ör. H. 894 Sofya Cizyesi, `plate_13`):** Harf kökleri henüz tam aşınmamıştır; `mie` (`100`), `elf` (`1.000`) ve birler sonundaki dikey *elif* uzantıları daha açık ve okunaklıdır.
2. **XVI. Yüzyıl (Klasik Kanûnî Dönemi Tahrir ve Rûznâmçe Üslubu):** Rakamlar kompakt ve köşeli standart formuna kavuşur; tahrifat kilidi olarak bitiş noktası (`.`) ve `هیچ` (*hîç*) düzenli kullanılır.
3. **XVII–XVIII. Yüzyıl (İşlek Başmuhâsebe / Cizye / Evkâf Kırması):** Sürat nedeniyle dişler düzleşir; `60` (*sittîn*) ile `80` (*semânîn*) ve `7` ile `9` birbirine çok yaklaşır. Yekûn sağlaması olmadan tek başına gözle okuma risklidir!
4. **Çift rakamlı kayıtlar.** Siyakat rakamının altında veya üstünde Arap-Hint rakamlarıyla bir sayı görülebilir. Önce iki sayıyı bağımsız okuyun. Hizayı, mürekkebi ve varsa tashih şerhini kontrol edin. Farklı değerleri ayrı ayrı raporlayın.
5. **Çizgiye değen yıl rakamı.** Yıl rakamının başı üstteki uzun çizgiyle birleşiyorsa çizginin sağdaki sahibini izleyin. `plate_14` hücre 4.11'de `٢` sanılan rakam `١`'dir. Üstündeki çizgi `استانبول` kelimesinin `ل` harfidir. Sahibi bulunamıyorsa adayları eşit ağırlıkla raporlayın.
6. **Geç dönem.** Usûl-i muzaafa ve başka yazı türlerine geçiş sırasında bir arada kullanılan sistemler bulunabilir.

---

## 4. Tahrifat Kilitleri ve Rakam + Birim Bitişmeleri

1. **Tahrifat Kilitleri:**
   - **Klasik Dönem:** Rakam sol sonundaki tek nokta (`.`) ve noktasız `هیچ` (*hîç* — "küsur yok / bitti").
   - **Geç Dönem (XVIII–XIX. yy.):** Rakam veya yazı sonundaki `فقط` (*fakat*) ve `یالکز` (*yalnız ... guruştur / fakat*) ibareleri.
2. **Rakamla Bitişen Birim İşaretleri:**
   - **`..` (Sol altta yan yana iki nokta):** `اقچه` (*akçe*).
   - **`ق` (Rakamın hemen üstünde/sağında):** Emtia/erzak bağlamında `قیه` (*kıyye / okka* = 400 dirhem); eşya sayımında `قطعه` (*kıt'a*). XVI. yy. Macar/Balkan cizye şahıs listelerinde isim yanındaki *ta'lîk* benzeri tek `ق`, **50 akçe** (*hamsîn*) işareti de olabilir (Fekete s. 79).
   - **`ک` (Hububat satırında rakam üstünde/önünde):** `کیل / کیله` (*keyl / kile*).

---

## 5. Kesir Sistemi (Buçuk ve 96 Paydalı *İlm-i Siyâkat* Kesirleri)

1. **`1/2` (*Nısf / Buçuk* — `U+1ED3C`):** Farsça *nîm* (`نیم`) kelimesinin son `م` harfinden türeyen sağa yatık `٩` veya `<` işaretidir. Çoğunlukla tam sayının **en küçük basamağının ALTINA** konur (`plate_09` s. 46).
2. **Kesirler (tam sayının altına bakın — `plate_09` s. 47–48):**
   - `nısf` = `1/2` (`48/96`), `sülüs` = `1/3` (`32/96`), `sülüsân` = `2/3` (`64/96`), `rub'` = `1/4` (`24/96`), `südüs` = `1/6` (`16/96`), `sümün` = `1/8` (`12/96`), `tüs'` = `1/9`, `öşr` = `1/10`, `kırat / tassûc` = `1/24` (`4/96`), `habbe / şa'îre` = `1/96`.
   - `1/9` ve `1/10` tam sayılı bir payla 96 paydasına çevrilemez. `units fractions` listesindeki örnekleri belgeye göre değerlendirin.
   - `siyakat_math_audit.py` hem `"28560+1/2"` hem de `"33+32/96"` gibi kesirli ifadeleri tam rasyonel (`Fraction`) hassasiyetle denetler.

---

## 6. En Sık Karıştırılan İkiz Rakam Tuzakları (`audit` Farkı Çıkınca İlk Bakılacaklar!)

- **`60` (*sittîn*) ↔ `80` (*semânîn*) [Δ = 20]**, **`600` ↔ `800` [Δ = 200]**, **`6.000` ↔ `8.000` [Δ = 2.000]:** `60` düz yatay *sin* çizgisiyle başlar; `80` başta aşağı sarkan küçük *se+mîm* kancasına sahiptir (Fekete s. 36; `plate_08` s. 36–37).
- **`7` (*seb'a*) ↔ `9` (*tis'a*) [Δ = 2]** ve **`70` ↔ `90` [Δ = 20]**: Diş sayısı aşınmasında karışır.
- **`4` (*erba'a*) ↔ `6` (*sitte*) [Δ = 2]**: Bileşik sayılarda (`14↔16`, `24↔26`, `34↔36`) sağ alt birler ekinde karışır.
- **`20` (*işrîn*) ↔ `30` (*selâsîn*) [Δ = 10]**, **`100` (*mie*) ↔ `200` (*mieteyn*) [Δ = 100]**, **`1.000` (*elf*) ↔ `2.000` (*elfeyn*) [Δ = 1.000]**.
