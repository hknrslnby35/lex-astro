# Lex-Astro

**Yalnızca eğlence amaçlıdır. Hukuki görüş veya danışmanlık içermez, gerçek sonuçları yansıtmayabilir.**
*For entertainment only. Not legal advice.* [English below](#english)

Lex-Astro, bir dava, soruşturma, idari başvuru veya vergi süreci hakkında gökyüzünün sembolik hikâyesini anlatan bir yapay zekâ skill'idir. Claude Code, Codex ve Antigravity'nin okuduğu ortak skill biçimindedir.

> Deneme sürümü (0.2.0). Gökyüzü hesapları sınandı; okumaların kalitesi henüz sınanıyor.

## Ne sorabilirsiniz?

- "12 Mart'ta Ankara'da açılan soruşturmanın genel havası nasıl?"
- "Haziran'da yaptığımız başvuru için bu sonbahar nasıl görünüyor?"
- "Duruşma gününün teması ne?"
- "Şu an aklımdaki soruya gökyüzü ne diyor?"

Kimin kazanacağını, cezayı, süreyi veya ne yapmanız gerektiğini söylemez. Ad-soyad, ticari unvan, kimlik veya dosya numarası gibi kişisel veri veya ticari bilgileri paylaşmayınız. Tarih, saat ve şehir bilgilerini bir gerçek ya da tüzel kişi ile eşleştirilemeyecek şekilde veriniz.

Sorunuz birden çok sürece uyuyorsa (örneğin "uzlaşma") önce hangisi olduğunu sorar; eksik tarih ve saatin neden gerektiğini açıklar.

## Kurulum

Python 3.9 veya üstü gerekir. `skills/lex-astro` klasörünü şu konuma kopyalayın:

| Platform | Klasör |
| --- | --- |
| Claude Code | `~/.claude/skills/lex-astro` |
| Codex, Antigravity | `~/.agents/skills/lex-astro` |

## Hesaplar

Hepsi cihazınızda hesaplanır:

- **Harita:** gezegenler, evler, açılar, asaletler, Ay düğümleri, Chiron, Lilith
- **Hukuk astrolojisi göstergeleri:** taraf, makam ve kapanış yöneticileri, aralarındaki bağlar (ışık taşıma, ışık toplama, ağırlama), 11 Arap noktası, 8 asteroit ve cüce gezegen, 15 sabit yıldız, antiscia, deklinasyon, yarı açıortaylar, önceki tutulmalar
- **Zamanlama:** transitler, ev değişimleri, yeniay, dolunay ve tutulmalar; ileri ve geri yürütmeler, güneş yayı, profeksiyon, güneş ve Ay dönüşü; ara adımların ve başka şehirlerin haritaları

 1900-2100 arasını destekler. Testlerde gezegen konumları NASA/JPL Horizons verisiyle en fazla 25 yay saniyesi farkla uyuşmalıdır.

[Güvenlik ve gizlilik](SECURITY.md) · [Üçüncü taraf bileşenler](skills/lex-astro/THIRD_PARTY.md) · [MIT lisansı](LICENSE)

## English

Lex-Astro is an AI skill that tells the symbolic, astrological story of a legal, regulatory or tax matter, for fun. It never predicts who wins, never gives legal advice and never suggests what to do. Replies follow the user's language.

Copy `skills/lex-astro` to `~/.claude/skills/lex-astro` (Claude Code) or `~/.agents/skills/lex-astro` (Codex, Antigravity). It needs Python 3.9+ and nothing else, and it runs offline.

Early version (0.2.0): the astronomy is tested, the readings are still being evaluated.

### Development

```bash
python -m unittest discover tests      # no dependencies
pip install pyswisseph && python tools/compare_swisseph.py   # optional cross-check, never shipped
```
