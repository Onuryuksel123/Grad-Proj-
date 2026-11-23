#!/usr/bin/env python3
"""Maskeleme API'si (hafta 8 iskeleti).

Baslatma (proje ana klasorunden):
    uvicorn src.api:app --reload --host 0.0.0.0 --port 8000

Sonra tarayicida:  http://localhost:8000/docs  (kendi kendine olusan deneme sayfasi)
"""
import os
import sys
import time

from fastapi import FastAPI
from pydantic import BaseModel, Field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regex_masker import find_entities, mask_text  # noqa: E402

app = FastAPI(
    title="Turkce Klinik Metin De-identification API",
    description="Klinik nottaki kisisel bilgileri bulup maskeler. Iskelet surumu: yalnizca PHONE, ID_NUMBER, DATE (regex).",
    version="0.1.0",
)


class MaskRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=200_000, description="Maskelenecek klinik not")


class Entity(BaseModel):
    start: int
    end: int
    label: str
    text: str


class MaskResponse(BaseModel):
    original: str
    masked: str
    entities: list[Entity]
    elapsed_ms: float


@app.get("/health")
def health():
    """Sunucu ayakta mi?"""
    return {"status": "ok"}


@app.post("/mask", response_model=MaskResponse)
def mask(req: MaskRequest):
    """Metni alir, kisisel bilgileri [ETIKET] ile degistirip dondurur."""
    t0 = time.perf_counter()
    ents = find_entities(req.text)
    masked = mask_text(req.text, ents)
    elapsed = (time.perf_counter() - t0) * 1000
    return MaskResponse(
        original=req.text,
        masked=masked,
        entities=[Entity(text=req.text[e["start"]:e["end"]], **e) for e in ents],
        elapsed_ms=round(elapsed, 3),
    )
