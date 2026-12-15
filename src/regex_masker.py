#!/usr/bin/env python3
"""Kural tabanli (regex) maskeleyici - surum v1 (hafta 11-12): sekiz turun hepsi.

PHONE, ID_NUMBER, DATE (v0'dan beri) + AGE, INSTITUTION, LOCATION, PATIENT_NAME, PHYSICIAN_NAME.
Isim ve konum kurallari ipucu (cue) tabanlidir: "Dr.", "Hasta", "Annesi", "Adres:", il listesi gibi.
Bu kurallar GELISTIRME (dev) notlarina bakilarak yazildi; dev sonuclari iyimserdir.
Gercek olcum, kurallar dondurulduktan sonra ayri bir aracla uretilecek test setinde yapilir.
Bilinen sinir: kural tabanli yontem ayni kelimenin hem isim hem kurum olabildigi durumlarda
(ornek "Hasan Bey" / "Hasan Kalyoncu Universitesi") ancak komsu kelimelere bakarak karar verir.

Kullanim:
    python src/regex_masker.py --text "Tel: 0532 123 45 67"
    python src/regex_masker.py --jsonl data/annotated/gold_first50.jsonl -o data/predictions/regex_v0.jsonl
"""
import argparse
import json
import re
from pathlib import Path

MONTHS = "Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık"
UP = "A-ZÇĞİÖŞÜ"

ONES = "(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz)"
TENS = "(?:on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan)"
# sozcuk: Ilk harf buyuk (Ahmet), ya da tamami buyuk (AHMET)
CAPTOK = r"(?:[A-ZÇĞİÖŞÜ][a-zçğıöşü]+|[A-ZÇĞİÖŞÜ]{2,})(?:-[A-Za-zÇĞİÖŞÜçğıöşü]+)*"
def _tr_upper(w):
    return w.replace("i", "İ").replace("ı", "I").upper()


def _tr_lower(w):
    return w.replace("İ", "i").replace("I", "ı").lower()


def _heads(words):
    """Kurum basi sozcukleri: Ilk harf buyuk (Hastanesi) ya da hepsi buyuk (HASTANESI); kucuk harfli 'merkezi' kurum sayilmaz."""
    alts = []
    for w in words:
        alts.append(_tr_upper(w[0]) + w[1:])
        alts.append(w[0].upper() + w[1:])      # ASCII yazim: Ilkokulu
        alts.append(_tr_upper(w))
        alts.append(w.upper())                  # ASCII yazim: HASTANESI
    return "|".join(sorted(set(alts), key=len, reverse=True))


INST_HEAD = _heads(["hastanesi", "hastaneleri", "hastane", "üniversitesi", "fakültesi", "enstitüsü", "merkezi",
                    "dispanseri", "laboratuvarı", "ilkokulu", "ortaokulu", "lisesi", "okulu",
                    "anaokulu", "belediyesi", "fabrikası", "holding", "ocağı"]) + r"|EAH|ASM|Hast\.?|Univ\.?"
LEAD_STOP = {"hasta", "hastanın", "kontrol", "tel", "telefon", "iletişim", "randevu", "sevk", "istek", "rapor", "not", "epikriz", "taburcu", "özeti", "özet", "epikrizi", "raporu"}

# Isim olmayan, ama buyuk harfle baslayabilen sik sozcukler (isim dizisinden kirpilir)
STOP_TOKENS = {t.replace("İ", "i").replace("I", "ı").lower() for t in """
Hasta Hastanın Hst Kontrol Tel Telefon İletişim Rapor Radyoloji Radyolog Dahiliye Ameliyat Tanı Öykü
Bulgular Sonuç Yaş Cinsiyet Doğum Erkek Kadın Dosya Protokol Acil Servis Poliklinik Taburcu Epikriz
Dr Prof Doç Op Uzm Gör İstek Not Tarih Adres Adı Soyadı Sayın Bebek Annesi Babası Oğlu Kızı Eşi
Kardeşi Yakını Hekim Cerrah Doktor Tedavi Öneri Ve İle Bir Bu Şu Muayene Klinik Tetkik Plan Bey Hanım Bay Bayan Kayıt Formu Form Alevlenmesi Nedeniyle Sol Sağ Bilateral İsim Ebe Hemşire
""".split()}
INST_WORDS = {"hastanesi", "hastaneleri", "üniversitesi", "fakültesi", "enstitüsü", "merkezi", "kliniği",
              "okulu", "ilkokulu", "ortaokulu", "lisesi", "belediyesi", "holding", "eah", "asm"}

PROVINCES = ("Adana|Adıyaman|Afyonkarahisar|Ağrı|Aksaray|Amasya|Ankara|Antalya|Ardahan|Artvin|Aydın|Balıkesir|"
             "Bartın|Batman|Bayburt|Bilecik|Bingöl|Bitlis|Bolu|Burdur|Bursa|Çanakkale|Çankırı|Çorum|Denizli|"
             "Diyarbakır|Düzce|Edirne|Elazığ|Erzincan|Erzurum|Eskişehir|Gaziantep|Giresun|Gümüşhane|Hakkari|"
             "Hatay|Iğdır|Isparta|İstanbul|İzmir|Kahramanmaraş|Karabük|Karaman|Kars|Kastamonu|Kayseri|Kırıkkale|"
             "Kırklareli|Kırşehir|Kilis|Kocaeli|Konya|Kütahya|Malatya|Manisa|Mardin|Mersin|Muğla|Muş|Nevşehir|"
             "Niğde|Ordu|Osmaniye|Rize|Sakarya|Samsun|Siirt|Sinop|Sivas|Şanlıurfa|Şırnak|Tekirdağ|Tokat|"
             "Trabzon|Tunceli|Uşak|Van|Yalova|Yozgat|Zonguldak")
CITY_SUFFIX = r"(?=['’](?:d[aeıi]|t[aeıi]|[dt][aeıi]n|[dt][aeıi]ki|ya|ye|a|e|y[ıi]|y[ıi]n|[ıiuü]n|n[ıi]n|nin|nde|nda|ndan|nden)\b|\s+(?i:ilinde|ilçesinde|ilçesinden|ilinden|ili|ikametli|doğumlu|merkez))"

_TOK = re.compile(CAPTOK)
_PROV_FULL = re.compile(PROVINCES)

# (etiket, kalip, yakalama grubu). Grup 0 = kalibin tamami, 1 = parantez icindeki kisim.
# Liste sirasi = oncelik (ayni uzunlukta iki aday cakisirsa ustteki kazanir).
RULES = [
    # --- PHONE: +90 veya 0 ile baslar, alan kodu (parantezli olabilir), 3+2+2 hane, istege bagli dahili
    ("PHONE", re.compile(
        r"(?<!\d)(?:\+90|0)[\s.\-]?\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{2}[\s.\-]?\d{2}"
        r"(?:\s+dahili\s+\d{3,5})?(?!\d)"), 0),

    # --- DATE
    # 14.10.2026  14/10/26  1.11.26  14-10-2026
    ("DATE", re.compile(r"\b\d{1,2}[./\-]\d{1,2}[./\-](?:\d{4}|\d{2})\b"), 0),
    # 2026-11-12 (ISO)
    ("DATE", re.compile(r"\b\d{4}-\d{2}-\d{2}\b"), 0),
    # 14 Ekim 2026 / Ekim 2026
    ("DATE", re.compile(rf"\b(?:\d{{1,2}}\s+)?(?:{MONTHS})\s+\d{{4}}\b"), 0),

    # --- ID_NUMBER
    # 11 haneli T.C. kimlik no (ilk hane 0 olamaz, etrafinda baska rakam olamaz)
    ("ID_NUMBER", re.compile(r"(?<!\d)[1-9]\d{10}(?!\d)"), 0),
    # PRT-2026-004512  RAD-2026-118842  USG-884412
    ("ID_NUMBER", re.compile(rf"\b[{UP}]{{2,5}}-\d{{3,}}(?:-\d{{2,}})?\b"), 0),
    # 2026/45812  2026/10-7731  2026/G-30412  2026-U-3318  2026/ACİL-4471
    ("ID_NUMBER", re.compile(rf"\b20\d{{2}}[/\-](?:[{UP}]{{1,5}}-)?\d+(?:-\d+)?\b"), 0),
    # "dosya no 45817", "Prot: 4417209" : yalnizca sayi kismi
    ("ID_NUMBER", re.compile(r"(?i:\b(?:dosya|protokol|prot)\.?(?:\s*no)?\s*[:.]?\s*)(\d{4,8})(?!\d)"), 1),

    # --- AGE (rakamla): "54 yaşında" "29 yaşındaki" "74 YAŞINDA" "3 yasinda" "68 yaş" (yas/yasinda: ASCII yazim)
    ("AGE", re.compile(r"(?<![\d.,/])\d{1,3}\s*(?i:ya[şs](?:ında|inda|ındaki|indaki|lı|li)?)(?![\wçğıöşü])"), 0),
    # "57y" "29Y" "41 y" "54 y." (sonraki harf cinsiyet olabilir: "57y k")
    ("AGE", re.compile(r"(?<![\d.,/:])\d{1,3}\s?[Yy](?![A-Za-zçğıöşüÇĞİÖŞÜ])\.?"), 0),
    # bebek yaslari: "5 aylık", "2 günlük", "3 haftalık" (yalnizca hasta/bebek/cinsiyet sozcugunun onunde ya da virgulden sonra)
    ("AGE", re.compile(r"(?<![\d.,/])\d{1,2}\s*(?i:ayl[ıi]k|g[üu]nl[üu]k|haftal[ıi]k)(?=\s*[,.;)]|\s+(?i:bebek|erkek|k[ıi]z|hasta|çocuk|infant|yenidoğan|taburcu))"), 0),
    # "Yaş: 16"
    ("AGE", re.compile(r"(?i:\bya[şs]\s*:\s*)(\d{1,3})(?!\d)"), 1),
    # yazıyla: "Altı yaşında", "Kırk bir yaşında", "Altmış üç yaşında"
    ("AGE", re.compile(rf"\b(?i:(?:{TENS}\s+)?{ONES}|{TENS})\s+(?i:ya[şs]ında|yasinda|yaşındaki)(?![\wçğıöşü])"), 0),

    # --- INSTITUTION: buyuk harfli sozcuk dizisi + kurum basi (Hastanesi, Universitesi, ...)
    ("INSTITUTION", re.compile(rf"(?:(?:(?:Dr|Prof|Doç|Uzm|Op)\.|{CAPTOK})[ ]+(?:(?:ve|ile)[ ]+)?|(?<=[A-Za-zçğıöşüÇĞİÖŞÜ] )\d{{1,2}}\.[ ]+)+(?:{INST_HEAD})(?![\wçğıöşü])"), 0),

    # --- LOCATION (yalnizca hastayla iliskili: ikamet, dogum yeri, sevk/cekim sehri; kilavuz kural 21, #B2)
    # Ilce/Il: Silifke/Mersin
    ("LOCATION", re.compile(rf"\b[A-ZÇĞİÖŞÜ][a-zçğıöşü]+/(?:{PROVINCES})(?![\wçğıöşü])"), 0),
    # Il adi + ek: Trabzon'da, Konya'dan, Kütahya'daki, "Bolu ilinde"
    ("LOCATION", re.compile(rf"\b({PROVINCES})"+CITY_SUFFIX), 1),
    # Ipucu sozcugunden sonra il/ilce: "Doğum yeri: Of/Trabzon", "İkamet: Ankara"
    ("LOCATION", re.compile(rf"(?i:\b(?:doğum\s+yeri|ikamet|memleket|il|ilçe|şehir)\s*:\s*)((?:{CAPTOK})(?:/(?:{CAPTOK}))?)"), 1),
    # Il/Ilce ters sira: Bolu/Mudurnu
    ("LOCATION", re.compile(rf"\b(?:{PROVINCES})/[A-ZÇĞİÖŞÜ][a-zçğıöşü]+(?![\wçğıöşü/])"), 0),
    # "ikametleri Kırıkkale", "yaşıyor: Konya", "(Ankara)"
    ("LOCATION", re.compile(rf"(?i:\b(?:ikamet\w*|doğum\s+yeri|memleket\w*)\s*:?\s*)({PROVINCES})(?![\wçğıöşü])"), 1),
    ("LOCATION", re.compile(rf"\(({PROVINCES})\)"), 1),
    # Mahalle/sokak adresi (ipucu sozcugu olmadan): "Bornova Mah. 1203 Sok. No:7 Bornova/İzmir"
    ("LOCATION", re.compile(rf"\b[A-ZÇĞİÖŞÜ][\wçğıöşü]+ (?:Mah|Mh)\.(?:[ ]+[\wçğıöşüÇĞİÖŞÜ.:/\-]+){{0,10}}?[ ]+[A-ZÇĞİÖŞÜ][\wçğıöşü]+/(?:{PROVINCES})(?![\wçğıöşü])"), 0),
    ("LOCATION", re.compile(r"\b[A-ZÇĞİÖŞÜ][\wçğıöşü]+ (?:Mah|Mh)\.(?:[ ]+[\wçğıöşüÇĞİÖŞÜ.:/\-]+){0,8}?[ ]+No:?\s?\d+(?:/\d+)?(?:[ ]+Daire:?\s?\d+)?"), 0),
    # Adres: serbest metin; satir sonu, cumle sonu (Mah./Sok./No gibi kisaltmalar haric), telefon ya da tarihe kadar
    ("LOCATION", re.compile(r"(?i:\badres\s*:\s*)(\S.*?)(?=\.?(?:\n|$)|\.\s+(?!(?:Mah|Mh|Sok|Sk|Cad|Cd|Blv|Bulv|Apt|No|Daire|Kat)\b)[A-ZÇĞİÖŞÜ]|[ ,;]+(?i:tel|telefon|cep|gsm)\b|\s+\d{1,2}[./]\d{1,2}[./]\d{2,4})"), 1),
]



NAME = r"(?:[A-ZÇĞİÖŞÜ][a-zçğıöşü]+|[A-ZÇĞİÖŞÜ]{2,})"
NAMESEQ = rf"{NAME}(?: {NAME}){{0,3}}"
TITLE = re.compile(r"(?i:\b(?:(?:prof|doç|op|uzm|asist)\.?\s+)*dr\b\.?\s*(?:öğr\.?\s*üyesi\s+)?)")
LOW_STOP = {"veya", "ile", "için", "tel", "kontrol", "poli", "sonra", "bey", "hanım", "hn", "ve", "de", "da"}
PATIENT_CUE = re.compile(
    r"(?i:\b(?:hasta\s+ad[ıi]|hasta(?:nın)?|hst|ad[ıi]\s*soyad[ıi]|ad\s*soyad|isim|sayın|bebek|anne|baba|annesi|babası|oğlu|kızı|"
    r"eşi|kocası|kardeşi|ağabeyi|ablası|teyzesi|amcası|dayısı|yakını|refakatçisi)\b\.?\s*:?\s*)(" + NAMESEQ + ")")
BEFORE_AGE = re.compile(r"(" + NAMESEQ + r")(?=\s*[,(]?\s*\(?(?:\d{1,3}\s*(?i:ya[şs]|y\b|aylık|günlük|haftalık)|(?i:doğum\s+tarihi)))")
AFTER_AGE = re.compile(r"\d{1,3}\s*(?i:yaşında|yasinda|yaşındaki|y\b),?\s+(?:(?i:kadın|erkek|bayan|bay|kız|oğlan)[,\s]+)?(" + NAMESEQ + ")")
# "34 yaşında kadın, Burcu Çınar" ve "kadın hasta, X Y"
AFTER_SEX = re.compile(r"(?i:\b(?:kadın|erkek)(?:\s+hasta)?,\s+)(" + NAMESEQ + ")")
# "Emre Şahin Bey", "Zeynep Koç Hanım"
HONORIFIC = re.compile(r"(" + NAMESEQ + r")(?= (?:Bey|Hanım)\b)")
PHYS_CUE = re.compile(
    r"(?i:\b(?:rapor\s+eden|raporlayan|rapor|radyolog|sorumlu\s+hekim|hekim|cerrah|doktor|konsültan)\s*:\s*|"
    r"\b(?:ebe|hemşire(?:si)?|eczacı|diyetisyen|teknisyen|fizyoterapist|psikolog)\s*:?\s+)(" + NAMESEQ + ")")


def _runs(text, start, end):
    """[start,end) araligindaki sozcukleri STOP_TOKENS'a gore parcalar; (bas, son, sozcuk_sayisi) listesi."""
    runs, cur = [], None
    for m in re.finditer(NAME, text[start:end]):
        s0, e0 = start + m.start(), start + m.end()
        if _tr_lower(m.group()) in STOP_TOKENS:
            cur = None
            continue
        if cur is None:
            cur = [s0, e0, 1]
            runs.append(cur)
        else:
            cur[1] = e0
            cur[2] += 1
    return runs


def _name_spans(text):
    """Ipucu tabanli isim adaylari: [(baslangic, bitis, etiket)]."""
    out = []

    def add(label, m, which, min_tokens):
        runs = _runs(text, m.start(1), m.end(1))
        if not runs:
            return
        s0, e0, n = runs[0] if which == "first" else runs[-1]
        single_ok = bool(re.match(r"\s+(?:Bey|Hanım)\b|['’]", text[e0:e0 + 8])) and \
            not _PROV_FULL.fullmatch(text[s0:e0])
        if n < min_tokens and not single_ok:
            return
        if any(w.lower() in INST_WORDS for w in re.findall(NAME, text[s0:e0])):
            return
        out.append((s0, e0, label))

    for m in PATIENT_CUE.finditer(text):
        add("PATIENT_NAME", m, "first", 2)
    for m in BEFORE_AGE.finditer(text):
        add("PATIENT_NAME", m, "last", 2)
    for m in AFTER_AGE.finditer(text):
        add("PATIENT_NAME", m, "first", 2)
    for m in AFTER_SEX.finditer(text):
        add("PATIENT_NAME", m, "first", 2)
    for m in HONORIFIC.finditer(text):
        add("PATIENT_NAME", m, "last", 1)
    for m in PHYS_CUE.finditer(text):
        add("PHYSICIAN_NAME", m, "first", 2)
    for m in TITLE.finditer(text):
        title = m.group()
        m2 = re.compile("(" + NAMESEQ + ")").match(text, m.end())
        if m2:
            runs = _runs(text, m2.start(1), m2.end(1))
            if runs and runs[0][0] == m2.start(1):
                s0, e0, n = runs[0]
                if not any(w.lower() in INST_WORDS for w in re.findall(NAME, text[s0:e0])):
                    out.append((s0, e0, "PHYSICIAN_NAME"))
                    continue
        # "dr celik": kucuk harfli unvan + kucuk harfli tek sozcuk
        if title.strip().lower().startswith("dr") and title == title.lower():
            m3 = re.compile(r"([a-zçğıöşü]{3,})(?![\wçğıöşü])").match(text, m.end())
            if m3 and m3.group(1) not in LOW_STOP:
                out.append((m3.start(1), m3.end(1), "PHYSICIAN_NAME"))
    return out


def find_entities(text):
    """Metindeki varliklari [{start, end, label}] olarak dondurur."""
    cands = []
    for prio, (label, rx, grp) in enumerate(RULES):
        for m in rx.finditer(text):
            s0, e0 = m.start(grp), m.end(grp)
            if label == "INSTITUTION":
                while True:
                    w = re.match(r"\S+", text[s0:e0])
                    if w and _tr_lower(w.group()).strip(".") in LEAD_STOP:
                        s0 += w.end()
                        while s0 < e0 and text[s0] == " ":
                            s0 += 1
                    else:
                        break
            cands.append((s0, e0, label, prio))
    for k, (s0, e0, label) in enumerate(_name_spans(text)):
        cands.append((s0, e0, label, len(RULES) + k))
    # uzun olan once, esitlikte oncelik sirasi; cakisanlari ele
    cands.sort(key=lambda c: (-(c[1] - c[0]), c[3]))
    kept = []
    for s, e, label, _ in cands:
        if all(e <= ks or s >= ke for ks, ke, _ in kept):
            kept.append((s, e, label))
    kept.sort()
    return [{"start": s, "end": e, "label": l} for s, e, l in kept]


def mask_text(text, entities):
    """Varliklari [ETIKET] ile degistirir (sagdan sola, ofsetler kaymasin diye)."""
    out = text
    for e in sorted(entities, key=lambda e: e["start"], reverse=True):
        out = out[:e["start"]] + f"[{e['label']}]" + out[e["end"]:]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text")
    ap.add_argument("--jsonl")
    ap.add_argument("-o", "--output")
    args = ap.parse_args()

    if args.text:
        ents = find_entities(args.text)
        print(mask_text(args.text, ents))
        for e in ents:
            print(f"  {e['label']:<10} {args.text[e['start']:e['end']]!r}")
    elif args.jsonl:
        out_path = Path(args.output or "regex_pred.jsonl")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        n = 0
        with open(args.jsonl, encoding="utf-8") as f, out_path.open("w", encoding="utf-8") as g:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                rec = {"id": r["id"], "family": r.get("family"), "text": r["text"],
                       "entities": find_entities(r["text"])}
                g.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n += 1
        print(f"{n} not icin tahmin yazildi -> {out_path}")
    else:
        ap.error("--text veya --jsonl ver")


if __name__ == "__main__":
    main()
