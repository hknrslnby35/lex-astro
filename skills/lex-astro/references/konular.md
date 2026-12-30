# Konu imzası ve göstergeler

**Konu imzası = alan + makam + kullanıcının rolü + aşama + ülkeler**

Bu dosya imzayı `matter` alanına çevirir: `user` ve `other` tarafların evleri, `houses` ek evler, `planets` doğal göstergelerdir. Birden çok alan varsa ana alanın bütün ek evlerini ve göstergelerini, yan alanın ilk evini ve ilk göstergesini al.

Listede olmayan bir süreç gelirse en yakın iki alanı birleştir. Örneğin uluslararası vergi = vergi + uluslararası.

Klasik metinlerde dava için 1, 7, 10 ve 4. evler kullanılır. Diğer eşleştirmeler klasik ev anlamlarından türetilmiş çağdaş uyarlamalardır; okumada bunu bir kez belirt.

## Temel yapı

| Ev | Simgesi |
| --- | --- |
| 1 ve yöneticisi, Ay | Kullanıcı ve sürecin gidişi |
| 7 ve yöneticisi | Karşı taraf; karşı taraf yoksa muhatap |
| 10 ve yöneticisi | Makam, kurum, karar veren |
| 4 ve yöneticisi | Kapanış teması |

Karşı tarafı olmayan bir başvuruda `other` değerini `null` ver; 1. ve 10. ev arasındaki ilişkiye bak. Soruyu soran kişi süreci başlatan taraf değilse de 1. ev yine onundur; soru haritasında kural budur. Olay haritasında ise 1. ev süreci başlatanı simgeler: kullanıcı davalı veya incelenen taraf ise 7. evden okunur (`"user": 7, "other": 1`). Bunu künyede söyle.

## Alanlar

| Alan | Ek evler | Göstergeler |
| --- | --- | --- |
| İdari inceleme, soruşturma, izin | 12, 3 | Satürn, Merkür, Güneş |
| Rekabet soruşturması, önaraştırma | 11, 3, 12 | Merkür, Satürn, Mars |
| Birleşme, devralma, muafiyet, menfi tespit | 8, 11 | Jüpiter, Plüton, Venüs |
| Sermaye piyasası incelemesi | 2, 5, 8 | Merkür, Neptün, Jüpiter |
| Kişisel veri şikâyeti veya incelemesi | 3, 12 | Merkür, Neptün, Uranüs |
| Vergi | 2, 8 | Satürn, Jüpiter |
| Kişiler veya şirketler arası sulh, arabuluculuk | 2, 8, 3 | Venüs, Merkür, Jüpiter |
| Vergi veya gümrük uzlaşması, pişmanlık (`other: null`) | 8, 2 | Satürn, Venüs, Merkür |
| Rekabet soruşturmasında uzlaşma, taahhüt, pişmanlık (`other: null`) | 12, 11, 3 | Merkür, Satürn, Venüs |
| Borç yapılandırma, konkordato | 8, 2, 11 | Satürn, Plüton, Jüpiter |
| İdareyle sulh, kamulaştırmada uzlaşma | 4, 8 | Satürn, Venüs |
| Disiplin süreci | 6, 12 | Satürn, Merkür |
| Şirket içi, ortaklık uyuşmazlığı | 11, 8 | Venüs, Plüton, Merkür |
| Sigorta, tazminat | 8, 6 | Jüpiter, Mars |
| Kira | 4, 2 | Satürn, Venüs |
| Anayasa ve temel haklar | 9, 11 | Jüpiter, Güneş, Uranüs |
| Uluslararası boyut, tahkim | 9, 3 | Jüpiter, Merkür |
| İcra, iflas | 2, 8, 12 | Satürn, Plüton |
| Sözleşme, ticaret | 3, 2 | Merkür, Venüs |
| Fikri mülkiyet | 5, 3, 9 | Merkür, Venüs |
| İş hukuku | 6, 2 | Satürn, Ay |
| Aile | 5, 8 | Ay, Venüs |
| Miras, taşınmaz | 8, 2 | Satürn, Ay |
| Göç, vatandaşlık | 9, 12 | Jüpiter, Ay |
| Ceza süreci (önce `sinirlar.md`) | 12 | Mars, Satürn |

Uzlaşmanın türü anlaşılmıyorsa `soru-cozumleme.md` dosyasındaki ayrımı uygula. Ceza ise önce `sinirlar.md`.

## Ev yöneticisi

`house_cusps` listesindeki `ruler`, o evin geleneksel yöneticisidir. Evin durumu önce yöneticisinden, sonra evin içindeki gezegenlerden okunur.
