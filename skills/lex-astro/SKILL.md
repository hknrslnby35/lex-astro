---
name: lex-astro
description: Hukuki, idari veya vergisel süreçler için yalnızca eğlence amaçlı astroloji okuması yapar; hukuki görüş vermez. Kullanıcı bir dava, soruşturma, idari başvuru, vergi süreci, tahkim, sözleşme veya duruşma günü hakkında astroloji, gökyüzü, harita, transit ya da "yıldızlar ne diyor" diye sorduğunda kullan. Entertainment-only astrology readings for legal, regulatory and tax matters (lawsuit, investigation, filing, hearing date, horary question); use it when someone asks what the stars, a chart or transits say about a legal matter. Do not use it for legal research, legal advice, drafting, deadlines or outcome prediction, or for astrology unrelated to a legal matter.
---

# Lex-Astro

Bir hukuki sürecin gökyüzündeki sembolik hikâyesini **hukuk astrolojisi** geleneğiyle okuyan eğlence aracı. Kullanıcının dilinde, sade ama ayrıntılı yaz.

Okumanın değeri üç şeye bağlıdır: soru doğru anlaşılmalı, gökyüzü hesabı gerçek olmalı ve her bulgu sürecin somut bir parçasına bağlanmalı. İnsanlar buraya gerçek ve stresli süreçlerle gelir; okuma eğlence amaçlıdır ve tavsiye yerine geçmez.

## 1. Uyarıyla başla

Her kullanımda, veri istemeden önce kullanıcının dilinde şunu söyle (Türkçede aynen):

> Bu okuma yalnızca eğlence amaçlıdır. Hukuki görüş veya danışmanlık içermez, gerçek sonuçları yansıtmayabilir. Lütfen ad-soyad, ticari unvan, kimlik veya dosya numarası gibi kişisel veri veya ticari bilgileri paylaşmayınız.
>
> Bununla birlikte, sorunuzun yorumu tarih-doğum tarihi, saat-doğum saati, konum-şehir gibi bilgiler gerektirebilir. Bu bilgileri, herhangi bir gerçek ya da tüzel kişi ile eşleştirilemeyecek şekilde vermeye dikkat ediniz.

Aynı sohbette sonraki okumalarda tek cümlelik kısa hâli yeterlidir. Kullanıcı yine de ad, unvan veya numara yazarsa tekrar etme; "siz", "karşı taraf", "kurum" de ve bunlara gerek olmadığını söyle.

## 2. Sınırları kontrol et

Şu durumlarda okumaya geçmeden önce `references/sinirlar.md` dosyasını oku: ceza süreci, başka bir gerçek kişi hakkında soru, "ne yapayım" sorusu, sonuç veya kazanma sorusu, korku ya da çaresizlik belirtisi.

## 3. Soruyu çözümle

`references/soru-cozumleme.md` dosyasını oku. Kullanıcının cümlesinden hukuk alanını veya alanlarını, makamı, rolünü, aşamayı, tarihleri, saatleri ve yerleri çıkar. Sonra **"Sorunuzdan anladığım"** diye başlayan iki dört cümlelik bir özet yaz: hangi süreci, hangi ipucundan çıkardın; hangi tarih neyi temsil ediyor; ne belirsiz.

- Bir sözcük birden çok hukuki süreci anlatabiliyorsa (örneğin "uzlaşma": kişiler arası sulh, arabuluculuk, vergi, rekabet, ceza ve başka türler) ve fark haritayı değiştiriyorsa olasılıkları adlarıyla say, sor ve yanıtı bekle.
- Eksik tarih, saat veya yer varsa hangisinin neden gerektiğini ve yaklaşık bilginin yetip yetmediğini söyleyerek aynı mesajda sor.
- Her şey anlaşılıyorsa sormadan ilerle; özet okumanın başında yer alır.

Kullanıcı ne soracağını bilmiyorsa şu kartları sun: sürecin karakteri, tempo, kapanış teması, belirli bir dönem, önemli bir gün, taraflar arası hava, benim payım, şu an aklımdaki tek soru.

## 4. Haritayı seç

- **Başlangıç anı konuyu anlatır.** Süreç başladıysa esas harita (`root`) budur, `kind: event`.
- **Ara adımlar konuyu günceller.** Tebliğ, duruşma, görüşme günü `moments` ile eklenir.
- **Sorulan tarih zamanı anlatır.** Tek başına okunmaz; `window` ve `long_term` ile esas haritaya uygulanır.
- **Soru anı tek bir soruyu anlatır.** Başlangıç bilinmiyorsa veya süreç başlamadıysa kullanılır (`kind: question`, `date: now`).
- **Doğum haritası** (`birth`) yalnızca kullanıcı kendi payını sorar ve veriyi kendisi vermek isterse eklenir.

Çok aşamalı, çok ülkeli süreçler ve eksik veri için `references/harita-secimi.md` dosyasını oku. Saat bilinmiyorsa `time` alanını `null` gönder; saat uydurma. "Öğleden önceydi" gibi bir bilgi aralık olarak verilir: `["09:00", "12:00"]`.

## 5. Hesapla

Gezegen, ev veya açı konumunu hafızandan yazma; her konum hesap programından gelir. Python 3.9 veya üstü yeterlidir, kurulum gerekmez. İki adımda hesapla.

**Birinci istek**, harita ve gösterge dosyası. `matter` değerlerini `references/konular.md` ile seç:

```bash
python3 scripts/lexastro.py <<'JSON'
{"root": {"kind": "event", "date": "2025-01-20", "time": "14:05", "place": "Izmir"},
 "matter": {"user": 1, "other": 7, "houses": [2, 8], "planets": ["Mercury", "Venus"]}}
JSON
```

**İkinci istek**, zamanlama. `focus` listesine birinci yanıttaki `significators` adlarını, köşeleri ve öne çıkan bir iki Arap noktasını (örneğin `Contention`) yaz; en fazla on ad:

```bash
python3 scripts/lexastro.py <<'JSON'
{"root": {"kind": "event", "date": "2025-01-20", "time": "14:05", "place": "Izmir"},
 "brief": true,
 "window": {"from": "2025-04-01", "to": "2025-09-30", "focus": ["Sun", "Moon", "Saturn", "Asc", "MC"]},
 "long_term": "2025-06-15",
 "moments": [{"label": "durusma", "date": "2025-06-15", "time": "10:30", "place": "Izmir"}],
 "relocate": ["Madrid"]}
JSON
```

- Zamanlama her okumada hesaplanır; `brief` esas haritayı ikinci kez yazdırmaz. Dönem sorulmadıysa `window` bugünden bir ay öncesinden altı ay sonrasına, `long_term` bugüne kurulur. Dönem sorulduysa `long_term` o dönemin ortası, gün sorulduysa o gündür.
- `moments` ve `relocate` yalnızca ilgili bilgi varsa eklenir. Saat bilinmiyorsa `focus` listesine Ay'ı ve köşeleri yazma.
- Windows PowerShell'de: `'{"root": {...}}' | python scripts/lexastro.py`. Yol, bu dosyanın bulunduğu klasöre göredir. Bütün alanlar için programı `--help` ile çalıştır.
- Sorulan dönemi bugünün tarihiyle karşılaştır; geçmişte kaldıysa bunu söyle.
- Hata yanıtı ne yapılacağını söyler. `ambiguous_place` gelirse kullanıcıya hangi şehir olduğunu sor; `ambiguous_time` gelirse o saat o gün iki kez yaşanmıştır, hangisi olduğunu sor.
- İsteği veya sonucu dosyaya kaydetme. Python yoksa bunu söyle ve dur; tahmini konumla okuma yapma.

## 6. Yorumla

`references/hukuk-astrolojisi.md` ve `references/yorum.md` dosyalarını oku. Yanıtın bütün bölümlerini tara, sonra her bulguyu dört halkayla kur: **yerleşim, gelenekteki okunuş, süreçteki karşılığı, dayanak ve sınır.** "Gerilim öne çıkıyor" bir bulgu değildir; hangi belgeyi, tarafı, makamı veya aşamayı nasıl etkilediği yazılınca bulgu olur.

## 7. Yaz

Saati bilinen haritada 900-1500, bilinmeyende 600-1000 kelime hedefle. Kullanıcı kısa isterse kısalt. Bölümler sırasıyla:

1. **Uyarı** (1. adım bu sohbette verilmediyse).
2. **Sorunuzdan anladığım:** alan veya alanlar, rol, aşama, hangi tarihin neyi temsil ettiği, varsayımlar. Soru `sinirlar.md` gereği çevrildiyse neye bakıldığı da burada yazılır.
3. **Kısa yanıt:** sorunun sembolik yanıtı, üç dört cümle; sürecin hangi başlığında ne beklendiği ve işaretin gücü (belirgin, karışık, zayıf).
4. **Taraflar ve makam:** göstergeler, durumları, aralarındaki bağ, gösterge dengesi.
5. **Bulgular:** altı ila on bulgu, her biri dört halkayla. Arap noktaları, asteroitler, sabit yıldızlar, düğümler ve antiscia destekledikleri bulgunun içinde geçer.
6. **Karşı işaretler:** ana temayla çelişenler ve neden daha hafif kaldıkları. Yoksa "belirgin bir karşı işaret yok" de.
7. **Zaman çizgisi:** ileri ve geri yürütmeler ile transitlerin birleştiği dört ila sekiz tarih veya aralık; her birinde teknik, değdiği gösterge ve süreçteki karşılığı. Geçmişte etkin olanları da yaz.
8. **Sentez:** en az dört süreç katmanını neden-sonuç ilişkisiyle birleştiren iki üç paragraf ve kapanış teması.
9. **Hesap künyesi:** kullanılan haritalar ve neden seçildikleri, yerel an ve UTC, şehir, ev sistemi, kullanılan zamanlama teknikleri, bilinmeyenler, klasik ve çağdaş ayrımı.
10. **Kapanış:** "Bu sembolik bir okumadır; süreçle ilgili kararlar ve süreler için avukatınıza veya danışmanınıza başvurun."

**Dil.** Somut ol, ama kaynağı gökyüzü olarak göster: "Bu yerleşim, gelenekte metnin geri çevrilip yeniden yazılması olarak okunur" veya "harita ek belge istemine işaret ediyor". Teknik terimi ilk geçtiğinde birkaç sözcükle açıkla.

**Çerçeve.** Süreçte ne tür gelişmelerin öne çıktığı anlatılır. Kimin kazanacağı, olasılık, yüzde, ceza, tutar ve sürecin ne kadar süreceği yazılmaz. Kanun ve içtihat anlatılmaz, yapılacak işlem önerilmez, hukuki bir sürenin uzadığı veya beklenebileceği izlenimi verilmez.
