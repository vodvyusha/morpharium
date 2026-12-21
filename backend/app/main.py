"""Local HTTP entry point for Morpharium."""

from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

app = FastAPI(title="Morpharium", version="0.2.0", docs_url=None, redoc_url=None)


class Health(BaseModel, extra="forbid"):
    status: Literal["ok"]


@app.get("/api/v1/health", operation_id="getHealth")
def health() -> Health:
    """Report process availability only."""
    return Health(status="ok")


DATA = Path(__file__).resolve().parents[2] / "data"


class Card(BaseModel):
    id: str
    locusId: str
    title: str
    description: str
    source_id: str
    sourceLabel: str


class Definition(BaseModel):
    term: str
    definition: str


class Comparison(BaseModel):
    url: str
    alt: str
    source_id: str
    credit: str
    licenseUrl: str
    crop: dict[str, int]


class Catalog(BaseModel, extra="allow"):
    catalog_version: str
    reviewed_at: str
    model_version: str
    species: str
    modelAssumptions: dict
    loci: list[dict]
    appearance_options: list[dict]
    sources: list[dict]
    collection: list[Card]
    glossary: dict[str, Definition]
    scalationComparison: Comparison


def load_catalog(path: Path) -> Catalog:
    data = Catalog.model_validate_json(path.read_bytes())

    def index(rows: list[dict]) -> dict:
        if any(not isinstance(row.get("id"), str) or not row["id"] for row in rows):
            raise ValueError("Missing id")
        by_id = {row["id"]: row for row in rows}
        if len(by_id) != len(rows):
            raise ValueError("Duplicate id")
        return by_id

    sources = index(data.sources)
    loci = index(data.loci)
    index(data.appearance_options)
    for row in data.loci + data.appearance_options:
        refs = row.get("sources")
        if not isinstance(refs, list) or any(
            not isinstance(ref, str) or ref not in sources for ref in refs
        ):
            raise ValueError("Invalid source reference")
    if len({card.id for card in data.collection}) != len(data.collection):
        raise ValueError("Duplicate card")
    for card in data.collection:
        locus = loci.get(card.locusId)
        if not locus or locus.get("calculatorStatus") != "mvp" or card.source_id not in locus["sources"]:
            raise ValueError("Invalid collection reference")
    if data.scalationComparison.source_id not in sources:
        raise ValueError("Invalid photo reference")
    return data


def unavailable() -> JSONResponse:
    return JSONResponse(status_code=503, content={"error": {
        "code": "SERVICE_UNAVAILABLE",
        "message": "Каталог временно недоступен. Попробуйте ещё раз.",
        "fields": [],
    }})


@app.get("/api/v1/catalog", operation_id="getCatalog", responses={503: {}}, response_model=Catalog)
def catalog() -> Catalog | JSONResponse:
    try:
        return load_catalog(DATA / "morph-catalog.seed.json")
    except (OSError, ValueError):
        return unavailable()


@app.get("/api/v1/catalog/scalation.jpg", operation_id="getScalationImage",
         response_class=FileResponse, responses={
             200: {"content": {"image/jpeg": {}}},
             503: {"content": {"application/json": {}}},
         })
def scalation_image():
    image = DATA / "1600708-F3.jpg"
    if not image.is_file():
        return unavailable()
    return FileResponse(image, media_type="image/jpeg")
