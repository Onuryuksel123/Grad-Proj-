#!/usr/bin/env python3
"""evaluate.py icin kucuk testler. Calistir: python eval/test_evaluate.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import classify, is_leaked, evaluate  # noqa: E402

TEXT = "Hasta Ahmet Yılmaz'ın 54 yaşında başvurdu."
NAME = {"start": 6, "end": 18, "label": "PATIENT_NAME"}   # "Ahmet Yılmaz"
AGE = {"start": 22, "end": 32, "label": "AGE"}             # "54 yaşında"
assert TEXT[6:18] == "Ahmet Yılmaz" and TEXT[22:32] == "54 yaşında"


def ent(s, e, l):
    return {"start": s, "end": e, "label": l}


def check(name, cond):
    print(("OK    " if cond else "HATA  ") + name)
    if not cond:
        check.failed = True


check.failed = False

# 1) birebir ayni -> exact, sizinti yok
p = [ent(6, 18, "PATIENT_NAME")]
check("exact", classify(NAME, p) == "exact" and not is_leaked(NAME, TEXT, p))

# 2) hic tahmin yok -> miss, sizinti
check("miss ve sizinti", classify(NAME, []) == "miss" and is_leaked(NAME, TEXT, []))

# 3) 'Ahmet [PATIENT_NAME]' : sadece Ahmet maskelendi -> partial ve SIZINTI
p = [ent(6, 11, "PATIENT_NAME")]
check("Ahmet [PATIENT_NAME] = partial + sizinti", classify(NAME, p) == "partial" and is_leaked(NAME, TEXT, p))

# 4) "[PATIENT_NAME]" ek de dahil -> partial ama SIZINTI DEGIL
p = [ent(6, 21, "PATIENT_NAME")]
check("gold'dan fazlasi maskelendi = partial, sizinti degil", classify(NAME, p) == "partial" and not is_leaked(NAME, TEXT, p))

# 5) sinirlar dogru ama tur yanlis -> wrong_type, sizinti degil
p = [ent(6, 18, "PHYSICIAN_NAME")]
check("yanlis tur = wrong_type, sizinti degil", classify(NAME, p) == "wrong_type" and not is_leaked(NAME, TEXT, p))

# 6) ortusuyor, tur farkli, sinir farkli -> wrong_type
p = [ent(6, 11, "PHYSICIAN_NAME")]
check("ortusme + farkli tur = wrong_type", classify(NAME, p) == "wrong_type")

# 7) ad ve soyad ayri maskelendi, aradaki bosluk acikta: sizinti SAYILMAZ
p = [ent(6, 11, "PATIENT_NAME"), ent(12, 18, "PATIENT_NAME")]
check("bosluk acikta kalmasi sizinti degil", not is_leaked(NAME, TEXT, p))

# 8) toplu sayim: hem miss hem FP
gold = {"n1": {"id": "n1", "text": TEXT, "entities": [NAME, AGE]}}
pred = {"n1": {"id": "n1", "text": TEXT, "entities": [ent(6, 18, "PATIENT_NAME"), ent(0, 5, "DATE")]}}
per, details = evaluate(gold, pred)
check("toplu: isim exact", per["PATIENT_NAME"]["exact"] == 1)
check("toplu: yas miss + sizinti", per["AGE"]["miss"] == 1 and per["AGE"]["leak"] == 1)
check("toplu: DATE false positive", per["DATE"]["fp"] == 1 and per["DATE"]["pred"] == 1)
check("toplu: isim precision", per["PATIENT_NAME"]["pred_exact"] == 1)

print("\nTUM TESTLER GECTI" if not check.failed else "\nBAZI TESTLER BASARISIZ")
sys.exit(1 if check.failed else 0)
