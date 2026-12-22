# Çözümlü örnek: Teslîm tezkiresi, H. 1132 (1719–20)

[plate_14_teslim_tezkiresi_1132_kelime_cozumu.png](../resources/plates/plate_14_teslim_tezkiresi_1132_kelime_cozumu.png) belgeyi kelime kelime gösterir. Siyah çizgiler okunan kelimeye, gri çizgiler komşularına aittir. Kırmızı çerçeveler ilk okumada kaçırılan yerlerdir. Hücreler `satır.kelime` numarasıyla anılır.

Levha uzundur, satır satır açın. Örneğin 3. satır:

```bash
python3 scripts/siyakat_image_prep.py resources/plates/plate_14_teslim_tezkiresi_1132_kelime_cozumu.png \
  --out-dir "$CIKTI" --raw --mode crop --upscale 1 --box "0,54,100,68.5"
```

Dikey aralıklar: belge `0–14`, 1. satır `13–36`, 2. satır `35–55`, 3. satır `54–68.5`, 4. satır `68–82.5`, 5. satır `82–100`.

Doğru okuma belgeyi bilen bir okuyucunun sesli kaydından alınmıştır. Arap harfli imlâ belgedeki çizgilere göre kurulmuştur. Arşiv künyesi bilinmiyor. Görüntü ikili renge yakın işlenmiş olduğundan ince mürekkep farkları görünmez.

> **Bu belgeyi başarı ölçümünde kullanmayın.** Cevabı burada yazılıdır. Skill değişikliklerini, okunuşu bu dosyalarda bulunmayan belgelerle ölçün.

## Metin

1. تسلیم به الحاج احمد اغا سر خازن بیرونی که پیش ازین عن جانب
   *Teslîm be-el-Hâc Ahmed Ağa ser-hâzin-i bîrûnî ki pîş ezîn 'an-cânib-i*
2. حضرت شهریاری به قرال اسوج اهدا و ارسال شده و بعد ازین
   *Hazret-i Şehriyârî be-kral-ı İsveç ihdâ ve irsâl şüde ve ba'd ezîn*
3. در ید الحاج عبدالله کتخدای عطاران استانبول بوده و اخذ و به
   *der-yed-i el-Hâc Abdullah kethüdâ-yı attârân-ı İstanbul bûde ve ahz ve be-*
4. خزینهٔ بیرونی وضع و تسلیم شده فرموده الواقع در سنه ١١٣٢
   *hazîne-i bîrûnî vaz' ve teslîm şüde fermûde el-vâki' der-sene 1132*
5. برموجب ممهور تمسک الحاج احمد سر خزینهٔ بیرونی و با فرمان شریف
   *ber-mûceb-i memhûr temessük-i el-Hâc Ahmed ser-hazîne-i bîrûnî ve bâ-fermân-ı şerîf*

## Önce uzun çizgilerin sahibini bul

İlk okumadaki hataların önemli bir bölümü, uzun bir çizginin yanlış kelimeye bağlanmasından çıktı. Bu belgede altı ayrı durum vardır.

| Çizgi | Sahibi | Hücre |
|---|---|---|
| Birinci satırın tamamını örten çizgi | `تسلیم` kelimesinin `س` harfi | 1.1 |
| Sağ ucu dişli, üstünde `بوده و اخذ و به` yazılı çizgi | `استانبول` kelimesinin son `ل` harfi | 3.6 |
| Sağ ucu dişli, üstünde `به قرال` yazılı çizgi | `شهریاری` kelimesinin son `ی` harfi | 2.2 |
| Alt satırı örten çizgi | `حضرت` kelimesinin son `ت` harfi | 2.1 |
| `بیرونی` üstündeki ikinci kalın çizgi | soldaki `که` kelimesinin `ک` değneği | 1.9 |
| `در` üstündeki, sol ucu aşağı çengelli çizgi | `سنه` | 4.10 |

## Karıştırılan şekiller

Tek kâtibin tek belgesinden çıkarılmıştır. Başka belgede kural değil, sınanacak ihtimal olarak kullanın.

| Görünen şekil | İlk okuma | Doğrusu | Neye bakmalı |
|---|---|---|---|
| Sağa açık küçük kanca (1.2, 2.3) | `عن` | `به` | Ardından alıcı kişi veya makam geliyorsa ikisini de sına. Aynı kâtip `به` kelimesini 3.10'da `٢` gibi yazar. |
| Kapalı gözle başlayan kelime (2.1, 1.7, 3.9) | `م` veya `ف` | `ح / خ` | Baştaki `ح` ve `خ` kapalı göz olabilir (`حضرت`, `خازن`, `اخذ`). Fekete `plate_06` no. 34 ile karşılaştır. |
| Altı halkalı dik çizgi (2.4, 2.8) | `و / ق / م` | son `ل` | Halka çizginin alt ucundadır. `قرال` ve `ارسال` böyle biter. |
| Sağa dönen kuyruk (2.5, 4.8) | ikisi de `اخراج` | `اسوج`, `الواقع` | Son `ج` ile son `ع` aynı kuyruğu alır. Kelimeyi baştaki harflerden ayır. |
| Aşağı inen `V` başlangıcı (4.7, 5.1, 5.2) | hepsi `برموجب` | `فرموده`, `برموجب`, `ممهور` | `برموجب` uzun yatay `ب` ile, `فرموده` kısa kıvrık `ده` ile biter. |
| Bağımsız kapalı halka (4.6, 3.5, 5.11) | tek harf sanıldı | `ه` veya `ن` | `شده` sonunda `ه`, `عطاران` ve `فرمان` sonunda `ن`. |
| `ا` ardından üst üste iki nokta (3.4) | `[؟]` | izâfet | `کتخدا` + `:` = `کتخدای`. |
| Üstten çapraz inen çizgi (3.4) | komşu satırın çizgisi | `ک` değneği | `کتخدا` kelimesinin değneği ikinci satıra kadar çıkar. |
| `و` + göz + diş + sağa dönen kuyruk (4.3) | `و قید` | `وضع` | Ayrı duran `و` her zaman bağlaç değildir. Kelimenin ilk harfi olabilir. |
| `ا` + kıvrık son parça (3.3) | `ابن` | `عبدالله` sonundaki `الله` | Kişi adından sonra `ابن` okumadan önce `عبدالله` ihtimalini dene. |
| Üst çizgiye değen rakam (4.11) | `١٢٣٢` | `١١٣٢` | Üstteki çizgi `استانبول` kelimesinindir. Rakamın başı yoktur, `١`'dir. |

## Kesin olmayan yer

1.11 hücresinde `ازین` ile `عن` birlikte gösterildi. Okuyuş iki kelimeyi de doğruluyor, ama aralarındaki sınır bu görüntüde ayrılamadı.
