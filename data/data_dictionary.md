# Veri sözlüğü

`data_dictionary.csv`: her notun kaynağı ve üretim süreci. Danışman geri bildirimi (25.11.2026): "her notun hangi süreçten geldiğini yaz".

| Sütun | Anlamı |
|---|---|
| id, family | Not kimliği ve ailesi (outpatient / discharge / radiology) |
| split | `dev` (geliştirme) veya `test`. n001–n200 kalıcı olarak `dev`. Test henüz üretilmedi. |
| source | `ai_draft` (yapay zekâ taslağı), `own_hand` (kendi elimden), `public_adapted` (kamuya açık şablondan uyarlanmış) |
| generator | Üreten araç veya kişi |
| recipe | Hangi istemle / hangi çeşitlendirme kuralıyla üretildi |
| inspiration | Üslup veya içerik için bakılan kamuya açık kaynak türü (yaklaşık) |
| n_entities, n_chars | Not başına varlık sayısı ve karakter uzunluğu |
| human_review | `ogrenci-onayi-bekliyor` = öğrenci notu okuyup etiketleri doğrulayınca `onaylandi` yapılır |
| created | Üretim zamanı |

Kaynak karışımı şu an (200 not): `ai_draft` ve `public_adapted` notların tamamı Claude tarafından yazıldı; `own_hand` yok.
- `public_adapted` (n075–n200 içinde 37 not): klinik senaryo veya rapor yapısı belirtilen kamuya açık kaynaktan alındı (DergiPark olgu sunumları, Türk Radyoloji Derneği rapor yazım rehberi, taburcu formu alanları). Metin özgün yazıldı, kaynaktan kopyalanmadı; hasta bilgileri tamamen uydurmadır. Senaryolar tam metin okunarak değil, arama özetlerinden alındı.
- `ai_draft`: belirli bir kaynağı olmayan genel klinik senaryolar.
Danışman 25.11'de karışım istedi (farklı istemlerle yapay zekâ, kendi elimden, kamuya açık şablonlardan uyarlama). `own_hand` notlar henüz yok, sonraki batch'te eklenecek. Dönem sonunda "veriniz nereden geliyor" sorusunun cevabı bu sütundur.

Not: `inspiration` sütunu 74 ilk not için yaklaşık bilgidir, öğrenci kontrol edip düzeltmelidir. n075–n200 için sütun gerçek kaynak adresini veya "genel klinik senaryo" yazar.
