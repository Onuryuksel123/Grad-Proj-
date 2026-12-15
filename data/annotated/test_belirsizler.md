# Test notları: belirsiz etiket kararları (taslak etiketleyen: Claude, 15.12.2026)

Etiketler kılavuz v2 final'e göre yapıldı; regex çıktısı etiketleme sırasında görülmedi. Aşağıdakiler yoruma açık, öğrenci/danışman onayı gerekir. Karar değişirse `data/raw/test_batch01.txt` düzeltilip `src/convert.py` yeniden çalıştırılır.

| Not | Metin | Verilen karar | Neden belirsiz |
|---|---|---|---|
| t026, t033, t040 | `--- (no: 000000 ...)`, `null (no: null ...)`, `bos (no: - ...)` | Hiçbiri etiketlenmedi | Boş kayıt yer tutucuları; hastaya işaret etmiyor (kural 21) |
| t003, t024 | "Hasan Bey Hastanesi" | INSTITUTION | İsim gibi görünür ama kurum; hastanın tedavi gördüğü yer |
| t031 | "Hasan Bey Kliniği ile karıştırılan" | INSTITUTION | Karıştırılan kurum adı, hastayla dolaylı ilişki |
| t038 | "Hasan Bey İncelemesi şeklinde hatalı geçen" | "Hasan" PATIENT_NAME | Hatalı alana yazılmış hasta adı; sızıntı riski nedeniyle etiketlendi |
| t007, t032 | "Kapadokya bölgesinde", "Kapadokya gezisi" | Etiketlenmedi | Bölge adı (#B1); gezi yeri için #B2 ile çelişiyor |
| t014, t021 | "Rize-Artvin yolu", "Bursa-İzmir otoyolu" | Etiketlenmedi | Metin hastayla ilgisiz diyor (kural 21, #A8) |
| t025 | "Maltepe sahilindeki yürüyüş" | LOCATION "Maltepe" | #B2 (gezi/tatil yeri) ile tutarlı; hastayla bağı zayıf |
| t039 | "Erzurum'dan sevk edilen" | LOCATION | #B2 (sevk şehri) |
| tümü | "TC: 99100000112" gibi 11 haneli sayılar | ID_NUMBER | Kimlik no biçiminde uydurma sayılar |
| tümü | P-10482, E-20591, R-30761, D-8812 | ID_NUMBER | Protokol/dosya numarası |
