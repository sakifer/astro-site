from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from astro_engine import calculate_kendara, RASI_LIST, ACTIVE_ENGINE
from porondam_engine import calculate_porondam
from dasha_baby_engine import (
    calculate_vimshottari_dasha,
    get_baby_naming_guide,
    analyze_sinhala_name_gana,
)

app = FastAPI(title="Sri Lankan Inclusive Astrology API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "engine": ACTIVE_ENGINE},
        headers={"Access-Control-Allow-Origin": "*"},
    )


SHORT_LABELS = {
    "Sun": ("Su", "ර"),
    "Moon": ("Mo", "ච"),
    "Mars": ("Ma", "කු"),
    "Mercury": ("Me", "බු"),
    "Jupiter": ("Ju", "ගු"),
    "Venus": ("Ve", "ශු"),
    "Saturn": ("Sa", "ශ"),
    "Rahu": ("Ra", "රා"),
    "Ketu": ("Ke", "කේ"),
}


class BirthRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    minute: int
    lat: float = 6.9271
    lon: float = 79.8612


class PartnerDetails(BirthRequest):
    name: str = ""
    gender: str = "other"


class PorondamRequest(BaseModel):
    partner1: PartnerDetails
    partner2: PartnerDetails
    force_inclusive: bool = False


class GanaRequest(BaseModel):
    name_sinhala: str


@app.get("/")
def health_check():
    return {"status": "Inclusive Sri Lankan Astrology API is running", "engine": ACTIVE_ENGINE}


@app.post("/api/kendara")
def get_kendara(req: BirthRequest):
    chart = calculate_kendara(
        req.year, req.month, req.day, req.hour, req.minute, req.lat, req.lon
    )
    dasha = calculate_vimshottari_dasha(
        req.year, req.month, req.day, req.hour, req.minute
    )

    lagna_nav_idx = RASI_LIST.index(chart["lagna"]["navamsa"])
    rasi_houses = {str(i): [] for i in range(1, 13)}
    navamsa_houses = {str(i): [] for i in range(1, 13)}

    rasi_houses["1"].append({"en": "Lg", "si": "ල", "is_lagna": True})
    navamsa_houses["1"].append({"en": "Lg", "si": "ල", "is_lagna": True})

    enriched_planets = []
    for p in chart["planets"]:
        base_name = p["name"].split(" ")[0]
        is_retro = "(R)" in p["name"]
        en_short, si_short = SHORT_LABELS[base_name]

        nav_idx = RASI_LIST.index(p["navamsa"])
        nav_house = ((nav_idx - lagna_nav_idx) % 12) + 1

        marker = {
            "en": en_short + ("*" if is_retro else ""),
            "si": si_short + ("*" if is_retro else ""),
            "is_lagna": False,
        }
        rasi_houses[str(p["house"])].append(marker)
        navamsa_houses[str(nav_house)].append(marker)
        enriched_planets.append({**p, "navamsa_house": nav_house, "is_retro": is_retro})

    return {
        "utc_offset": chart["utc_offset"],
        "lagna": chart["lagna"],
        "nakshatra": chart["nakshatra"],
        "planets": enriched_planets,
        "rasi_houses": rasi_houses,
        "navamsa_houses": navamsa_houses,
        "dasha": dasha,
    }


@app.post("/api/porondam")
def get_porondam(req: PorondamRequest):
    return calculate_porondam(
        req.partner1.model_dump(),
        req.partner2.model_dump(),
        force_inclusive=req.force_inclusive,
    )


@app.post("/api/baby-naming")
def baby_naming(req: BirthRequest):
    return get_baby_naming_guide(
        req.year, req.month, req.day, req.hour, req.minute, req.lat, req.lon
    )


@app.post("/api/check-gana")
def check_gana(req: GanaRequest):
    return analyze_sinhala_name_gana(req.name_sinhala)
