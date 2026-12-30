# Soru çözümleme

Hesaptan önce sorunun **hangi süreci, kimi ve hangi zamanı** anlattığını çıkar. Kullanıcı bunları form gibi yazmaz; cümlesinden çıkarım yap, çıkarımını göster, yalnızca gerçekten eksik olanı sor.

## Çıkarılacak altı bilgi

| Bilgi | İpuçları | Neyi değiştirir? |
| --- | --- | --- |
| Alan (bir veya birkaç) | Makam adı, belge adı, "vergi", "işten çıkarıldım", "ortağım" | Konu evleri ve doğal göstergeler |
| Makam | Mahkeme, kurul, idare, hakem, arabulucu, yok | 10. evin okunuşu; `other` boş mu |
| Rol | "Açtım", "bize açıldı", "başvurduk", "hakkımızda" | `matter.user`: süreci başlatan 1, muhatap 7 |
| Aşama | Henüz başlamadı, inceleme, duruşma, karar, kanun yolu | Hangi başlangıç anı esas |
| Zaman | Başlangıç, ara adım, sorulan dönem, sorulan gün | `root`, `moments`, `window`, `long_term` |
| Yer | Başlangıç şehri, diğer ülkeler | `place`, `relocate` |

Bir soru birden çok alana giriyorsa hepsini yaz ve birini ana, diğerlerini yan alan seç. "Yurt dışındaki ortağımla hisse devrinden doğan vergi" = vergi (ana) + şirket + uluslararası.

## Birden çok anlama gelen sözcükler

Aşağıdaki listeler örnektir, sınırlı değildir. Sözcük listede yoksa da aynı soruyu sor: *Bu sözcük başka bir hukuk alanında farklı bir süreci anlatır mı?*

| Sözcük | Olası anlamlar | Ayırt eden soru |
| --- | --- | --- |
| Uzlaşma, anlaşma | Kişiler veya şirketler arası sulh protokolü; arabuluculuk anlaşması; vergi uzlaşması; gümrük uzlaşması; rekabet soruşturmasında uzlaşma (taahhüt ve pişmanlıktan farklıdır); ceza dosyasında uzlaştırma; idareyle sulh; kamulaştırmada uzlaşma; anlaşmalı boşanma protokolü; iş uyuşmazlığında anlaşma; tahkimde sulh; alacaklılarla yapılandırma veya konkordato; sigorta ödemesinde anlaşma; marka veya patentte birlikte var olma ya da lisans anlaşması | Karşınızda kim var: bir kişi veya şirket mi, vergi idaresi mi, bir düzenleyici kurum mu, savcılık mı? |
| Soruşturma, inceleme | Ceza, disiplin, rekabet, vergi incelemesi, sermaye piyasası, kişisel veri, şirket içi | Soruşturmayı hangi makam yürütüyor? |
| Ceza | Adli ceza, idari para cezası, vergi cezası, sözleşmedeki cezai şart, disiplin cezası | Cezayı kim, hangi süreçte gündeme getirdi? |
| İtiraz, başvuru | İdari başvuru, icra takibine itiraz, karara karşı kanun yolu, marka itirazı, vergi düzeltme, bireysel başvuru | Neye karşı ve nereye yapıldı? |
| İptal | İdari işlemin, sözleşmenin, genel kurul kararının, tapunun, markanın, icra takibine itirazın iptali | İptali istenen şey ne? |
| Tazminat | İş, sözleşme, haksız fiil, idare, sigorta, boşanma | Taraflar arasında nasıl bir ilişki vardı? |
| Tescil, izin, onay | Marka, tapu, şirket, birleşme izni, ruhsat, vatandaşlık | Hangi kurumdan bekleniyor? |
| Fesih, ayrılık | İş, kira, ortaklık, bayilik, evlilik | Hangi ilişki sona eriyor? |
| Yapılandırma | Vergi borcu, banka kredisi, konkordato, şirket yeniden yapılanması | Kime olan borç veya hangi yapı? |
| Karar, sonuç | İlk karar, kısa karar, gerekçeli karar, kanun yolu kararı, kurul kararı | Hangi aşamadaki karar? |

## Ne zaman sor, ne zaman ilerle?

- **Sor ve bekle:** farklı anlamlar farklı ev, farklı gösterge, farklı başlangıç anı veya ceza süreci sınırını doğuruyorsa.
- **İlerle ve varsayımını yaz:** çıkarım açık bir ipucuna dayanıyorsa ya da fark yalnızca ayrıntıdaysa.
- Tek tur sor, en fazla beş soru. Kullanıcı "bilmiyorum" derse veya yanıt alınamıyorsa en olası anlamı seç, bunu yaz ve okumanın diğer olasılıkta hangi göstergelere kayacağını bir cümleyle belirt. Ceza ihtimali varsa ceza dışı anlamı esas al ve bunu söyle.

## Hangi tarih, hangi saat?

| Süreç | Esas an (`root`) | Ek anlar (`moments`) | Saat nereden bilinir? |
| --- | --- | --- | --- |
| Dava, tahkim, kanun yolu | Dava, talep veya kanun yolu başvurusunun kayıt anı | Tebliğ, duruşma, karar günü | Kayıt veya gönderim saati |
| Kurumun açtığı inceleme | Açılış veya karar tarihi | Bildirimin geldiği an, savunma, sözlü savunma günü | Genellikle bilinmez |
| Şikâyetle başlayan inceleme | Şikâyetin kayıt anı | İncelemeye geçilmesi, bildirim | Kayıt saati |
| İdari başvuru, izin, tescil | Başvurunun kayıt anı | Ek belge, toplantı veya kurul günü | Kayıt saati |
| Vergi uzlaşması | Uzlaşma başvurusunun kayıt anı | İhbarnamenin tebliği, uzlaşma görüşmesi | Kayıt ve görüşme saati |
| Rekabet uzlaşması | Soruşturmanın açılışı; uzlaşma başvurusu yapıldıysa başvuru anı | Diğer an, görüşme günü | Başvuru saati |
| Kişiler arası sulh, arabuluculuk | Dava veya arabuluculuk başvurusu; ikisi de yoksa ilk yazılı teklifin gönderildiği an | Toplantı, imza günü | E-posta veya tutanak saati |
| Sözleşme, şirket | İmza veya tescil anı | İhtar, fesih bildirimi | İmza veya kayıt saati |
| İcra, iflas, konkordato | Takip veya talebin kayıt anı | Ödeme emrinin tebliği, itiraz | Kayıt saati |
| Hiçbiri başlamadı | Sorunun sorulduğu an ve kullanıcının şehri (`kind: question`) | Bilinen gelecekteki günler | Şimdi |

Eksik saatin etkisini açıkla: dakikası bilinen an evleri, tarafların yöneticilerini ve Arap noktalarını açar; yaklaşık aralık yalnızca aralık boyunca değişmeyenleri; yalnızca gün ise gezegenleri ve aralarındaki açıları verir.

## Soru yazma biçimi

Önce anladığını yaz, sonra eksikleri sor. Her sorunun yanına neden gerektiğini ve yaklaşık bilginin yeterli olup olmadığını ekle. Örnek (soru: "Uzlaşma görüşmesi nasıl geçer?"):

> **Sorunuzdan anladığım:** Bir uyuşmazlığın anlaşmayla kapanıp kapanmayacağını ve yaklaşan bir görüşmenin havasını merak ediyorsunuz. "Görüşme" sözünden henüz imza olmadığını çıkarıyorum. Hangi tür uzlaşma olduğu ise anlaşılmıyor.
>
> 1. **Karşınızda kim var?** Bir kişi veya şirketle sulh, vergi idaresiyle uzlaşma, rekabet soruşturmasında uzlaşma ya da başka bir süreç olabilir. Karşı taraf varsa 7. evi, idare varsa 10. evi esas alıyorum; harita buna göre değişiyor.
> 2. **Süreci başlatan başvuru veya dava ne zaman, hangi şehirde kayda girdi?** Esas harita bu an için kurulur. Saat bilinmiyorsa "öğleden önce" gibi bir aralık da olur.
> 3. **Görüşme günü ve saati belli mi?** Belliyse o ana ayrıca bakıp başlangıç haritasıyla karşılaştırırım.
> 4. **Süreci siz mi başlattınız, size mi yöneltildi?** Hangi evin sizi göstereceğini belirler.
