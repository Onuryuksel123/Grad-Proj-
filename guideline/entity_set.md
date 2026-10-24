# Varlık Kümesi ve Anotasyon Kılavuzu (v1)

Durum: **v1 taslak**. Varlık türleri (8 adet) sabittir ve değiştirilmez. Sınır kuralları ve örnekler 7. haftada (ilk 50 not sonrası) bir kez revize edilir (v2), 10. haftadan sonra dondurulur.

## 1. Genel kurallar

1. Her karakter en fazla **bir** varlığa aittir. İç içe etiket yoktur.
2. **Ekler span dışındadır.** "Ahmet Yılmaz'ın" için span: `Ahmet Yılmaz`. Kesme işaretsiz yazımda ("Ahmetin") kök kısmı etiketlenir: `Ahmet`.
3. **Unvanlar ve hitaplar span dışındadır:** Dr., Doç. Dr., Prof. Dr., Op. Dr., Uzm. Dr., Sayın, Bey, Hanım.
4. **Göreli zaman ifadeleri etiketlenmez:** "dün", "geçen hafta", "3 ay sonra".
5. Şüpheli durumda: kişiyi dolaylı olarak tanımlayabilecek bilgi **etiketlenir** (güvenli taraf).
6. Ofsetler **Unicode karakter** bazındadır, 0'dan başlar, aralık `[start, end)` şeklindedir (bitiş hariç). Byte ofseti kullanılmaz (ı, ş, ğ, ü, ö, ç karakterleri nedeniyle).
7. Hasta yakınlarının (anne, eş, çocuk) adları da kişi adıdır: `PATIENT_NAME` olarak etiketlenir. (Bu kural 7. haftada gözden geçirilecek.)

## 2. Varlık türleri

### PATIENT_NAME
Hastanın veya hasta yakınının ad ve/veya soyadı. **Tek başına ad veya tek başına soyad da etiketlenir.**

| Metin | Span |
|---|---|
| Hasta Ahmet Yılmaz'ın şikayeti | `Ahmet Yılmaz` |
| Yılmaz'ın kontrolü yapıldı | `Yılmaz` |
| Ayşe Hanım başvurdu | `Ayşe` |
| Eşi Fatma Demir eşlik etti | `Fatma Demir` |

Etiketlenmez: "hasta", "bay hasta", "Sayın", "Bey/Hanım".

### PHYSICIAN_NAME
Hekimin (veya diğer sağlık personelinin) ad ve/veya soyadı. Unvan span dışındadır.

| Metin | Span |
|---|---|
| Dr. Ayşe Kaya tarafından görüldü | `Ayşe Kaya` |
| Prof. Dr. Mehmet Öz'ün önerisiyle | `Mehmet Öz` |
| Op. Dr. Çelik konsültasyon istedi | `Çelik` |

### DATE
Tam veya kısmi takvim tarihi. Biçimler karışık gelebilir.

| Metin | Span |
|---|---|
| 14.10.2026 tarihinde | `14.10.2026` |
| 14/10/26 | `14/10/26` |
| 14 Ekim 2026'da | `14 Ekim 2026` |
| Ekim 2026 | `Ekim 2026` |

Etiketlenmez: "dün", "geçen hafta", "3 ay sonra", saat bilgisi tek başına ("09:30").

### AGE
Yaş ifadesi: sayı + yaş birimi, yazıldığı haliyle (birim kelimesinin ekiyle birlikte). **Bebek yaşları da dahildir.**

| Metin | Span |
|---|---|
| 54 yaşında erkek hasta | `54 yaşında` |
| 54 y. kadın | `54 y.` |
| 54Y | `54Y` |
| 3 aylık bebek | `3 aylık` |
| 10 günlük | `10 günlük` |

Etiketlenmez: yaş içermeyen süreler ("3 aydır devam eden ağrı").

### ID_NUMBER
Kişiyi veya kaydı tanımlayabilecek numaralar: **T.C. kimlik numarası ve protokol/dosya/hasta numaraları**. Sadece numara etiketlenir, öndeki açıklama kelimesi ("Protokol No:") dışarıda kalır.

| Metin | Span |
|---|---|
| T.C. 12345678901 | `12345678901` |
| Protokol No: 2026/45812 | `2026/45812` |
| Dosya no PRT-2026-004512 | `PRT-2026-004512` |

Etiketlenmez: laboratuvar sonuç değerleri, tansiyon (140/90), ilaç dozları, oda/yatak numaraları.

### PHONE
Her biçimdeki telefon numarası.

| Metin | Span |
|---|---|
| Tel: 0532 123 45 67 | `0532 123 45 67` |
| +90 532 123 45 67 | `+90 532 123 45 67` |
| 0(532) 123-45-67 | `0(532) 123-45-67` |

Etiketlenmez: "dahili", "Tel:" gibi etiket kelimeleri.

### INSTITUTION
Hastane, klinik, laboratuvar, üniversite gibi kurum adları. Kurum adının içindeki yer adı ayrıca etiketlenmez, tüm ad tek INSTITUTION'dır.

| Metin | Span |
|---|---|
| Ankara Şehir Hastanesi'ne başvurdu | `Ankara Şehir Hastanesi` |
| İstanbul Üniversitesi Tıp Fakültesi | `İstanbul Üniversitesi Tıp Fakültesi` |

Belirsiz: "Kardiyoloji Polikliniği" kuruma dahil mi? (v1 kararı: **dahil değil**, bölüm adı etiketlenmez. 7. haftada gözden geçirilecek.)

### LOCATION
Şehir, ilçe, mahalle, sokak veya açık adres. Bir kurum adının parçası olan yer adları **etiketlenmez** (INSTITUTION'a aittir).

| Metin | Span |
|---|---|
| Hasta Konya'da yaşıyor | `Konya` |
| Çankaya/Ankara'dan geldi | `Çankaya/Ankara` |
| Atatürk Mah. 12. Sok. No:5 | `Atatürk Mah. 12. Sok. No:5` |

## 3. Anotasyon formatı (JSONL)

Her satır bir not:

```json
{"id": "n001", "family": "outpatient", "text": "Hasta Ahmet Yılmaz'ın 54 yaşında başvurdu.", "entities": [{"start": 6, "end": 18, "label": "PATIENT_NAME"}, {"start": 22, "end": 32, "label": "AGE"}]}
```

- `family`: `outpatient` | `discharge` | `radiology`
- `label`: yukarıdaki 8 türden biri

## 4. Açık kenar durumları (7. haftada karara bağlanacak)

Anotasyon sırasında karşılaşılan belirsizlikleri buraya notla: not id, durum, geçici karar.

- [ ] (örnek) n014: "Kardiyoloji Polikliniği" kuruma dahil mi?
