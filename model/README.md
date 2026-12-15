# model/ — 13. hafta model-yolu iskeleti (BERTurk)

Amaç: **yolun çalıştığını göstermek**. Doğruluk iddiası yoktur (az not, az epok, hepsi dev notu).

| Dosya | Ne yapar |
|---|---|
| `bio.py` | karakter ofsetli etiketler ↔ alt-kelime BIO etiketleri (17 etiket) |
| `check_alignment.py` | gold → BIO → geri aralık gidiş-dönüş testi, `eval/evaluate.py` ile puanlar |
| `train_skeleton.py` | kısa ince ayar, tahmin, aynı betikle puanlama, cihaz ve epok süresi kaydı |
| `test_pipeline.py` | internetsiz test (minik rastgele model); `python model/test_pipeline.py` |

## Codespaces'te çalıştırma
```bash
pip install -r model/requirements-model.txt
python model/test_pipeline.py                      # önce çevrimdışı test
python model/check_alignment.py --tokenizer dbmdz/bert-base-turkish-cased
python model/check_alignment.py --tokenizer dbmdz/bert-base-turkish-128k-cased
python model/train_skeleton.py --model dbmdz/bert-base-turkish-cased --out model/runs/cased
python model/train_skeleton.py --model dbmdz/bert-base-turkish-128k-cased --out model/runs/128k
```
Çıktılar `model/runs/*/run_info.json` (cihaz, epok başına saniye) ve `results.txt` içindedir.
`model/runs/` büyük olabilir; ağırlık kaydedilmez, yalnızca küçük çıktılar yazılır.
