# Değerlendirme Tanımı (v1)

Durum: **Hafta 5'te yazıldı, sonradan değiştirilmez.** Değiştirmek önceki ölçümleri karşılaştırılamaz hale getirir.

## 1. Eşleşme birimi

Değerlendirme **varlık (entity) düzeyindedir**, token düzeyinde değildir. Bir varlık `(start, end, label)` üçlüsüdür. Ofsetler Unicode karakter bazındadır, `[start, end)`.

## 2. Eşleşme durumları

Her gold (doğru) varlık için aşağıdakilerden biri belirlenir:

| Durum | Tanım |
|---|---|
| **Exact** | Tahmin ile gold aynı tür ve aynı sınırlar |
| **Partial** | Aynı tür, span kısmen örtüşüyor (gold'un bir kısmı kapsanıyor veya gold'dan fazlası kapsanıyor) |
| **Wrong type** | Sınırlar exact ama tür farklı |
| **Miss** | Gold varlıkla hiç örtüşen tahmin yok |

Her tahmin için: hiçbir gold varlıkla örtüşmüyorsa **false positive**.

## 3. Sızıntı (leak) tanımı

Bir gold varlık, **herhangi bir karakteri maskelenmeden metinde kalmışsa sızdırılmış** sayılır.

- `Ahmet [PATIENT_NAME]` (soyad açıkta) gold `Ahmet Yılmaz` için **sızıntıdır**.
- `[PATIENT_NAME]'ın`, gold `Ahmet Yılmaz` için sızıntı **değildir**.
- Gold'dan fazlasını kapsayan maskeleme (ör. `[PATIENT_NAME]` içine "Hasta" kelimesi de girmişse) sızıntı değildir, ama partial olarak sayılır.
- Miss her zaman sızıntıdır.
- Wrong type: varlık maskelenmiş olduğu için sızıntı **değildir**, ama strict skorda hata sayılır.

## 4. Raporlanacak metrikler

Her metrik **tür bazında** ve **genel** olarak raporlanır.

1. **Strict precision / recall / F1:** yalnızca Exact eşleşmeler doğru sayılır.
2. **Leak rate (sızıntı oranı):** sızdırılan gold varlık sayısı / toplam gold varlık sayısı.
3. **İsim varlıkları için ayrı sütun:** `PATIENT_NAME` ve `PHYSICIAN_NAME` için miss oranı ve leak rate ayrıca verilir.
4. **Partial sayısı** ayrıca gösterilir.
5. **Metin başına işlem süresi** (final değerlendirmede).

## 5. Hata ağırlığı ilkesi

İki hata türü eşit ağırlıkta değildir:

- **False positive** (sıradan kelimeyi maskelemek): rahatsız edicidir, kabul edilebilir.
- **False negative / sızıntı** (kişisel bilgiyi metinde bırakmak): sistemin başarısızlığıdır.

Bu nedenle **birincil metrik recall ve leak rate'tir**, F1 ikincildir. Raporlarda bu asimetri açıkça belirtilir.

## 6. Veri bölmeleri

- **Development (dev) seti:** çalışırken bakılan, hata analizi yapılan set.
- **Test seti:** kurallar dondurulduktan sonra üretilir (bkz. Bölüm 10); üretilirken ve final değerlendirmesine kadar okunmaz, üzerinde hiçbir ayar yapılmaz.
- Bölme not (dosya) düzeyindedir, aynı not iki sette bulunmaz.

## 7. Sentetik veri sınırlılığı

Korpus sentetiktir. Sonuçlar gerçek klinik notlardaki başarıyı doğrudan yansıtmaz. Çeşitlilik bilerek artırılır (karışık tarih biçimleri, unvanlı/unvansız isimler, kısaltmalar, yazım hataları, eksik noktalama) ve bu sınırlılık her raporda yazılır.

## 8. Değerlendirme betiği gereksinimleri

- Girdi: gold JSONL ve tahmin JSONL (aynı `id` ve `text`).
- Çıktı: tür bazında tablo (exact, partial, wrong type, miss, FP, strict P/R/F1, leak rate).
- Aynı betik regex baseline ve (13. haftadan itibaren) BERTurk için kullanılır.

## 9. Netleştirmeler (ilk ölçümden önce eklendi, 22.11.2026)

Betiği yazarken tanımın iki yerde açık bıraktığı durum fark edildi. Henüz hiçbir sonuç raporlanmadığı için bu eklemeler önceki ölçümleri etkilemez. Bundan sonra değişmez.

1. **Örtüşen ama hem türü hem sınırı farklı tahmin:** Wrong type sayılır (Bölüm 2'de sadece "sınırlar exact" yazıyordu). Miss değildir, çünkü gold varlıkla örtüşen bir tahmin vardır. Sızıntı olup olmadığı Bölüm 3'teki kurala göre ayrıca belirlenir.
2. **Sızıntı kontrolünde boşluk karakterleri sayılmaz:** `Ahmet` ve `Yılmaz` ayrı ayrı maskelenmişse aradaki boşluk açıkta kalsa da sızıntı yoktur. Yalnızca boşluk olmayan karakterler kontrol edilir.

## 10. Veri bölmeleri: kesin kurallar (14.12.2026, danışman geri bildirimi 25.11.2026)

1. **n001–n050 kalıcı olarak geliştirme (dev) setidir.** Regex kuralları bu notlara bakılarak yazıldı; bu notlar hiçbir zaman test setine dönüştürülmez. Bu notlar üzerindeki sonuçlar raporlarda "dev" olarak etiketlenir.
2. **Test notları kurallar dondurulduktan sonra üretilir** ve üretilirken (ve etiketlendikten sonra, final değerlendirmeye kadar) **okunmaz**. Etiketleme tek bir araçla otomatik yapılır; elle okuma yoktur.
3. **Test notları dev notlarından farklı bir reçeteyle üretilir** (farklı araç veya istem, farklı şablon kaynağı). Aynı dil alışkanlıklarının iki sette de bulunması regex'i test setine de ayarlanmış kılar ve sonucu şişirir.
4. **Her notun üretim süreci veri sözlüğüne yazılır** (`data/data_dictionary.csv`: `source` sütunu).
5. **Sınama dizeleri (probes) kalıcıdır:** `eval/probes.jsonl` dosyası `eval/test_probes.py` ile her kural değişikliğinde koşulur. Yeni bir hata bulunduğunda dosyaya eklenir; dosya hata taksonomisinin omurgasıdır.
6. **LOCATION uyarısı:** Dönem sonunda LOCATION örnek sayısı hâlâ azsa bu türün F1 değeri güvenilmez diye raporlanır.
