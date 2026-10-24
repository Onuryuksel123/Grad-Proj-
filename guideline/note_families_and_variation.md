# Not Aileleri ve Çeşitlendirme Kuralları (Annotation Guideline v1, Bölüm 2)

Bu dosya `entity_set.md` ile birlikte annotation guideline v1'i oluşturur. Amaç: ilk 50 notu (7. hafta) tutarlı ve yeterince çeşitli yazmak. Kurallar 7. haftada bir kez revize edilir, 10. haftadan sonra dondurulur.

## 1. Gösterim: satır içi etiketleme

Notları önce okunabilir biçimde yazıp varlıkları şu gösterimle işaretle, sonra bir betikle JSONL ofsetlerine çevir (ofsetleri elle sayma):

```
Hasta {{PATIENT_NAME|Ahmet Yılmaz}}'ın {{AGE|54 yaşında}} başvurdu.
```

Betik `{{ETIKET|metin}}` yapısını okuyup işaretleri siler, temiz metni ve `[start, end)` ofsetlerini üretir. Bu betik 7. haftanın ilk işidir ve `src/` ya da `eval/` altına konur.

## 2. Üç not ailesi

Her ailenin bir iskeleti var. İskelet sabit bir şablon değil, **bölüm sırası için bir rehberdir**. Cümleleri her notta farklı kur.

### 2.1 Poliklinik notu (outpatient)

Kısa, kısaltmalı, düzensiz. Tipik bölümler: başvuru, şikayet, muayene, plan.

```
{{INSTITUTION|Ankara Şehir Hastanesi}} Kardiyoloji Polikliniği
Tarih: {{DATE|14.10.2026}}   Prot: {{ID_NUMBER|2026/45812}}
Hst. {{PATIENT_NAME|Ahmet Yılmaz}}, {{AGE|54 y.}} E. Göğüs ağrısı şikayeti ile başvurdu.
TA: 140/90, nabız 82/dk. EKG: NSR.
Plan: efor testi, 2 hf sonra kontrol. Gör: Dr. {{PHYSICIAN_NAME|Ayşe Kaya}}
İletişim: {{PHONE|0532 123 45 67}}
```

### 2.2 Taburcu özeti (discharge)

Daha uzun ve daha düzgün cümleli. Tipik bölümler: kimlik bilgileri, yatış ve çıkış tarihleri, tanı, öykü, seyir, taburcu önerileri.

```
TABURCU ÖZETİ
Hasta adı: {{PATIENT_NAME|Fatma Demir}}   Yaş: {{AGE|67}}   Dosya no: {{ID_NUMBER|PRT-2026-004512}}
Yatış: {{DATE|03 Ekim 2026}}   Taburcu: {{DATE|09 Ekim 2026}}
Kurum: {{INSTITUTION|Konya Şehir Hastanesi}}, Dahiliye Servisi
Tanı: Pnömoni. Hasta {{LOCATION|Karatay/Konya}}'dan acil servise getirildi.
Seyir: Antibiyoterapi ile klinik düzeldi. Kontrol: {{PHYSICIAN_NAME|Mehmet Öz}} poliklinikte.
```

Not: "Yaş: 67" gibi etiket kelimesiyle gelen yaşta birim yok. v1 kararı: yalnızca sayı etiketlenir (`67`). 7. haftada gözden geçirilecek.

### 2.3 Radyoloji raporu (radiology)

Teknik dil, bulgu ve yorum bölümleri. Kişisel bilgi sayısı daha azdır, bu yüzden **kasıtlı olarak kişisel bilgisi az olan notlar da** yazılır. Hiç varlık içermeyen notlar false positive ölçmek için gereklidir.

```
{{INSTITUTION|Ege Üniversitesi Hastanesi}} Radyoloji
Hasta: {{PATIENT_NAME|Yılmaz}}   {{ID_NUMBER|12345678901}}   Tetkik tarihi: {{DATE|14/10/26}}
Toraks BT: Sağ akciğer alt lobda 12 mm nodül izlenmiştir. Plevral effüzyon yoktur.
Öneri: 3 ay sonra kontrol BT. Rapor eden: Uzm. Dr. {{PHYSICIAN_NAME|Çelik}}
```

## 3. Çeşitlendirme kuralları

Hocanın uyarısı: kendi yazdığın notlar gerçek notlardan kolaydır, farkında olmadan aynı kalıpları kullanırsın. Bu yüzden aşağıdaki çeşitliliği **bilerek** uygula.

### 3.1 Her varlık türü için biçim çeşitliliği

| Tür | En az şu biçimler birlikte kullanılmalı |
|---|---|
| DATE | `14.10.2026`, `14/10/26`, `14 Ekim 2026`, `14.10.26`, `Ekim 2026`, `14-10-2026` |
| AGE | `54 yaşında`, `54 y.`, `54Y`, `54 yaş`, `3 aylık`, yalnızca sayı (`Yaş: 67`) |
| PHONE | `0532 123 45 67`, `05321234567`, `+90 532 123 45 67`, `0(532) 123-45-67` |
| ID_NUMBER | 11 haneli kimlik no, `2026/45812`, `PRT-2026-004512`, `Protokol: 45812` |
| PATIENT_NAME | Ad Soyad, yalnızca soyad, yalnızca ad, BÜYÜK HARF (`AHMET YILMAZ`), `Y. Ahmet` (soyad önce) |
| PHYSICIAN_NAME | `Dr. Ayşe Kaya`, `Prof. Dr. Mehmet Öz`, `Dr. Kaya`, `Op. Dr. Çelik`, unvansız imza satırı |
| INSTITUTION | Tam ad, kısaltma (`ASH`), kurum + bölüm birlikte |
| LOCATION | İl, il/ilçe, mahalle ve sokak içeren açık adres, yalnızca ilçe |

### 3.2 Metin düzeyi gürültü

Her notun yaklaşık **üçte birinde** aşağıdakilerden en az biri bulunsun:

- Yazım hatası: `bşvurdu`, `şikayetii`, `hastanın` yerine `hastan`
- Eksik noktalama, cümle sonlarında nokta yok
- Kısaltma yoğunluğu: `Hst.`, `bşv.`, `kont.`, `hf`
- Türkçe karakter eksikliği: `Ahmet Yilmaz`, `Istanbul`, `gogus agrisi` (ı yerine i, ş yerine s)
- Kesme işaretsiz ek: `Ahmetin`, `Ankarada`
- Tutarsız büyük/küçük harf: `ahmet yılmaz`, `ANKARA`
- Satır sonları ve tablo benzeri hizalama bozuklukları

Türkçe karakter eksik yazıldığında **etiketlenen span metindeki yazıldığı haliyle** alınır (`Ahmet Yilmaz` → `PATIENT_NAME`).

### 3.3 Zor ve çelişkili durumlar (kasıtlı olarak ekle)

Her 10 notta yaklaşık 2-3 tanesi bunlardan birini içersin:

- **Ad soyad ile karışan sıradan kelimeler:** isim olarak da kullanılan ve yaygın kelime olan soyadlar (`Çelik`, `Kaya`, `Demir`, `Yıldız`) ve bunların sıradan kullanımları ("demir eksikliği", "kaya gibi sert") birlikte geçsin.
- **Sayı karışıklığı:** tansiyon `140/90`, doz `500 mg`, tarih gibi görünen değerler `12.5`, 11 haneye yakın ama kimlik olmayan barkod. Bunlar etiketlenmez.
- **Aynı nottaki birden fazla kişi:** hasta, hekim ve hasta yakını.
- **Hiç varlık içermeyen cümleler ve notlar** (false positive ölçmek için). En az **her aileden 2 not** tamamen varlıksız olsun.
- **Aynı varlığın birden fazla geçmesi:** `Ahmet Yılmaz` bir yerde, `Yılmaz` başka yerde. İkisi de etiketlenir.

## 4. Sahte veri üretim kuralları

- **İsimler:** yaygın Türkçe ad ve soyadları. Tanınmış kişilerin (sporcu, siyasetçi, sanatçı) adı kullanılmaz.
- **Kimlik no:** gerçek bir kişiye ait olmayan, kendi ürettiğin 11 haneli sayılar. İlk hane 0 olmasın. Geçerli sağlama algoritmasına uyan ve uymayan sayıların ikisi de bulunsun.
- **Telefon:** gerçek operatör ön ekleriyle başlayan ama uydurma numaralar. Gerçek bir kişinin ya da kurumun numarasını kullanma.
- **Kurumlar:** gerçek hastane ve üniversite adları kullanılabilir (kamuya açık). Kurum adlarını gerçek bir hekim ya da hastayla ilişkilendirme.
- **Hekim adları:** uydurma. Gerçek bir hastanede çalışan gerçek bir hekimin adını kullanma.
- **Tıbbi içerik:** gerçekçi ama zararsız. Bu projede tıbbi doğruluk değerlendirilmez, ama bariz saçmalıklardan kaçın.

## 5. İlk 50 not için dağılım hedefi (7. hafta)

| Aile | Not sayısı | Not |
|---|---|---|
| Poliklinik | 18 | Kısa, gürültülü |
| Taburcu özeti | 16 | Uzun, çok varlıklı |
| Radyoloji | 16 | Az varlıklı, 6 tanesi varlıksız ya da tek varlıklı |

Toplam 50. Varlık sayısı notlara dengeli dağılsın, sadece kolay notlar yazma.

## 6. Yapay zeka desteği

Notları üretmek için yapay zeka yardımı alırsan:
1. Her notu **sen oku, düzelt ve etiketle**. Etiketleme kılavuzunu sınamanın tek yolu budur.
2. Üretilen notlarda kalıp tekrarına dikkat et, çeşitlendirme kurallarına göre elle bozucu değişiklikler ekle.
3. Raporda veri üretim sürecini açıkça yaz: hangi notlar elle, hangileri yapay zeka desteğiyle yazıldı, nasıl doğrulandı.

## 7. Çalışma akışı (7. hafta)

1. Satır içi etiket → JSONL dönüştürücüsü betiği.
2. 5 nottan oluşan pilot set: kılavuzdaki boşlukları hızla gör.
3. Kalan 45 not. **Her notta harcanan süreyi not et**, 200 notun gerçekçi olup olmadığını buradan hesaplarsın.
4. Belirsiz her karar için `entity_set.md` Bölüm 4'e satır ekle: not id, durum, geçici karar.
5. 50 not bitince tüm açık maddeleri karara bağla, kılavuzu **v2** yap, **tüm eski notları yeni kurallara göre yeniden gözden geçir**.

## 8. Not kalite kontrol listesi (her not için)

- [ ] Aile (`outpatient`, `discharge`, `radiology`) belirtildi.
- [ ] Her kişisel bilgi etiketlendi, ek, unvan ve etiket kelimeleri span dışında.
- [ ] Hiçbir karakter iki varlığa ait değil.
- [ ] Sıradan kelimeler ve ölçüm değerleri etiketlenmedi.
- [ ] Gerçek bir kişiye ait bilgi yok.
- [ ] Notta en az bir çeşitlendirme unsuru var (biçim, gürültü ya da zor durum).
