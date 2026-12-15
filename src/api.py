#!/usr/bin/env python3
"""Maskeleme API'si (hafta 8 iskeleti; hafta 13: web sayfasinda dosya girisi).

Baslatma (proje ana klasorunden):
    uvicorn src.api:app --reload --host 0.0.0.0 --port 8000

Sonra tarayicida:  http://localhost:8000/      (web sayfasi)
                   http://localhost:8000/docs  (API deneme sayfasi)
"""
import os
import sys
import time

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regex_masker import find_entities, mask_text  # noqa: E402

app = FastAPI(
    title="Turkce Klinik Metin De-identification API",
    description="Klinik nottaki kisisel bilgileri bulup maskeler. Regex v1: sekiz tur (kurallar dev notlarina bakilarak yazildi; dev sonuclari iyimserdir).",
    version="0.1.0",
)


STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


@app.get("/", include_in_schema=False)
def index():
    """Web sayfasi."""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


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
