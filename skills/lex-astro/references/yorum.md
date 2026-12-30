# Yorum ve sentez

## Sıra

1. **Ana göstergeleri seç.** Konu imzasındaki evlerin yöneticileri, Ay ve alanın göstergeleri. En fazla altı gösterge. Fazlaysa sıra şudur: kullanıcının, makamın ve kapanışın ev yöneticileri, Ay, alanın ilk göstergesi, ikinci göstergesi.
2. **Her birinin durumuna bak:** ev, asalet (`dignity`), Güneş'e yakınlık (`solar_condition`), geri hareket.
3. **Aralarındaki açılara bak:** önce ana göstergeler arasındakiler, dar açıklık (`orb`) önce. 6 dereceden geniş açıları ana bulgu yapma; `exact_during_interval` olanlar bu sınırın dışındadır, çünkü gün içinde tam olur.
4. **Her bulguyu işaretle:** destekleyen, zorlayan veya nötr.
5. **Temaları grupla.** İki bağımsız bulgu varsa ana tema olur. Tek bulgu "yan işaret" kalır.
6. **Karşı işaretleri ayır.**
7. **Gücü yaz:** Bulguların çoğu aynı yöndeyse belirgin, dengeliyse karışık, azsa zayıf. Saat bilinmiyorsa güç her zaman zayıftır; bulgular iki yönlüyse bunu ayrıca söyle.

Aynı olguyu iki kez sayma. Bir gezegenin yöneticiliği ve aynı gezegenin aynı açısı tek bulgudur. Kuzey ve Güney Düğümü de tek eksendir. Aynı gezegenin birkaç gün arayla birbirine bağlı iki noktaya dokunması da tek bulgudur.

## Durumlar

| Veri | Sembolik anlam |
| --- | --- |
| `dignity_by_sign` | Saat bilinmediğinde yalnızca burca dayalı asalet; aynı anlamlarla okunur |
| `domicile`, `exaltation` | Rahat, kendi dilini konuşan gösterge |
| `triplicity`, `bound`, `face` | Az veya orta destek |
| `detriment`, `fall` | Zorlanan, dolaylı yoldan giden gösterge |
| `peregrine` | Dayanağı az, çevresine göre değişen gösterge |
| `combust`, `under_beams` | Görünürlüğü az |
| `cazimi` | Kısa süreli yoğun vurgu |
| Geri hareket | Yeniden bakma, geri dönme teması |
| 1, 4, 7, 10. evler | Öne çıkar |
| 3, 6, 9, 12. evler | Arka planda kalır |

## Açılar

| Açı | Sembolik anlam |
| --- | --- |
| Kavuşum | Temaların birleşmesi; gezegenlere göre kolay veya gergin |
| Altmışlık, üçgen | Akış, destek |
| Kare | Sürtünme, hareket zorlaması |
| Karşıt | Kutuplaşma, denge arayışı |

`applying` gelişmekte olan, `separating` geride kalan temadır.

## Kartlara göre

- **Tempo:** 1. evin burcu ve Ay'ın burcu. Öncü burçlar (Koç, Yengeç, Terazi, Oğlak) hareketli; sabit burçlar (Boğa, Aslan, Akrep, Kova) ağır ve ısrarlı; değişken burçlar (İkizler, Başak, Yay, Balık) yön değiştiren tempo. Satürn vurgusu ağırlaştırır, geri hareket tekrar temasını getirir. Gün, ay veya yıl söyleme.
- **Kapanış:** 4. ev, yöneticisi ve Ay'ın sıradaki açısı (`moon.next_aspect`). Yalnızca şu dört temadan biri: çözülme, uzlaşma, sertleşme, belirsizlik. Saat bilinmiyorsa 4. ev okunamaz; temayı alanın göstergeleri ile Ay'ın `stable_aspects` listesindeki genel tonundan seç, bunun evlere dayanmadığını ve zayıf olduğunu söyle.
- **Taraflar arası hava:** 1. ve 7. ev yöneticilerinin açısı. Aralarında açı yoksa "mesafe" teması. Birbirlerinin burcundaysalar karşılıklı ağırlama, yani yumuşama teması.
- **Dönem ve gün:** `aspects_to_root` listesinden ana göstergelere ve köşelere gelenler. Yavaş gezegenler (Satürn, Uranüs, Neptün, Plüton) dönemi, hızlılar günü renklendirir. `exact: false` tam olmamış yakın geçiştir. `near_root_points` dolu olan tutulmalar öne çıkar.
- **Benim payım:** `root_to_birth_aspects` içinden Güneş, Ay, Merkür ve köşelere 1 dereceden dar olanlar.

## Ek göstergeler

Uranüs ani değişim, Neptün belirsizlik, Plüton yoğun güç teması, Kuzey Düğümü büyüyen, Güney Düğümü bırakılan yön, Chiron hassas nokta, Lilith bastırılan veya adı konmayan tema, Şans Noktası akışın rahatladığı yer.

Bunları yalnızca ana göstergelerden birine veya köşelere 2 dereceden yakın açı yapıyorlarsa anlat. Aksi hâlde her soruya uyan genel laflar çıkar.

## Uzun dönem

`long_term` bir yıldan genç haritalarda atlanır; bir gün bir yıla karşılık geldiği için gezegenler neredeyse yerinde durur. Eski süreçlerde ve doğum haritasında yalnızca `aspects_to_root` listesindekileri ve yılın yöneticisini (`lord_of_year`) kullan.

Düğümler ve Lilith ortalama konumdur. `TrueNode` bilgi içindir.
