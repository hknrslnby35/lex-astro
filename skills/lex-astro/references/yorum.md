# Yorum ve sentez

## 1. Tara

Sonucun bütün bölümlerini gözden geçir; kısa listeyi ancak bundan sonra çıkar.

- `matter`: evler, göstergelerin tam durumu, taraflar arası bağlar (`links`), Arap noktaları, asteroitler, sabit yıldızlar, önceki tutulmalar
- `root`: göstergeler arasındaki açılar, köşelere yakın gezegenler, Ay'ın sıradaki açısı, dış gezegenler, düğümler, Chiron, Lilith
- `transits`: tam açılar, etkin dönemler, ev değişimleri, duraklar, yeniay ve dolunaylar, tutulmalar, gökyüzündeki ağır açılar
- `long_term`: ileri ve geri yürütmeler, geri transitler, güneş yayı, profeksiyon, güneş ve Ay dönüşü
- Varsa `moments`, `relocated`, `birth`

## 2. Tart

1. Taraf, makam ve kapanış yöneticileri; `links`
2. Ay ve alanın doğal göstergeleri
3. Göstergelere 3 dereceden dar açı yapan diğer gezegenler
4. Göstergeye veya köşeye değen Arap noktaları, düğümler, asteroitler, yıldızlar, antiscia, deklinasyon
5. Yarı açıortaylar ve küçük açılar

4 ve 5. sıradakiler tek başına tema kurmaz; üstteki bir bulguyu güçlendirir, renklendirir veya onunla çelişir. Değmeyeni anlatma. 6 dereceden geniş açıyı ana bulgu yapma; `exact_during_interval` olanlar bu sınırın dışındadır.

Aynı olguyu iki kez sayma: bir gezegenin yöneticiliği ile aynı açısı tek bulgudur, Kuzey ve Güney Düğümü tek eksendir, birbirine bağlı iki noktaya aynı geçiş tek bulgudur.

## 3. Hukuki sürece çevir

Her bulgu dört halkayı tamamlar. Bir halka eksikse bulguyu yazma.

1. **Yerleşim:** gösterge, derece, burç, ev, açı ve açıklık
2. **Gelenekteki okunuş:** `hukuk-astrolojisi.md` içinden
3. **Süreçteki karşılığı:** hangi aşama, belge, taraf, makam veya müzakere başlığı; ne yönde etkileniyor
4. **Dayanak ve sınır:** bunu güçlendiren veya zayıflatan ikinci bulgu; varsa etkin olduğu tarih

| Yetersiz | Yeterli |
| --- | --- |
| "Merkür ile Satürn'ün karesi gerilim temasını öne çıkarıyor." | "Yazışmanın göstergesi Merkür (4° Yay, 3. ev), makamın yöneticisi Satürn'e 1,2° açıklıkla kare yapıyor. Hukuk astrolojisinde bu, metnin makamın şekil ve ispat beklentisine takılması olarak okunur. Merkür Yay'da zararlı olduğundan sorun iddianın yokluğunda değil, fazla genel yazılmasında toplanıyor: tanımlar, tarih aralıkları ve ekler üzerinde ek açıklama istenmesi bu haritanın en belirgin ara adımı. Satürn'ün Merkür'ü burcunda ağırlamaması yumuşatıcı bir kapı bırakmıyor; Ay'ın ayın 14'ünde Merkür'e üçgeni ise düzeltilmiş metnin daha rahat dolaştığı kısa bir aralık." |

"Gerilim", "dönüşüm", "yoğunluk", "denge", "enerji" gibi bir tema sözcüğü kullanıyorsan aynı cümlede **neyin** gerildiğini veya dönüştüğünü yaz: hangi belge, kim, hangi aşama. Sınama: gezegen adlarını silince cümle herkesin davasına uyuyorsa yeniden yaz.

## 4. Sentezle

Bulguları sırayla değil, sürecin katmanlarına göre birleştir. Yalnızca haritanın konuştuğu katmanları yaz, en az dördünü kullan:

- **Taraflar:** gündemi kim belirliyor, kim yanıt veriyor, temas nasıl kuruluyor
- **Makam:** dosyaya ne kadar yakın, neye takılıyor
- **Dosya ve delil:** metin, belge, ispat, gizli kalan bilgi
- **Müzakere ve bedel:** uzlaşma zemini, tıkanan başlık, kaynaklar
- **Tempo:** sürükleyen ve bekleten etkiler, geri dönüşler
- **Dış etki:** üçüncü kişiler, yabancı unsur, kurul, üst merci
- **Kapanış:** çözülme, uzlaşma, sertleşme veya belirsizlik; hangi başlık üzerinden

Sonra katmanlar arasındaki nedenselliği kur: hangi etki hangisini doğuruyor, hangisi diğerini geçersiz kılıyor? İki bağımsız bulgu ana tema eder; tek bulgu yan işarettir. Zıt bulguların hangisinin neden ağır bastığını açıkla (açıklığı dar, evi güçlü, asaleti yüksek, ağırlama var).

**Güç:** çoğu aynı yöndeyse belirgin, dengeliyse karışık, azsa zayıf. Saat bilinmiyorsa güç zayıftır; bu, okumanın kısa olması için gerekçe değildir.

## 5. Zamanla

Zamanı kök haritadaki söze bağla: kök haritada olmayan bir temayı transit tek başına getirmez. Bir tarihi, aynı göstergeye değen iki teknik birleşince öne çıkar.

| Teknik | Ne gösterir? |
| --- | --- |
| `active_spans` | Yavaş gezegenin bir göstergeye 1 derece içinde kaldığı dönem: başlangıç, bitiş |
| `aspects_to_root` | Tam açı günleri; `exact: false` tam olmamış yakın geçiştir. Aynı üçlü tekrar ediyorsa gerileme yüzünden çok geçişlidir: ilki konuyu açar, geri geçiş yeniden inceletir, sonuncusu sonuca bağlar |
| `house_changes` | Vurgunun sürecin bir alanından diğerine geçmesi |
| `stations` | Bir işlevin kilitlendiği veya döndüğü günler; göstergeye 1-2 derece yakınsa önemlidir |
| `lunations`, `eclipses` | Yeniay başlık açar, dolunay görünür kılar; `near_root_points` doluysa öne çıkar |
| `sky_aspects` | Gökyüzünün genel iklimi; bir göstergeye bağlanmıyorsa anma |
| `converse_transits` | Başlangıçtan önceki simetrik gün; sürecin geçmişinden gelen baskı |
| `tertiary_*`, `minor_*` | Bir yıldan genç süreçlerde ileri ve geri yürütme; konunun iç olgunlaşması |
| `secondary_*`, `solar_arc` ve geri biçimi | Bir yıldan eski süreçler ve doğum haritası için uzun dönem |
| `annual_profection`, `monthly_profection` | O yılın veya ayın evi ve sorumlu gezegeni; o gezegenin transitleri öne alınır |
| `solar_return`, `lunar_return` | Yılın veya ayın alt haritası; yalnızca köşeleri ve göstergeleri oku |
| `moments` | Duruşma, tebliğ, görüşme gibi bir adımın kendi haritası; `aspects_to_root` ile başlangıca bağla |

İleri yürütme "nereye olgunlaşıyor", geri yürütme "hangi geçmişten besleniyor" sorusudur. Yürütme bulgusu transitle çakışmıyorsa yan işaret olarak kalır.

## Kartlara göre ağırlık

- **Tempo:** 1. ev ve Ay'ın burcu (öncü hareketli, sabit ısrarlı, değişken yön değiştiren), göstergelerin `pace` değeri, geri hareket, Satürn. Gün, ay veya yıl olarak süre verme.
- **Kapanış:** 4. ev ve yöneticisi, kullanıcı ile 4. ev bağı, Ay'ın son açısı. Dört temadan biri: çözülme, uzlaşma, sertleşme, belirsizlik. Saat bilinmiyorsa 4. ev okunmaz; temayı doğal göstergeler ile kesin açılardan seç ve dayanağının zayıf olduğunu söyle.
- **Taraflar arası hava:** önce `links`, sonra Venüs, Jüpiter, Eros ve Contention.
- **Dönem ve gün:** zamanlama tablosu, sorulan güne ait `moments`.
- **Benim payım:** `root_to_birth_aspects` içinden Güneş, Ay, Merkür, Satürn ve köşelere 1,5 dereceden dar olanlar.
- **Saat bilinmiyorsa:** göstergeler doğal olanlardır (alan, makam, süreç işlevi). `significators`, `stable_aspects`, asteroit temasları, antiscia, deklinasyon, transitler ve yürütmelerle okuma yine ayrıntılı yazılır; ev, köşe ve Arap noktası kullanılmaz.

Düğümler ve Lilith ortalama konumdur. `TrueNode` bilgi içindir.
