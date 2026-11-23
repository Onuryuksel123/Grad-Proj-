# Varlık Kümesi ve Anotasyon Kılavuzu (v2 taslak)

Durum: **v2 taslak (batch 1-5, ilk 50 not tamam: n001-n050).** Varlık türleri (8 adet) sabittir ve değiştirilmez. Bu sürüm v1'e batch 1 incelemesinden çıkan kuralları ekler. İlk 50 not bitince bu dosya son kez gözden geçirilip **v2 final** olur, 10. haftadan sonra dondurulur. Değişiklik günlüğü dosyanın sonundadır.

## 1. Genel kurallar

1. Her karakter en fazla **bir** varlığa aittir. İç içe etiket yoktur.
2. **Ekler span dışındadır.** "Ahmet Yılmaz'ın" için span: `Ahmet Yılmaz`. Kesme işaretsiz yazımda ("Ahmetin") kök kısmı etiketlenir: `Ahmet`.
3. **Unvanlar ve hitaplar span dışındadır:** Dr., Doç. Dr., Prof. Dr., Op. Dr., Uzm. Dr., Sayın, Bey, Hanım.
4. **Göreli zaman ifadeleri etiketlenmez:** "dün", "geçen hafta", "3 ay sonra".
5. Şüpheli durumda: kişiyi dolaylı olarak tanımlayabilecek bilgi **etiketlenir** (güvenli taraf).
6. Ofsetler **Unicode karakter** bazındadır, 0'dan başlar, aralık `[start, end)` şeklindedir (bitiş hariç). Byte ofseti kullanılmaz (ı, ş, ğ, ü, ö, ç karakterleri nedeniyle).
7. Hasta yakınlarının (anne, eş, çocuk) adları da kişi adıdır: `PATIENT_NAME` olarak etiketlenir. Yakının telefonu da `PHONE`, yakının yaşı da `AGE` olarak etiketlenir (geçici, bkz. #A7). (Tür kümesi sabit olduğu için ayrı bir tür açılmaz; raporda bu sınırlılık yazılır.)
8. **Metindeki yazıldığı haliyle etiketle.** Türkçe karakter eksikse (`Ahmet Yilmaz`), tamamen büyük harfse (`AYSE KARA`) veya küçük harfse (`ayse demir`) span metindeki biçimiyle alınır.
9. **Rol bağlamdan belirlenir.** Aynı soyad hasta da hekim de olabilir (`Yılmaz`, `Çelik`). Etiket, çevresindeki ipuçlarına göre seçilir: `Hasta:`, `Hst.`, `Dr.`, `Op. Dr.`, `Rapor eden`, `Gör:`. Bağlam gerçekten yoksa notu yeniden yaz; belirsiz bir span bırakma.
10. **Ad olarak da kullanılan yaygın kelimeler** (`Demir`, `Çelik`, `Kaya`, `Yıldız`) yalnızca kişi adı olarak kullanıldığında etiketlenir. "Demir eksikliği" içindeki `demir` etiketlenmez.
11. **Kodun parçası olan önek span içindedir.** `PRT-2026-004512` bütün olarak etiketlenir. Ayrı yazılmış açıklama kelimesi dışarıda kalır: `Protokol No:`, `Dosya no`.
12. **Kurum telefonu da PHONE'dur** (santral, servis hattı). Kimin telefonu olduğuna bakılmaz.
13. **Bölüm, servis, poliklinik adları** (`Kardiyoloji Polikliniği`, `Dahiliye Servisi`, `GENEL CERRAHI`, `Radyoloji`) kuruma dahil değildir, etiketlenmez.
14. **Kurum adının içindeki kişi benzeri adlar** (`Katip Çelebi`, `Atatürk`) ve yer adları ayrı etiketlenmez; kurum adı tek `INSTITUTION` span'ıdır.
15. **Klinik ölçüm ve süreler etiketlenmez:** tansiyon (`140/90`), nabız, laboratuvar değerleri (`10.2`), ölçüler (`12 mm`), süreler (`3 gündür`, `48 saat`, `2 hf sonra`).
16. **Meslek ve medeni durum etiketlenmez** (`evli`, `bekar`, `dul`, `öğretmen`, `emekli`, `çiftçi`, `hemşire`). Bunlar varlık kümesinin dışındadır ve küme sabittir. Notlarda bilerek geçerler, yanlış maskelemeyi (false positive) ölçmek için. Raporda sınırlılık olarak yazılır: nadir bir meslek kimlik ipucu olabilir, bu sistem onu maskelemez.
17. **Meslek veya okul ifadesi içindeki kurum adı** kendi türüyle etiketlenir (`Atatürk İlkokulu` → `INSTITUTION`, geçici karar, bkz. #A6). Meslek kelimesi (`öğrencisi`, `hemşire`) etiketlenmez.
18. **Gebelik ve doğum bilgileri etiketlenmez:** gebelik haftası (`34. gebelik haftasında`, `36 hf`), doğum ağırlığı (`2075 gr`), `G2P1`, postnatal/postop gün sayıları (`3. günde`, `postop 12. gün`), tanı alt tipi (`tip 1`). Sayı ve birim görünümlü olsalar da yaş veya tarih değildir. Aynı kısaltma farklı anlam taşıyabilir (`TA` tansiyon veya trunkus arteriozus), ikisi de etiketsizdir.
19. **Yaş aralıkları ve genel ifadeler etiketlenmez:** `50-69 yaş arası`, `bu yaş grubunda`, `çocuk yaş grubu`. Belirli bir kişinin yaşı etiketlenir. `yaş` kelimesinin yaşla ilgisiz kullanımı da etiketlenmez (`yirmi yaş dişi`). Yaş **yazıyla** yazılmışsa etiketlenir (`Altmış üç yaşında`).
20. **Görüntüleme ve rapor ifadeleri etiketlenmez:** sekans ve sınıflama adları (`T1`, `T2A`, `TI-RADS 3`, `BI-RADS 3`, `ACR C`), cihaz adları ve üretici yeri (`Planmeca ProMax 3D, Helsinki, Finlandiya`, geçici, bkz. #A8), seri, imaj ve resim numaraları (`seri 4, imaj 112`), diş numaraları (`38`, `48`), `üç adet` gibi sayı sözcükleri, ölçüler (`32x34x50 mm`).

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
| Doğum tarihi: 12.03.1971 | `12.03.1971` |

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
| Altmış üç yaşında erkek | `Altmış üç yaşında` |
| Yaş: 67 | `67` |

Alan etiketinden sonra gelen ve birimi olmayan yaşta ("Yaş: 67") yalnızca sayı etiketlenir. Alan etiketi yoksa tek başına bir sayı yaş sayılmaz. `3 aylık` / `3 günlük` gibi ifadeler kişinin yaşını anlatıyorsa AGE'dir, tedavi veya ilaç süresini anlatıyorsa ("3 aylık tedavi") etiketlenmez.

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

## 4. Kenar durumları günlüğü

Durum: **Karara bağlandı** = kural yukarıya işlendi; **Açık** = ilk 50 not bitince son karar verilecek.

| # | Not | Durum | Karar | Neden |
|---|---|---|---|---|
| 1 | n001, n006, n008, n009 | Bölüm adı kuruma dahil mi? (`Kardiyoloji Polikliniği`, `GENEL CERRAHI`) | Dahil değil (Genel kural 13) | Bölüm adı tek başına kimliklendirmez. Kurum adı yeterli. |
| 2 | n004 | Hasta yakını (anne) adı hangi tür? | `PATIENT_NAME` (kural 7) | Tür kümesi sabit. Maskelenmesi gerekli, tür farkı değerlendirmeyi etkilemez. |
| 3 | n004 | Yakının telefonu | `PHONE` | Kimin numarası olduğuna bakılmaz (kural 12). |
| 4 | n006 | Birimsiz yaş (`Yaş: 67`) | Yalnızca sayı | Alan etiketi bağlam verir. Alan etiketi yoksa sayı etiketlenmez. |
| 5 | n001, n002, n003, n005 | Tansiyon, nabız, lab değeri, ölçü etiketlenir mi? | Hayır (kural 15) | Kişisel bilgi değil. Tarih veya kimlik no gibi görünse de (`10.2`, `140/90`) etiketlenmez, false positive testi için bilerek bırakıldı. |
| 6 | n001, n002, n003, n005, n009 | Göreli süre (`3 ay sonra`, `2 hf sonra`, `3 gündür`) | Etiketlenmez | Genel kural 4 ve 15. |
| 7 | n006 | `PRT-2026-004512` önek dahil mi? | Dahil (kural 11) | Önek kodun parçası. |
| 8 | n007 | Kurum adındaki `Katip Çelebi`, `İzmir` | Ayrı etiket yok (kural 14) | İç içe etiket yasak. Adresteki `İzmir` ise LOCATION olarak ayrıca etiketlendi. |
| 9 | n001/n009 | `Yılmaz` hasta (n001, n009), hekim (n008) | Rol bağlamdan (kural 9) | Aynı soyad iki rolde geçiyor. |
| 10 | n002, n008 | Küçük harf, büyük harf, Türkçe karakter eksik | Metindeki biçimiyle etiketlenir (kural 8) | Gerçek notlarda sık görülür. |
| 11 | n002 | `celik`, `demir` hem ad hem sıradan kelime | Yalnızca ad olarak kullanımda etiketli (kural 10) | `demir eksikliği` (n003) etiketsiz. |
| 12 | n007 | Adres span'ı mahalle, sokak, numara, ilçe/il içeriyor | Tek `LOCATION` span'ı | Parçalamak tutarsızlık getirir. |
| 13 | n003 | `Aralık 2026'da` | `Aralık 2026` DATE | Ay ve yıl birlikte kısmi tarih. Ay tek başına (`Aralık'ta`) için bkz. #A1. |
| 14 | n008 | `OP DR` noktasız, büyük harf | Unvan, span dışı | Kural 3 ile aynı. |

| 15 | n011-n018 | Meslek ve medeni durum etiketlenir mi? | Hayır (kural 16) | Tür kümesi sabit. Etiketsiz bağlam olarak bilerek eklendi. |
| 16 | n011, n015 | Doğum tarihi | `DATE` | Ayrı tür yok, tarih olarak etiketlenir. `doğum tarihi` kelimesi dışarıda. |
| 17 | n012, n014 | `Bey` / `Hanım` | Span dışı (kural 3) | `Emre Şahin Bey` → `Emre Şahin`. (#A3 uygulandı) |
| 18 | n012 | `dahili 4821` | Numara span'ına dahil | `0242 555 01 23 dahili 4821` tek PHONE. (#A4 geçici karar uygulandı) |
| 19 | n012 | `Mart'ta` (yalnızca ay) | Etiketlenmez | (#A1 geçici karar uygulandı) |
| 20 | n013, n017 | `SBÜ Samsun EAH`, `Gazi Üniv Hast` kısaltılmış kurum | `INSTITUTION` | (#A2 geçici karar uygulandı) |
| 21 | n013 | 14 haneli numune barkodu `20261107032015` | Etiketlenmez | (#A5 geçici karar uygulandı, bkz. aşağıdaki uyarı) |
| 22 | n017 | `Ataturk Ilkokulu` | `INSTITUTION` | Okul adı kurum adı olarak etiketlendi (#A6). |
| 23 | n020 | `Demir eksikliği` cümle başında | Etiketlenmez | Kural 10 (soyad görünümlü sıradan kelime). |

| 24 | n021-n024 | Gebelik haftası, doğum ağırlığı, postop/postnatal gün | Etiketlenmez (kural 18) | Yaş veya tarih gibi görünür ama değildir. Zor negatif örnek. |
| 25 | n021, n023, n024 | Annenin yaşı (`28 yaşında`) | `AGE` (#A7 geçici karar) | Yakının adı da etiketli (kural 7), aynı mantık. |
| 26 | n021 | `tip 1`, `(TA)`, `(YYBÜ)` | Etiketlenmez | Sınıflama türü ve birim kısaltmaları. YYBÜ bölüm adı (kural 13). |
| 27 | n023 | `13 gunluk` yenidoğan | `AGE` | Kişinin yaşını anlatıyor. Doğum tarihi ayrıca `DATE`. |

| 28 | n026, n031, n034 | Yaş yazıyla (`Altmış üç yaşında`, `Dokuz yaşında`) | `AGE` | Sayı yazıyla da olsa yaş ifadesidir. Regex için zor, model için önemli. |
| 29 | n029 | `50-69 yaş arası` (popülasyon) | Etiketlenmez (kural 19) | Belirli bir kişiye ait değil. |
| 30 | n030 | `yirmi yaş dişi` | Etiketlenmez (kural 19) | `yaş` kelimesi var ama yaş değil. Zor negatif. |
| 31 | n025 | `Planmeca ProMax 3D, Helsinki, Finlandiya` | Etiketlenmez (kural 20, #A8) | Cihaz üretici yeri hastayla ilgili değil. |
| 32 | n025, n026, n028, n029 | `KIBT`, `T1`, `TI-RADS 3`, `ACR C`, `BI-RADS 3` | Etiketlenmez | Teknik kısaltma ve sınıflamalar. |
| 33 | n032 | `seri 4, imaj 112` | Etiketlenmez | Sayı içeren referans ifadesi. |
| 34 | n026, n027 | `20 yıl önce`, `2.11.2026 tarihli dış merkez BT` | İlki etiketsiz (göreli), ikincisi `DATE` | Göreli süre ile tam tarih ayrımı. |

| 35 | n050 | `Çelik implant` / `çelik plak` ve hasta adı `Kemal Çelik` | Yalnızca ad etiketli | Kural 10. Aynı notta hem soyad hem sıradan kelime. |
| 36 | n036 | Tamamı büyük harfli not (`MEHMET SARI BEY`) | `MEHMET SARI` | Kural 3 ve 8. |
| 37 | n047 | `Sayın Haluk Bozdoğan'ın` | `Haluk Bozdoğan` | `Sayın` ve ek dışarıda. |
| 38 | n047, n048 | Kurum adı içinde kişi adı (`Dr. Sadi Konuk`, `Turgut Özal`) | Tüm ad tek `INSTITUTION` | Kural 14. |
| 39 | n041, n045 | Hiç kişisel bilgi içermeyen taburcu özetleri | Varlık yok | Meslek ve medeni durum yine etiketsiz. False positive testi. |
| 40 | n035 | ISO tarih (`2026-11-12`) | `DATE` | Biçim çeşitliliği. |
| 41 | n047 | `dahili 2210` ile santral | Tek `PHONE` span'ı | #A4 geçici karar. |
| 42 | n046 | Okul adı (`Cumhuriyet Ortaokulu`) | `INSTITUTION` | #A6 geçici karar. |

### Açık maddeler (ilk 50 notta karara bağlanacak)

- **#A1** Tek başına ay adı (`Aralık'ta`, `Mart ayında`) DATE mi? Geçici öneri: yıl veya gün yoksa etiketlenmez.
- **#A2** Yazım hatalı veya kesilmiş kurum adı (`ASH`, `Şehir Hast.`) etiketlenir mi? Geçici öneri: evet, kurum olduğu anlaşılıyorsa.
- **#A3** `Bey` / `Hanım` ile gelen ad: batch 1'de örnek yok. Geçici öneri: `Ayşe Hanım` için span `Ayşe`.
- **#A4** Dahili numara (`dahili 1234`): batch 1'de örnek yok. Geçici öneri: dahili numara da `PHONE` span'ına dahil.
- **#A5** Barkod veya 11 haneli ama kimlik olmayan sayılar. Geçici karar: etiketlenmez (n013). **Risk:** numune barkodu kayda bağlanabilir, gerçekte tanımlayıcı sayılabilir. Karar vermeden önce hocaya sor.
- **#A8** Cihaz üreticisi veya literatür bağlamındaki yer adları (`Helsinki, Finlandiya`) `LOCATION` mu? Geçici karar: hayır, hastayla ilişkili değil. Alternatif: bütün yer adları etiketlensin (basit ve güvenli, ama sıradan yer adlarında false positive artar). Hocaya sor.
- **#A7** Yakının yaşı (`annesi 28 yaşında`) `AGE` mi? Geçici karar: evet. Alternatif: AGE yalnızca hastanın yaşıdır. Hocaya sor, tanımı genişletmek AGE'in anlamını değiştirir.
- **#A6** İşveren, okul, şirket adları `INSTITUTION` tanımına (hastane, klinik, laboratuvar, üniversite) uymuyor. Geçici karar: etiketlenir (n017 `Ataturk Ilkokulu`). Alternatif: etiketlenmez ve sınırlılık olarak yazılır. Hocaya sor.

## 5. Değişiklik günlüğü

- **v1 (24.10.2026):** ilk sürüm.
- **v2 taslak (batch 5, n035-n050, ilk 50 not tamam):** kenar durumları #35-#42 eklendi. Açık maddeler #A1-#A8 hocayla veya kendi kararınla kapatılınca bu dosya **v2 final** olur ve dondurulur (10. hafta).
- **v2 taslak (batch 4, n025-n034):** genel kurallar 19-20 eklendi; AGE tablosuna yazıyla yaş eklendi; kenar durumları #28-#34 eklendi; #A8 açıldı.
- **v2 taslak (batch 3, n021-n024):** genel kural 18 eklendi; kural 7 yakının yaşını kapsayacak şekilde güncellendi; kenar durumları #24-#27 eklendi; #A7 açıldı.
- **v2 taslak (batch 2, n011-n020):** genel kurallar 16-17 eklendi; DATE tablosuna doğum tarihi eklendi; kenar durumları #15-#23 eklendi; #A1-#A4 geçici kararlarla uygulandı; #A6 açıldı.
- **v2 taslak (batch 1 incelemesi):** genel kurallar 8-15 eklendi; AGE için alan etiketi ve süre ayrımı eklendi; kenar durumları günlüğü dolduruldu (#1-#14); açık maddeler #A1-#A5 yazıldı.
