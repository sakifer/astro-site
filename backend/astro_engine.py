import ctypes
import sys
from datetime import datetime

# Auto-select native pysweph on Linux/Render, or swisseph-ffi on Windows
try:
    import swisseph as _swe
    ACTIVE_ENGINE = "pysweph"
except ImportError:
    from swisseph_ffi import (
        SwissEph,
        SE_GREG_CAL,
        SE_SIDM_LAHIRI,
        SEFLG_MOSEPH,
        SEFLG_SIDEREAL,
        SEFLG_SPEED,
        SE_SUN,
        SE_MOON,
        SE_MERCURY,
        SE_VENUS,
        SE_MARS,
        SE_JUPITER,
        SE_SATURN,
        SE_MEAN_NODE,
    )
    ACTIVE_ENGINE = "swisseph-ffi"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RASI_LIST = [
    ("Mesha", "මේෂ"),
    ("Vrishabha", "වෘෂභ"),
    ("Mithuna", "මිථුන"),
    ("Kataka", "කටක"),
    ("Simha", "සිංහ"),
    ("Kanya", "කන්‍යා"),
    ("Thula", "තුලා"),
    ("Vrischika", "වෘශ්චික"),
    ("Dhanu", "ධනු"),
    ("Makara", "මකර"),
    ("Kumbha", "කුම්භ"),
    ("Meena", "මීන"),
]

NAKSHATRAS = [
    ("Ashwini", "අස්විද", ["චු (Chu)", "චෙ (Che)", "චො (Cho)", "ලා (La)"]),
    ("Bharani", "බෙරණ", ["ලි (Li)", "ලු (Lu)", "ලෙ (Le)", "ලො (Lo)"]),
    ("Krittika", "කැති", ["අ (A)", "ඉ (I)", "උ (U)", "එ (E)"]),
    ("Rohini", "රෙහෙණ", ["ඔ (O)", "වා (Va)", "වි (Vi)", "වු (Vu)"]),
    ("Mrigashira", "මුවසිරස", ["වෙ (Ve)", "වො (Vo)", "කා (Ka)", "කි (Ki)"]),
    ("Ardra", "අද", ["කු (Ku)", "ඝ (Gha)", "ඞ (Ng)", "ඡ (Chha)"]),
    ("Punarvasu", "පුනාවස", ["කෙ (Ke)", "කො (Ko)", "හා (Ha)", "හි (Hi)"]),
    ("Pushya", "පුෂ", ["හු (Hu)", "හෙ (He)", "හො (Ho)", "ඩා (Da)"]),
    ("Ashlesha", "අස්ලිස", ["ඩි (Di)", "ඩු (Du)", "ඩෙ (De)", "ඩො (Do)"]),
    ("Magha", "මා", ["මා (Ma)", "මි (Mi)", "මු (Mu)", "මෙ (Me)"]),
    ("Purva Phalguni", "පුවපල්", ["මො (Mo)", "ටා (Ta)", "ටි (Ti)", "ටු (Tu)"]),
    ("Uttara Phalguni", "උත්‍රපල්", ["ටෙ (Te)", "ටො (To)", "පා (Pa)", "පි (Pi)"]),
    ("Hasta", "හත", ["පු (Pu)", "ෂ (Sha)", "ණ (Na)", "ඨ (Tha)"]),
    ("Chitra", "සිත", ["පෙ (Pe)", "පො (Po)", "රා (Ra)", "රි (Ri)"]),
    ("Swati", "සා", ["රු (Ru)", "රෙ (Re)", "රො (Ro)", "තා (Ta)"]),
    ("Vishakha", "විසා", ["ති (Ti)", "තු (Tu)", "තෙ (Te)", "තො (To)"]),
    ("Anuradha", "අනුර", ["නා (Na)", "නි (Ni)", "නු (Nu)", "නෙ (Ne)"]),
    ("Jyeshtha", "දෙට", ["නො (No)", "යා (Ya)", "යි (Yi)", "යු (Yu)"]),
    ("Mula", "මුල", ["යෙ (Ye)", "යො (Yo)", "භා (Bha)", "භි (Bhi)"]),
    ("Purva Ashadha", "පුවසල", ["භු (Bhu)", "ධ (Dha)", "ඵ (Pha)", "ඪ (Dha)"]),
    ("Uttara Ashadha", "උත්‍රසල", ["භෙ (Bhe)", "භො (Bho)", "ජා (Ja)", "ජි (Ji)"]),
    ("Shravana", "සුවණ", ["ජු (Ju)", "ජෙ (Je)", "ජො (Jo)", "ඛා (Kha)"]),
    ("Dhanishta", "දෙනට", ["ගා (Ga)", "ගි (Gi)", "ගු (Gu)", "ගෙ (Ge)"]),
    ("Shatabhisha", "සියාවස", ["ගො (Go)", "සා (Sa)", "සි (Si)", "සු (Su)"]),
    ("Purva Bhadrapada", "පුවපුටුප", ["සෙ (Se)", "සො (So)", "දා (Da)", "දි (Di)"]),
    ("Uttara Bhadrapada", "උත්‍රපුටුප", ["දු (Du)", "ථ (Tha)", "ඣ (Jha)", "ඤ (Nya)"]),
    ("Revati", "රේවතී", ["දෙ (De)", "දො (Do)", "චා (Cha)", "චි (Chi)"]),
]

PLANET_META = [
    ("sun", "Sun (රවි)"),
    ("moon", "Moon (චන්ද්‍ර)"),
    ("mars", "Mars (කුජ)"),
    ("mercury", "Mercury (බුධ)"),
    ("jupiter", "Jupiter (ගුරු)"),
    ("venus", "Venus (ශුක්‍ර)"),
    ("saturn", "Saturn (ශනි)"),
    ("rahu", "Rahu (රාහු)"),
]


def get_sri_lanka_utc_offset(year: int, month: int, day: int, hour: int, minute: int) -> float:
    """Returns exact historical Sri Lanka UTC offset, including 1996-2006 DST shifts."""
    dt = datetime(year, month, day, hour, minute)
    if datetime(1996, 5, 25, 0, 0) <= dt < datetime(1996, 10, 26, 0, 0):
        return 6.5
    if datetime(1996, 10, 26, 0, 0) <= dt < datetime(2006, 4, 15, 0, 0):
        return 6.0
    return 5.5


def format_dms(deg_in_sign: float) -> str:
    d = int(deg_in_sign)
    m = int((deg_in_sign - d) * 60)
    return f"{d:02d}° {m:02d}'"


def _compute_raw_positions(year: int, month: int, day: int, hour: int, minute: int, lat: float, lon: float):
    utc_offset = get_sri_lanka_utc_offset(year, month, day, hour, minute)
    ut_hour = (hour + minute / 60.0) - utc_offset

    if ACTIVE_ENGINE == "pysweph":
        _swe.set_sid_mode(_swe.SIDM_LAHIRI, 0.0, 0.0)
        jd_ut = _swe.julday(year, month, day, ut_hour, _swe.GREG_CAL)
        flags = _swe.FLG_SIDEREAL | _swe.FLG_MOSEPH | _swe.FLG_SPEED

        _, ascmc = _swe.houses_ex(jd_ut, lat, lon, b"W", flags)
        lagna_lon = ascmc[0] % 360.0

        id_map = {
            "sun": _swe.SUN,
            "moon": _swe.MOON,
            "mars": _swe.MARS,
            "mercury": _swe.MERCURY,
            "jupiter": _swe.JUPITER,
            "venus": _swe.VENUS,
            "saturn": _swe.SATURN,
            "rahu": _swe.MEAN_NODE,
        }
        raw_planets = {}
        for key, pid in id_map.items():
            xx = _swe.calc_ut(jd_ut, pid, flags)[0]
            raw_planets[key] = (xx[0] % 360.0, xx[3])

        return utc_offset, lagna_lon, raw_planets

    # Fallback: swisseph-ffi (Windows local development)
    swe = SwissEph()
    swe.swe_set_sid_mode(SE_SIDM_LAHIRI, 0.0, 0.0)
    jd_ut = swe.swe_julday(year, month, day, ut_hour, SE_GREG_CAL)
    flags = SEFLG_SIDEREAL | SEFLG_MOSEPH | SEFLG_SPEED

    cusps = (ctypes.c_double * 13)()
    ascmc = (ctypes.c_double * 10)()
    try:
        swe.swe_houses_ex(jd_ut, flags, lat, lon, ord("W"), cusps, ascmc)
    except TypeError:
        swe.swe_houses_ex(jd_ut, flags, lat, lon, b"W", cusps, ascmc)
    lagna_lon = ascmc[0] % 360.0

    id_map = {
        "sun": SE_SUN,
        "moon": SE_MOON,
        "mars": SE_MARS,
        "mercury": SE_MERCURY,
        "jupiter": SE_JUPITER,
        "venus": SE_VENUS,
        "saturn": SE_SATURN,
        "rahu": SE_MEAN_NODE,
    }
    xx = (ctypes.c_double * 6)()
    serr = ctypes.create_string_buffer(256)
    raw_planets = {}
    for key, pid in id_map.items():
        swe.swe_calc_ut(jd_ut, pid, flags, xx, serr)
        raw_planets[key] = (xx[0] % 360.0, xx[3])

    return utc_offset, lagna_lon, raw_planets


def get_exact_moon_longitude(year: int, month: int, day: int, hour: int, minute: int) -> float:
    _, _, raw_planets = _compute_raw_positions(year, month, day, hour, minute, 6.9271, 79.8612)
    return raw_planets["moon"][0]


def calculate_kendara(year: int, month: int, day: int, hour: int, minute: int, lat: float, lon: float):
    utc_offset, lagna_lon, raw_planets = _compute_raw_positions(year, month, day, hour, minute, lat, lon)
    lagna_sign = int(lagna_lon // 30)
    lagna_navamsa = int(lagna_lon / (30.0 / 9.0)) % 12

    planet_positions = []
    for key, label in PLANET_META:
        p_lon, speed = raw_planets[key]
        rasi_idx = int(p_lon // 30)
        nav_idx = int(p_lon / (30.0 / 9.0)) % 12
        house_num = ((rasi_idx - lagna_sign) % 12) + 1
        retro = " (R)" if speed < 0 and key not in ("sun", "moon", "rahu") else ""

        planet_positions.append({
            "name": label + retro,
            "rasi": RASI_LIST[rasi_idx],
            "degree": format_dms(p_lon % 30),
            "house": house_num,
            "navamsa": RASI_LIST[nav_idx],
        })

    rahu_lon = raw_planets["rahu"][0]
    ketu_lon = (rahu_lon + 180.0) % 360.0
    ketu_rasi = int(ketu_lon // 30)
    ketu_nav = int(ketu_lon / (30.0 / 9.0)) % 12
    planet_positions.append({
        "name": "Ketu (කේතු)",
        "rasi": RASI_LIST[ketu_rasi],
        "degree": format_dms(ketu_lon % 30),
        "house": ((ketu_rasi - lagna_sign) % 12) + 1,
        "navamsa": RASI_LIST[ketu_nav],
    })

    moon_lon = raw_planets["moon"][0]
    nak_span = 360.0 / 27.0
    nak_idx = int(moon_lon / nak_span) % 27
    pada = int((moon_lon % nak_span) / (nak_span / 4.0)) + 1
    nak_en, nak_si, aksharas = NAKSHATRAS[nak_idx]

    return {
        "utc_offset": utc_offset,
        "lagna": {
            "rasi": RASI_LIST[lagna_sign],
            "degree": format_dms(lagna_lon % 30),
            "navamsa": RASI_LIST[lagna_navamsa],
        },
        "nakshatra": {
            "name_en": nak_en,
            "name_si": nak_si,
            "pada": pada,
            "baby_letter": aksharas[pada - 1],
            "all_letters": aksharas,
        },
        "planets": planet_positions,
    }


if __name__ == "__main__":
    chart = calculate_kendara(1995, 5, 15, 8, 30, 6.9271, 79.8612)
    print(f"Engine: {ACTIVE_ENGINE} | Lagna: {chart['lagna']['rasi'][0]} {chart['lagna']['degree']} | Nakshatra: {chart['nakshatra']['name_en']}")
