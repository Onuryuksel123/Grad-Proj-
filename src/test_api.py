#!/usr/bin/env python3
"""API icin kucuk testler. Calistir: python src/test_api.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastapi.testclient import TestClient  # noqa: E402
from api import app  # noqa: E402

client = TestClient(app)
failed = False


def check(name, cond):
    global failed
    print(("OK    " if cond else "HATA  ") + name)
    failed = failed or not cond


r = client.get("/health")
check("health 200 ve ok", r.status_code == 200 and r.json() == {"status": "ok"})

r = client.get("/")
check("ana sayfa 200 ve html", r.status_code == 200 and "<textarea" in r.text and 'id="go"' in r.text)

check("sayfada dosya girisi var", 'type="file"' in r.text and 'id="download"' in r.text)

text = "Tel: 0532 123 45 67, tarih 14.10.2026, Prot: 2026/45812."
r = client.post("/mask", json={"text": text})
d = r.json()
check("mask 200", r.status_code == 200)
check("maskeli metin dogru", d["masked"] == "Tel: [PHONE], tarih [DATE], Prot: [ID_NUMBER].")
check("orijinal degismedi", d["original"] == text)
check("3 varlik, dogru turler", [e["label"] for e in d["entities"]] == ["PHONE", "DATE", "ID_NUMBER"])
check("varlik metni ve ofset tutarli", all(text[e["start"]:e["end"]] == e["text"] for e in d["entities"]))
check("sure alani var", d["elapsed_ms"] >= 0)

r = client.post("/mask", json={"text": "TA 140/90, Hb 10.2, sikayeti yok."})
check("varlik yoksa metin ayni", r.json()["masked"] == "TA 140/90, Hb 10.2, sikayeti yok." and r.json()["entities"] == [])

check("bos metin 422 doner", client.post("/mask", json={"text": ""}).status_code == 422)
check("text alani yoksa 422 doner", client.post("/mask", json={}).status_code == 422)

print("\nTUM TESTLER GECTI" if not failed else "\nBAZI TESTLER BASARISIZ")
sys.exit(1 if failed else 0)
