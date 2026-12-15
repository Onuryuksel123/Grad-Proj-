"""Karakter ofsetli etiketleri alt-kelime (subword) BIO etiketlerine cevirir ve geri alir.

Veri bicimi: {id, text, entities[{start,end,label}]} (Unicode karakter, [start,end)).
Tokenizer: Hugging Face "fast" tokenizer; return_offsets_mapping=True ile her token icin (start, end).
Ozel tokenlar ([CLS], [SEP], [PAD]) icin ofset (0, 0) gelir; bunlar etiketlenmez (-100).

Sema: her varlik B-ETIKET ile baslar, kalan alt-kelimeleri I-ETIKET olur. Bir varligin ucunda
tokenin kapsadigi karakterler varligin disina tasarsa (ornek: 'Ahmetin' tek token ise 'Ahmet' etiketli),
geri cevirme sirasinda aralik token sinirina genisler; bunu check_alignment.py olcer.
"""

LABELS = ["PATIENT_NAME", "PHYSICIAN_NAME", "DATE", "AGE",
          "ID_NUMBER", "PHONE", "INSTITUTION", "LOCATION"]
TAGS = ["O"] + [f"{p}-{l}" for l in LABELS for p in ("B", "I")]
TAG2ID = {t: i for i, t in enumerate(TAGS)}
ID2TAG = {i: t for t, i in TAG2ID.items()}
IGNORE = -100


def align_labels(entities, offsets):
    """Her token icin etiket kimligi dondurur; ozel tokenlar IGNORE (-100)."""
    ents = sorted(entities, key=lambda e: (e["start"], e["end"]))
    started = set()
    out = []
    for s, e in offsets:
        if e <= s:
            out.append(IGNORE)
            continue
        tag = "O"
        for k, en in enumerate(ents):
            if s < en["end"] and en["start"] < e:
                tag = ("I-" if k in started else "B-") + en["label"]
                started.add(k)
                break
        out.append(TAG2ID[tag])
    return out


def decode_spans(tag_ids, offsets):
    """Token etiketlerinden karakter aralik listesi uretir. IGNORE ve ozel tokenlar atlanir."""
    spans, cur = [], None
    for tid, (s, e) in zip(tag_ids, offsets):
        if e <= s or tid == IGNORE:
            continue
        tag = ID2TAG[int(tid)]
        if tag == "O":
            if cur:
                spans.append(cur)
                cur = None
            continue
        prefix, label = tag.split("-", 1)
        if prefix == "I" and cur and cur["label"] == label:
            cur["end"] = e
        else:
            if cur:
                spans.append(cur)
            cur = {"start": s, "end": e, "label": label}
    if cur:
        spans.append(cur)
    return spans
