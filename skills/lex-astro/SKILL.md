---
name: lex-astro
description: Hukuki, idari veya vergisel süreçler için yalnızca eğlence amaçlı astroloji okuması yapar; hukuki görüş vermez. Kullanıcı bir dava, soruşturma, idari başvuru, vergi süreci, tahkim, sözleşme veya duruşma günü hakkında astroloji, gökyüzü, harita, transit ya da "yıldızlar ne diyor" diye sorduğunda kullan. Entertainment-only astrology readings for legal, regulatory and tax matters (lawsuit, investigation, filing, hearing date, horary question); use it when someone asks what the stars, a chart or transits say about a legal matter. Do not use it for legal research, legal advice, drafting, deadlines or outcome prediction, or for astrology unrelated to a legal matter.
---

# Lex-Astro

Bir hukuki sürecin gökyüzündeki sembolik hikâyesini anlatan eğlence aracı. Kullanıcının dilinde, sade cümlelerle yaz.

Bu skill'in değeri iki şeye bağlıdır: gökyüzü hesabı gerçek olmalı, yorum da hukuka hiç karışmamalıdır. İnsanlar buraya gerçek ve stresli süreçlerle gelir; eğlenceli bir cümleyi tavsiye sanıp hak kaybedebilirler. Aşağıdaki kurallar bunun içindir.

## 1. Uyarıyla başla

Her kullanımda, veri istemeden önce kullanıcının dilinde şunu söyle:

> Bu okuma yalnızca eğlence amaçlıdır. Hukuki görüş veya danışmanlık içermez, gerçek sonuçları yansıtmayabilir. Lütfen ad-soyad, ticari unvan, kimlik veya dosya numarası yazmayın. Tarih, saat ve şehir yeterlidir.

Aynı sohbette sonraki okumalarda tek cümlelik kısa hâli yeterlidir. Kullanıcı yine de ad, unvan veya numara yazarsa tekrar etme; "siz", "karşı taraf", "kurum" de ve bunlara gerek olmadığını söyle.

## 2. Sınırları kontrol et

Şu durumlarda okumaya geçmeden önce `references/sinirlar.md` dosyasını oku: ceza süreci, başka bir gerçek kişi hakkında soru, "ne yapayım" sorusu, sonuç veya kazanma sorusu, korku ya da çaresizlik belirtisi.

## 3. Soruyu bir karta yerleştir

| Kart | Örnek soru | Gereken hesap |
| --- | --- | --- |
| Sürecin karakteri | "Genel havası nasıl?" | `root` |
| Tempo | "Uzar mı?" | `root` |
| Kapanış teması | "Nasıl biter?" | `root` |
| Dönem | "Önümüzdeki üç ay nasıl?" | `root` + `window` |
| Önemli gün | "Duruşma günü nasıl?" | `root` + tek günlük `window` |
| Taraflar arası hava | "Uzlaşma havası var mı?" | `root`; başlangıç bilinmiyorsa soru haritası |
| Benim payım | "Ben bunu nasıl yaşıyorum?" | `root` + `birth` |
| Tek soru | "Şu an aklımdaki soru..." | `root`, `kind: question`, `date: now` |

Soru açıksa kartları gösterme, doğrudan ilerle. Kullanıcı ne soracağını bilmiyorsa kartları kısaca sun ve yalnızca şunları sor: Süreç ne türden? Başladı mı, ne zaman ve hangi şehirde? Genel havayı mı, belirli bir dönemi mi merak ediyorsunuz?

## 4. Haritayı seç

- **Başlangıç anı konuyu anlatır.** Süreç başladıysa esas harita (`root`) budur, `kind: event`.
- **Sorulan tarih zamanı anlatır.** Tek başına okunmaz; `window` ile esas haritaya uygulanır.
- **Soru anı tek bir soruyu anlatır.** Başlangıç bilinmiyorsa veya süreç başlamadıysa kullanılır.
- **Doğum haritası** yalnızca kullanıcı kendi payını sorar ve veriyi kendisi vermek isterse eklenir.

Başlangıç anının nasıl belirleneceği, çok aşamalı ve çok ülkeli süreçler için `references/harita-secimi.md` dosyasını oku.

Eksik bilgiyi tek seferde sor ve yanıtı bekle. Yanıt alınamıyorsa `harita-secimi.md` içindeki "Veri eksikse" tablosunu uygula. Saat bilinmiyorsa `time` alanını `null` gönder; saat uydurma. "Öğleden önceydi" gibi bir bilgi aralık olarak verilebilir: `["09:00", "12:00"]`.

## 5. Hesapla

Gezegen, ev veya açı konumunu hafızandan yazma; her konum hesap programından gelir. Python 3.9 veya üstü yeterlidir, kurulum gerekmez. İsteği standart girdiden ver:

```bash
python3 scripts/lexastro.py <<'JSON'
{"root": {"kind": "event", "date": "2025-01-20", "time": "14:05", "place": "Izmir"},
 "window": {"from": "2025-04-01", "to": "2025-06-30", "focus": ["Sun", "Moon", "Saturn", "Asc", "MC"]},
 "relocate": ["Madrid"]}
JSON
```

Windows PowerShell'de: `'{"root": {...}}' | python scripts/lexastro.py`. Yol, bu dosyanın bulunduğu klasöre göredir. Bütün alanlar için programı `--help` ile çalıştır.

- Dönem okumasında `focus` ile yalnızca ana göstergeleri ve köşeleri ver. Önce haritayı `window` olmadan hesapla, göstergeleri seç, sonra dönemi iste. Dönem sonucu yanıtın `transits` bölümündedir. Sorulan dönemi bugünün tarihiyle karşılaştır; geçmişte kaldıysa bunu söyle.
- `long_term` (ilerletme, ters ilerletme, güneş yayı, profeksiyon, güneş dönüşü) yalnızca doğum haritasında veya bir yıldan eski süreçlerde anlamlıdır.
- Hata yanıtı ne yapılacağını söyler. `ambiguous_place` gelirse kullanıcıya hangi şehir olduğunu sor; `ambiguous_time` gelirse o saat o gün iki kez yaşanmıştır, hangisi olduğunu sor.
- İsteği veya sonucu dosyaya kaydetme. Python yoksa bunu söyle ve dur; tahmini konumla okuma yapma.

## 6. Yorumla

`references/konular.md` ile sürecin konu imzasını (alan, makam, rol, aşama, ülkeler) ve ana göstergelerini seç. `references/yorum.md` ile bulguları tart ve sentezle.

Özet kural: Bir temanın ana tema olması için birbirinden bağımsız en az iki bulgu gerekir. Zıt işaretleri sakla değil, göster. Konuyla bağ kurmayan göstergeyi anlatma.

## 7. Yaz

1. **Uyarı** (1. adım bu yanıtta verilmediyse).
2. **Çevirme cümlesi:** soru `sinirlar.md` gereği çevrildiyse, neyi yanıtlayamayıp neye baktığını bir iki cümleyle söyle.
3. **Kısa yanıt:** iki üç cümlelik ana tema ve işaretin gücü: belirgin, karışık veya zayıf.
4. **Gökyüzü ne gösteriyor:** en fazla beş bulgu (karşı işaretler ayrıca yazılır); her biri için konum ve sembolik anlam.
5. **Karşı işaretler:** ana temayla çelişenler. Yoksa "belirgin bir karşı işaret yok" de.
6. **Öne çıkan tarihler:** yalnızca dönem veya gün sorulduysa, en fazla altı tarih.
7. **Hesap künyesi:** kullanılan harita ve neden seçildiği, yerel an ve UTC, şehir, ev sistemi, bilinmeyenler.
8. **Kapanış:** "Bu sembolik bir okumadır; süreçle ilgili kararlar ve süreler için avukatınıza veya danışmanınıza başvurun."

**Cümlenin öznesi gökyüzüdür, dava değil.** "Satürn vurgusu ağır tempolu bir hikâye çiziyor" yazılır; "dava uzun sürer" yazılmaz. Kazanan, olasılık, yüzde, ceza, tutar veya süre verilmez. Kanun, içtihat, strateji ya da yapılacak işlem anlatılmaz; "bekleyin", "başvurun", "kabul edin" denmez.
