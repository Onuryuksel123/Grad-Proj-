#!/usr/bin/env python3
"""Veri butunlugu testleri (NFR-4 ve veri kurallari). Calistir: python eval/test_data.py

- gold_dev.jsonl: n001-n200 ardisik, 3 aile, ofsetler metinle tutarli, ust uste binme yok
- gold_test.jsonl: t001-t042, dev ile ortak id yok
- data_dictionary.csv: her not icin tam bir satir, split alani gold dosyasiyla uyumlu, source/generator dolu
"""
import csv
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LABELS = {"PATIENT_NAME", "PHYSICIAN_NAME", "DATE", "AGE", "ID_NUMBER", "PHONE", "INSTITUTION", "LOCATION"}
FAMILIES = {"outpatient", "discharge", "radiology"}
failed = False


def check(name, cond):
    global failed
    print(("OK    " if cond else "HATA  ") + name)
    failed = failed or not cond


def load(path):
    return [json.loads(l) for l in open(os.path.join(ROOT, path), encoding="utf-8") if l.strip()]


def valid_entities(rec):
    ents = sorted(rec["entities"], key=lambda e: e["start"])
    prev = 0
    for e in ents:
        if e["label"] not in LABELS or not (0 <= e["start"] < e["end"] <= len(rec["text"])) or e["start"] < prev:
            return False
        if not rec["text"][e["start"]:e["end"]].strip():
            return False
        prev = e["end"]
    return True


dev = load("data/annotated/gold_dev.jsonl")
test = load("data/annotated/gold_test.jsonl")
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/data_dictionary.csv"), encoding="utf-8")))
by_id = {r["id"]: r for r in rows}

check("dev: n001..n200 ardisik", [r["id"] for r in dev] == [f"n{i:03d}" for i in range(1, len(dev) + 1)] and len(dev) == 200)
check("test: t001.. ardisik", [r["id"] for r in test] == [f"t{i:03d}" for i in range(1, len(test) + 1)] and len(test) >= 1)
check("dev ve test id kumeleri ayri", not ({r["id"] for r in dev} & {r["id"] for r in test}))
check("tum notlarin ailesi gecerli", all(r["family"] in FAMILIES for r in dev + test))
check("tum varliklar gecerli (etiket, aralik, bosluk degil, ust uste yok)", all(valid_entities(r) for r in dev + test))
check("veri sozlugunde her not tam bir kez", len(rows) == len(by_id) == len(dev) + len(test)
      and set(by_id) == {r["id"] for r in dev + test})
check("split alani dogru (dev/test)", all(by_id[r["id"]]["split"] == "dev" for r in dev)
      and all(by_id[r["id"]]["split"] == "test" for r in test))
check("source ve generator bos degil", all(r["source"].strip() and r["generator"].strip() for r in rows))
check("n_entities ve n_chars gold ile tutarli", all(
    int(by_id[r["id"]]["n_entities"]) == len(r["entities"]) and int(by_id[r["id"]]["n_chars"]) == len(r["text"])
    for r in dev + test))

print("\nTUM TESTLER GECTI" if not failed else "\nBAZI TESTLER BASARISIZ")
sys.exit(1 if failed else 0)
