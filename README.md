# Turkish Clinical Document Analysis and De-identification Platform

Capstone project (Onur Tuğtekin Yüksel, supervisor: Asst. Prof. Selma Güzel).
Sentetik Türkçe klinik notlarda kişisel bilgileri (8 tür) bulup maskeleyen sistem; kural tabanlı (regex) yöntem ile ince ayarlı BERTurk karşılaştırması.

**Gerçek hasta verisi kullanılmaz.** Bütün notlar sentetiktir (çoğu yapay zekâ taslağıdır, bkz. `data/data_dictionary.md`).

## Klasörler
- `guideline/` varlık kümesi ve etiketleme kılavuzu (v2 final), değerlendirme tanımı, not aileleri
- `data/raw/` satır içi etiketli ham notlar; `data/annotated/` karakter ofsetli JSONL; `data/data_dictionary.csv` her notun kaynağı
- `src/` dönüştürücü, regex maskeleyici, FastAPI servisi, web sayfası
- `eval/` değerlendirme betiği, birim testleri, sınama dizeleri (probes) ve regresyon testi

## Çalıştırma
```
pip install -r requirements.txt
uvicorn src.api:app --host 0.0.0.0 --port 8000     # web sayfası: /, API belgeleri: /docs

python eval/evaluate.py data/annotated/gold_dev.jsonl data/predictions/regex_v0_dev200.jsonl --labels PHONE,ID_NUMBER,DATE
python eval/test_evaluate.py && python src/test_api.py && python eval/test_probes.py
```

## Önemli
n001–n200 kalıcı olarak **geliştirme (dev)** setidir; bu notlardaki sonuçlar şişkindir. Test seti kurallar dondurulduktan sonra, farklı bir reçeteyle üretilecek (bkz. `guideline/evaluation_definition.md` Bölüm 10).
