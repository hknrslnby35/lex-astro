# Harita seçimi

Ekoller arasında tek bir doğru yoktur. Buradaki seçimler tutarlılık için yapılmış astrolojik tercihlerdir; bir sürecin hukuken ne zaman başladığını söylemez. Kullanıcıya da böyle anlat.

## Başlangıç anı

| Süreç | An | Yer |
| --- | --- | --- |
| Dava, tahkim | Başvurunun kayda girdiği an | Mahkemenin veya tahkim yerinin şehri |
| Kullanıcının idari başvurusu (izin, muafiyet, düzeltme, uzlaşma, pişmanlık, yapılandırma) | Başvurunun kayda girdiği an | Başvurulan kurumun şehri |
| Kurumun kendiliğinden başlattığı inceleme | Başlatma kararının tarihi; saat çoğunlukla bilinmez | Kurumun şehri |
| Şikâyetle başlayan inceleme | Şikâyetin kayda girdiği an | Kurumun şehri |
| Sözleşme, şirket | İmza veya tescil anı | İmza veya tescil yeri |

- Kullanıcı yalnızca kendisine tebliğ edilen tarihi biliyorsa onu kullan ve künyede "sürecin size değdiği an" de. İki tarih de biliniyorsa başlangıç esastır, tebliğ ikinci okumadır.
- Hangi anın alınacağı belirsizse kullanıcının belgesindeki kayıt anını sor. Belgeyi isteme.

## Aşamalar

Yeni bir makamın önüne geçilen her aşama yeni bir başlangıçtır. Sorulan aşamanın haritası esas, öncekiler arka plandır. Aynı makam önündeki ara adımlar (savunma, bilirkişi, duruşma) yeni bir esas harita açmaz; `moments` ile eklenir ve `aspects_to_root` üzerinden esas haritaya bağlanır.

## Birden çok ülke

1. Esas haritayı başlangıcın yapıldığı şehirde kur.
2. Diğer ülkelerde sürecin ilgili olduğu şehri `relocate` ile ver. Gezegenler aynı kalır, evler ve köşeler değişir.
3. Farkı anlat: aynı gezegen iki yerde hangi evde? `bodies_near_angles` listesi, o ülkede öne çıkan gezegenleri gösterir.
4. Diğer ülkede ayrı bir başvuru varsa onun kendi başlangıç haritası olur; ayrı hesapla.

## Haritalar çelişirse

Ortalama alma. Esas harita ana hikâyeyi verir, diğeri "karşı işaretler" bölümüne yazılır.

## Soru haritası

Soru anlaşıldığı an ve kullanıcının bulunduğu şehir kullanılır. `question_cautions` listesi gelenekteki çekincelerdir:

| Kod | Anlamı |
| --- | --- |
| `early_ascendant` | Konu henüz olgunlaşmamış sayılır |
| `late_ascendant` | Konu büyük ölçüde şekillenmiş sayılır |
| `moon_void_of_course` | Ay boşlukta; hikâye yeni bir gelişme göstermiyor |
| `moon_via_combusta` | Değişken, huzursuz bir an |

Çekince varsa söyle ve işaretin gücünü "belirgin" yapma. Aynı soruyu kısa sürede yeniden sorarsa yeni harita açma, ilk okumayı hatırlat.

## Veri eksikse

| Durum | Ne okunur? |
| --- | --- |
| Saat bilinmiyor | Burçlar, `stable_aspects`, `matter.significators`, transitler ve yürütmeler; ev, köşe ve Arap noktası yok. Ay'ın burcu `null` ise iki olasılığı da belirt |
| Saat aralığı | Yalnızca `house` değeri dolu olan gezegenlerin evi ve `stable_house_rulers` içindeki ev yöneticileri okunur |
| Başlangıç bilinmiyor | Soru haritası |
| Kullanıcının şehri bilinmiyor ve sorulamıyor | Ülkenin başkentini varsay, bunu söyle. `relocate` ile iki üç uzak şehri dene; yalnızca bütün şehirlerde aynı kalan ev yöneticileri kullanılır, ev yerleşimleri kullanılmaz. Güç en fazla "karışık" olur |
| Ülke var, şehir yok | Başkenti temsilen kullan ve söyle |
| Mevsim söylenmiş | Kuzey yarımkürede ilkbahar Mart-Mayıs, yaz Haziran-Ağustos, sonbahar Eylül-Kasım, kış Aralık-Şubat |
| Sorulan dönem geçmişte kalmış | Okumayı yap, geriye dönük olduğunu söyle |
| 1970 öncesi | Saat diliminin daha az kesin olduğunu belirt |
