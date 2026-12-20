import ctypes
import sys
from datetime import datetime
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

# Ensure Sinhala Unicode prints cleanly in Windows PowerShell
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

# 27 Nakshatras with (English, Sinhala, [Pada 1, Pada 2, Pada 3, Pada 4] starting sounds)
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

PLANETS = [
    ("Sun (රවි)", SE_SUN),
    ("Moon (චන්ද්‍ර)", SE_MOON),
    ("Mars (කුජ)", SE_MARS),
    ("Mercury (බුධ)", SE_MERCURY),
    ("Jupiter (ගුරු)", SE_JUPITER),
    ("Venus (ශුක්‍ර)", SE_VENUS),
    ("Saturn (ශනි)", SE_SATURN),
    ("Rahu (රාහු)", SE_MEAN_NODE),
]


def get_sri_lanka_utc_offset(year: int, month: int, day: int, hour: int, minute: int) -> float:
    """Returns exact historical Sri Lanka UTC offset, including 1996-2006 DST shifts."""
    dt = datetime(year, month, day, hour, minute)
    if datetime(1996, 5, 25, 0, 0) <= dt < datetime(1996, 10, 26, 0, 0):
        return 6.5  # UTC+06:30
    if datetime(1996, 10, 26, 0, 0) <= dt < datetime(2006, 4, 15, 0, 0):
        return 6.0  # UTC+06:00
    return 5.5      # Standard SLST UTC+05:30


def format_dms(deg_in_sign: float) -> str:
    d = int(deg_in_sign)
    m = int((deg_in_sign - d) * 60)
    return f"{d:02d}° {m:02d}'"


def calculate_kendara(year: int, month: int, day: int, hour: int, minute: int, lat: float, lon: float):
    swe = SwissEph()
    swe.swe_set_sid_mode(SE_SIDM_LAHIRI, 0.0, 0.0)

    # Convert local Sri Lanka time to UT (Universal Time)
    utc_offset = get_sri_lanka_utc_offset(year, month, day, hour, minute)
    ut_hour = (hour + minute / 60.0) - utc_offset
    jd_ut = swe.swe_julday(year, month, day, ut_hour, SE_GREG_CAL)

    flags = SEFLG_SIDEREAL | SEFLG_MOSEPH | SEFLG_SPEED

    # Calculate Lagna (Ascendant)
    cusps = (ctypes.c_double * 13)()
    ascmc = (ctypes.c_double * 10)()
    try:
        swe.swe_houses_ex(jd_ut, flags, lat, lon, ord("W"), cusps, ascmc)
    except TypeError:
        swe.swe_houses_ex(jd_ut, flags, lat, lon, b"W", cusps, ascmc)

    lagna_lon = ascmc[0] % 360.0
    lagna_sign = int(lagna_lon // 30)
    lagna_navamsa = int(lagna_lon / (30.0 / 9.0)) % 12

    # Calculate Planets
    xx = (ctypes.c_double * 6)()
    serr = ctypes.create_string_buffer(256)
    planet_positions = []
    moon_lon = 0.0
    rahu_lon = 0.0

    for name, planet_id in PLANETS:
        swe.swe_calc_ut(jd_ut, planet_id, flags, xx, serr)
        p_lon = xx[0] % 360.0
        speed = xx[3]
        if planet_id == SE_MOON:
            moon_lon = p_lon
        if planet_id == SE_MEAN_NODE:
            rahu_lon = p_lon

        rasi_idx = int(p_lon // 30)
        nav_idx = int(p_lon / (30.0 / 9.0)) % 12
        house_num = ((rasi_idx - lagna_sign) % 12) + 1
        retro = " (R)" if speed < 0 and planet_id not in (SE_SUN, SE_MOON, SE_MEAN_NODE) else ""

        planet_positions.append({
            "name": name + retro,
            "rasi": RASI_LIST[rasi_idx],
            "degree": format_dms(p_lon % 30),
            "house": house_num,
            "navamsa": RASI_LIST[nav_idx],
        })

    # Ketu is always exactly 180 degrees opposite Rahu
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

    # Nakshatra & Pada from Moon's sidereal longitude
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
    # --- TEST BIRTH DETAILS (Edit these to test a real Sri Lankan horoscope!) ---
    YEAR, MONTH, DAY = 1995, 5, 15
    HOUR, MINUTE = 8, 30            # 24-hour format (e.g., 14, 15 for 2:15 PM)
    LAT, LON = 6.9271, 79.8612      # Colombo coordinates

    chart = calculate_kendara(YEAR, MONTH, DAY, HOUR, MINUTE, LAT, LON)

    print("=" * 65)
    print(f"Birth: {YEAR}-{MONTH:02d}-{DAY:02d} {HOUR:02d}:{MINUTE:02d} (UTC+{chart['utc_offset']})")
    print(f"Lagna (ලග්නය): {chart['lagna']['rasi'][0]} / {chart['lagna']['rasi'][1]} ({chart['lagna']['degree']})")
    print(f"Lagna Navamsa:  {chart['lagna']['navamsa'][0]} / {chart['lagna']['navamsa'][1]}")
    print(f"Nakshatra:      {chart['nakshatra']['name_en']} ({chart['nakshatra']['name_si']}) - Pada {chart['nakshatra']['pada']}")
    print(f"Baby Letter:    {chart['nakshatra']['baby_letter']}")
    print("=" * 65)
    print(f"{'Planet':<20} | {'Rasi (D-1)':<14} | {'Deg':<8} | {'House':<5} | {'Navamsa (D-9)'}")
    print("-" * 65)
    for p in chart["planets"]:
        print(f"{p['name']:<20} | {p['rasi'][0]:<14} | {p['degree']:<8} | {p['house']:<5} | {p['navamsa'][0]}")
