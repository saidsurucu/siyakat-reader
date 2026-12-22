# Alternatif okumaları sınama

Bu yöntemi kelime sınırı, harf, ek veya terim belirsiz kaldığında kullan. Açık satırlarda doğrudan okumayı sürdür.

## 1. Sözlüğü açmadan önce

- Ham kesitte sağdan sola ilerle. Uzun yatay çizgilerin başlangıç ve bitişini, çizgi üstüne geri dönen kalemi, dik çizgileri ve kapalı gözleri izle. Çizgi yukarıdan veya aşağıdan geliyorsa komşu satırı da aç.
- Belirsiz bölümü iki yanındaki okunabilen parçalarla sınırla. Ayrı görünen kısa parçayı önce bağımsız, sonra önceki gövdenin sonu olarak dene. Aynı kâtibin açık örnekleriyle karşılaştır. Bir kelime satır sonunda bölünmüş olabilir.
- Farklı okumalara yol açan çizgiyi belirle. Örneğin tek bir diş, birleşen iki harfin sınırı olabilir. Yalnız görüntüde karşılığı olan iskeletleri dene. Görülmeyen bir bölüm için ayrı bir `[?]` bırak.

## 2. Kelime sınırlarını ve ekleri dene

```bash
python3 scripts/siyakat_lexicon.py --scan "دفترخانه" --scan "دفتر خانه" --strict
python3 scripts/siyakat_lexicon.py --scan "چوقه دار" --scan "چوقه در" --prefer-genre ehli_hiref --prefer-genre units
python3 scripts/siyakat_lexicon.py --rasm "مزعه‌ها" --prefer-genre tahrir
```

- Her `--scan` aynı kesit için ayrı bir öneridir. Boşlukları **olası** sınırların bulunduğu yerlere koy. Araç, parçaları tek tek ve iki ya da üç komşu parçayı bir arada araştırır. `[?]` üzerinden birleştirme yapmaz. Dört veya daha çok parçalı bir kalıp için tamamını `--rasm` ile de ara.
- `spans` içinde `start` ve `end` sağdan başlayan, 1 tabanlı ve iki ucu dahil parça sırasıdır. Her aralık en çok üç aday gösterir. `count` daha fazlaysa veya birden çok anlamı denetlemek gerekiyorsa o aralığı `--rasm` ile aç. Örtüşen aralıklar alternatif okumalardır.
- `splits` tek parçanın iki ayrı madde olabileceği yerleri gösterir. Her iki tarafın da en az üç harfli, bağımsız ve noktasız iskeleti tam eşleşen bir karşılığı gerekir. `cut` normalleştirilmiş iskeletteki harf sayısıdır. `alternatives` aynı iskeletle yazılabilen diğer biçimleri gösterir. Kısa edat, ek ve rumuzları ayrıca elle ayırıp sına.
- `matched_form` eşleşen biçimdir. `entry_ottoman` ve `entry_latin` varsa sözlük maddesinin tamamına aittir. Örneğin yalnız `دار` eşleşmişse `مهمان دار` ifadesinin tamamını metne taşıma.
- `--strict` noktasız iskeleti ve bilinen ekleri sınar. Sonuç çıkmazsa aynı aramayı bu seçenek olmadan tekrarla. `loose` benzer harfleri de eşler. `near_edit_distance_1` tüm biçimde, `stemmed_near` ise tanınan ek ayrıldıktan sonra kökte bir harflik farkı kabul eder. İkinci durumda iki iskelet de en az dört harfli olmalıdır. Birleştirilmiş aralıklarda yaklaşık eşleşme için en az beş harf gerekir. Ekin kendisi şüpheliyse eki ayırıp gövdeyi ayrıca ara.
- Belge türüyle konu farklı olabilir. Aynı güçteki adaylarda `--prefer-genre` ile ilgili türleri öne al. Tek türle sınırlandırdığın arama sonuçsuzsa `--genre` filtresini kaldır. Sözlükte özel ad veya yer adı bulunmayabilir.

## 3. Gerekirse bağımsız ikinci okuma

Anlamı veya hesabı değiştiren bir uyuşmazlık sürüyorsa ve ortam izin veriyorsa ikinci bir ajan kullanabilirsin. Ana okuyucu kendi ilk okumasını ayrı tutar. İkinci okuyucuya geçmiş konuşmayı, ilk tahmini, sözlük sıralamasını veya beklenen toplamı aktarma. Bağımsız bağlam açılamıyorsa tek ajanlı denetimi seç.

İkinci okuyucuya yalnız gerekli ham kesiti, konumunu ve komşu satırlardan yeterli bölümü ver. Aşağıdaki görev metnini kesite göre uyarlayabilirsin.

> Bu kesiti sağdan sola oku. Önce seçilebilen harfleri ve olası kelime sınırlarını belirle. Sonra bağlam ve levhalarla denetle. Kısa bir çevriyazı ver. Tereddütlü bölümde okumayı destekleyen veya zayıflatan çizgiyi ve varsa ikinci adayı belirt. Okunmayan yere `[?]` koy. Dosyaları değiştirme.

Tek ajanla denetimde önce dar kesitteki şekilleri, sonra geniş kesitteki bağlantıları incele. İlk tahmine karşı en güçlü alternatifi de görüntüde sına. Bu tekrarı bağımsız bir tanık gibi sayma.

## 4. Son kararı ver

İki okumayı aynı konumda karşılaştır. Hangi aday bütün çizgileri açıklıyor? Hangisi komşu kelimeden çizgi alıyor veya görünmeyen bir harf gerektiriyor? Kâtibin benzer harfleri, izâfet zinciri ve komşu kayıtlardaki paralel ifadelerle kontrol et. Ajanların uzlaşması, sözlük sırası veya hesabın tutması tek başına yeterli değildir. Ayrım yapılamıyorsa belirsizliği yalnız o bölümde koru.

Karar verdikten sonra bütün taslağı `--review` ile tara. Bu tarama açık kalan yerleri ve eşi okunmamış kalıpları bir arada gösterir. Adımları [SKILL.md](../SKILL.md) dosyasının “Teslimden önce zorunlu tarama” bölümündedir.
