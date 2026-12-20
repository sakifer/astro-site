import ctypes
from datetime import datetime, timedelta
from swisseph_ffi import (
    SwissEph,
    SE_GREG_CAL,
    SE_SIDM_LAHIRI,
    SEFLG_MOSEPH,
    SEFLG_SIDEREAL,
    SEFLG_SPEED,
    SE_MOON,
)
from astro_engine import get_sri_lanka_utc_offset, calculate_kendara, NAKSHATRAS

# Vimshottari 120-year sequence: (English, Sinhala, Years)
DASHA_SEQUENCE = [
    ("Ketu", "කේතු", 7),
    ("Venus", "ශුක්‍ර", 20),
    ("Sun", "රවි", 6),
    ("Moon", "චන්ද්‍ර", 10),
    ("Mars", "කුජ", 7),
    ("Rahu", "රාහු", 18),
    ("Jupiter", "ගුරු", 16),
    ("Saturn", "ශනි", 19),
    ("Mercury", "බුධ", 17),
]

DAYS_PER_YEAR = 365.2425

# Traditional Sri Lankan Ashta Gana (First 3 syllables: L = Laghu/Short, G = Guru/Long)
ASHTA_GANA = {
    "GGG": {
        "name_en": "Bhumi Gana (Ma)",
        "name_si": "භූමි ගණය (ම ගණය)",
        "planet": "Mercury (බුධ)",
        "status": "Suba",
        "effect": "Victory, stability, and overcoming challenges (ජය / ස්ථාවරත්වය)",
    },
    "LLL": {
        "name_en": "Deva Gana (Na)",
        "name_si": "දේව ගණය (න ගණය)",
        "planet": "Jupiter (ගුරු)",
        "status": "Suba",
        "effect": "Longevity, dignity, and divine blessings (ආයුෂ / තේජස)",
    },
    "GLL": {
        "name_en": "Chandra Gana (Ba)",
        "name_si": "චන්ද්‍ර ගණය (බ ගණය)",
        "planet": "Moon (සඳු)",
        "status": "Suba",
        "effect": "Fame, peace of mind, and well-being (යසස් / සෙත)",
    },
    "LGG": {
        "name_en": "Jala Gana (Ya)",
        "name_si": "ජල ගණය (ය ගණය)",
        "planet": "Venus (ශුක්‍ර)",
        "status": "Suba",
        "effect": "Growth, prosperity, and fortune (වෘද්ධි / ආයු සම්පත්තිය)",
    },
    "LGL": {
        "name_en": "Surya Gana (Ja)",
        "name_si": "සූර්ය ගණය (ජ ගණය)",
        "planet": "Sun (රවි)",
        "status": "Asuba",
        "effect": "Health strain or fatigue — traditionally avoided (රෝග / පීඩා)",
    },
    "GLG": {
        "name_en": "Agni Gana (Ra)",
        "name_si": "අග්නි ගණය (ර ගණය)",
        "planet": "Mars (කුජ)",
        "status": "Asuba",
        "effect": "Loss or conflict — traditionally avoided (නෂ්ට / ගැටුම්)",
    },
    "LLG": {
        "name_en": "Vayu Gana (Sa)",
        "name_si": "වායු ගණය (ස ගණය)",
        "planet": "Saturn (ශනි)",
        "status": "Asuba",
        "effect": "Instability or hardship — traditionally avoided (අස්ථාවරත්වය / අපල)",
    },
    "GGL": {
        "name_en": "Akasha Gana (Tha)",
        "name_si": "ආකාශ ගණය (ත ගණය)",
        "planet": "Rahu (රාහු)",
        "status": "Asuba",
        "effect": "Financial obstacles or loss — traditionally avoided (ධන හානි / බාධක)",
    },
}

# Starter curated Sinhala baby names (Gana-verified)
STARTER_BABY_NAMES = [
    {"si": "අමාශා", "en": "Amasha", "gender": "girl", "meaning": "Immortal, graceful"},
    {"si": "අනුහස්", "en": "Anuhas", "gender": "boy", "meaning": "Miraculous power"},
    {"si": "අවිශ්ක", "en": "Avishka", "gender": "neutral", "meaning": "Manifested, radiant"},
    {"si": "චාමර", "en": "Chamara", "gender": "boy", "meaning": "Royal emblem, gentle breeze"},
    {"si": "චමෝදි", "en": "Chamodi", "gender": "girl", "meaning": "Joyful, cheerful"},
    {"si": "දේවානී", "en": "Devani", "gender": "girl", "meaning": "Divine radiance"},
    {"si": "දිනෙත්", "en": "Dineth", "gender": "boy", "meaning": "Eyes like the sun"},
    {"si": "ගිහානි", "en": "Gihani", "gender": "girl", "meaning": "Bright, auspicious"},
    {"si": "හසාරා", "en": "Hasara", "gender": "girl", "meaning": "Stream of smiles"},
    {"si": "හිරුණ", "en": "Hiruna", "gender": "boy", "meaning": "Rays of the sun"},
    {"si": "ඉසුරු", "en": "Isuru", "gender": "neutral", "meaning": "Prosperity, wealth"},
    {"si": "ජනිඳු", "en": "Janindu", "gender": "boy", "meaning": "Leader of the people"},
    {"si": "කවිඳු", "en": "Kavindu", "gender": "boy", "meaning": "Chief of poets"},
    {"si": "කවිශා", "en": "Kavisha", "gender": "neutral", "meaning": "Poetic, expressive"},
    {"si": "ලක්මාලී", "en": "Lakmali", "gender": "girl", "meaning": "Garland of fortune"},
    {"si": "ලිහිණි", "en": "Lihini", "gender": "girl", "meaning": "Graceful seabird"},
    {"si": "මලිති", "en": "Malithi", "gender": "girl", "meaning": "Jasmine blossom"},
    {"si": "මිනුර", "en": "Minura", "gender": "boy", "meaning": "Melodious, pleasant"},
    {"si": "නෙතුමි", "en": "Nethumi", "gender": "girl", "meaning": "Beautiful eyes"},
    {"si": "නිම්සර", "en": "Nimsara", "gender": "neutral", "meaning": "Boundless essence"},
    {"si": "ඔශාදි", "en": "Oshadi", "gender": "girl", "meaning": "Healing herb, moonlight"},
    {"si": "පවනි", "en": "Pavani", "gender": "girl", "meaning": "Pure, gentle breeze"},
    {"si": "පසිඳු", "en": "Pasindu", "gender": "boy", "meaning": "Renowned, famous"},
    {"si": "රවිඳු", "en": "Ravindu", "gender": "boy", "meaning": "Lord of the sun"},
    {"si": "රුවිනි", "en": "Ruwini", "gender": "girl", "meaning": "Graceful beauty"},
    {"si": "සඳුනි", "en": "Sanduni", "gender": "girl", "meaning": "Moonlight"},
    {"si": "සවිඳු", "en": "Savindu", "gender": "boy", "meaning": "Strong, radiant"},
    {"si": "තරංගා", "en": "Tharanga", "gender": "neutral", "meaning": "Gentle waves"},
    {"si": "තිසර", "en": "Thisara", "gender": "neutral", "meaning": "Graceful swan"},
    {"si": "උමයංගනා", "en": "Umayangana", "gender": "girl", "meaning": "Noble, serene"},
    {"si": "විහඟ", "en": "Vihanga", "gender": "boy", "meaning": "Free bird, soaring spirit"},
    {"si": "යසිරු", "en": "Yasiru", "gender": "boy", "meaning": "Filled with glory"},
    {"si": "යෙනුලි", "en": "Yenuli", "gender": "girl", "meaning": "Gentle and bright"},
]


def _get_exact_moon_longitude(year: int, month: int, day: int, hour: int, minute: int) -> float:
    swe = SwissEph()
    swe.swe_set_sid_mode(SE_SIDM_LAHIRI, 0.0, 0.0)
    utc_offset = get_sri_lanka_utc_offset(year, month, day, hour, minute)
    ut_hour = (hour + minute / 60.0) - utc_offset
    jd_ut = swe.swe_julday(year, month, day, ut_hour, SE_GREG_CAL)

    xx = (ctypes.c_double * 6)()
    serr = ctypes.create_string_buffer(256)
    swe.swe_calc_ut(jd_ut, SE_MOON, SEFLG_SIDEREAL | SEFLG_MOSEPH | SEFLG_SPEED, xx, serr)
    return xx[0] % 360.0


def _format_ymd(total_years: float) -> str:
    years = int(total_years)
    rem_months = (total_years - years) * 12
    months = int(rem_months)
    days = int(round((rem_months - months) * 30.4375))
    return f"{years}y {months}m {days}d"


def calculate_vimshottari_dasha(year: int, month: int, day: int, hour: int, minute: int) -> dict:
    """Calculates exact birth Dasha balance, current active Dasha, and full 120-year timeline."""
    moon_lon = _get_exact_moon_longitude(year, month, day, hour, minute)
    nak_span = 360.0 / 27.0
    nak_idx = int(moon_lon / nak_span) % 27
    elapsed_frac = (moon_lon % nak_span) / nak_span
    remaining_frac = 1.0 - elapsed_frac

    start_lord_idx = nak_idx % 9
    birth_dt = datetime(year, month, day, hour, minute)
    now = datetime.now()

    first_lord_en, first_lord_si, first_years = DASHA_SEQUENCE[start_lord_idx]
    balance_years = first_years * remaining_frac

    # Theoretical start of the birth Mahadasha (before birth)
    cursor_dt = birth_dt - timedelta(days=elapsed_frac * first_years * DAYS_PER_YEAR)

    mahadashas = []
    current_maha = None
    current_antar = None

    for step in range(9):
        m_idx = (start_lord_idx + step) % 9
        m_en, m_si, m_years = DASHA_SEQUENCE[m_idx]
        m_start = cursor_dt
        m_end = m_start + timedelta(days=m_years * DAYS_PER_YEAR)

        # Build the 9 Antardashas inside this Mahadasha
        antardashas = []
        a_cursor = m_start
        for a_step in range(9):
            a_idx = (m_idx + a_step) % 9
            a_en, a_si, a_years = DASHA_SEQUENCE[a_idx]
            a_dur_days = (m_years * a_years / 120.0) * DAYS_PER_YEAR
            a_start = a_cursor
            a_end = a_start + timedelta(days=a_dur_days)
            a_cursor = a_end

            # Skip Antardashas that ended before birth
            if a_end <= birth_dt:
                continue
            disp_a_start = max(a_start, birth_dt)
            is_a_active = disp_a_start <= now < a_end
            a_obj = {
                "lord_en": a_en,
                "lord_si": a_si,
                "start": disp_a_start.strftime("%Y-%m-%d"),
                "end": a_end.strftime("%Y-%m-%d"),
                "is_current": is_a_active,
            }
            if is_a_active:
                current_antar = a_obj
            antardashas.append(a_obj)

        disp_m_start = max(m_start, birth_dt)
        is_m_active = disp_m_start <= now < m_end
        m_obj = {
            "lord_en": m_en,
            "lord_si": m_si,
            "years": m_years,
            "start": disp_m_start.strftime("%Y-%m-%d"),
            "end": m_end.strftime("%Y-%m-%d"),
            "is_current": is_m_active,
            "antardashas": antardashas,
        }
        if is_m_active:
            current_maha = m_obj
        mahadashas.append(m_obj)
        cursor_dt = m_end

    return {
        "birth_dasha_lord": f"{first_lord_en} ({first_lord_si})",
        "birth_balance": _format_ymd(balance_years),
        "current_mahadasha": current_maha,
        "current_antardasha": current_antar,
        "timeline": mahadashas,
    }


# --- SINHALA UNICODE SYLLABLE & ASHTA GANA PARSER ---
SHORT_INDEP_VOWELS = set("අඇඉඋඍඑඔ")
LONG_INDEP_VOWELS = set("ආඈඊඌඎඒඓඕඖ")
SHORT_VOWEL_SIGNS = {"\u0DD0", "\u0DD2", "\u0DD4", "\u0DD8", "\u0DD9", "\u0DDC"}
LONG_VOWEL_SIGNS = {
    "\u0DCF", "\u0DD1", "\u0DD3", "\u0DD6", "\u0DDA",
    "\u0DDB", "\u0DDD", "\u0DDE", "\u0DF2", "\u0DF3",
}
HEAVY_MODIFIERS = {"\u0D82", "\u0D83"}  # Anusvara (ං), Visarga (ඃ)
HAL = "\u0DCA"
ZWJ = "\u200D"


def _is_sinhala_consonant(ch: str) -> bool:
    return "\u0D9A" <= ch <= "\u0DC6"


def parse_sinhala_syllables(name: str) -> list:
    """Breaks a Sinhala Unicode name into prosodic syllables with Laghu (L) / Guru (G) weights."""
    cleaned = "".join(ch for ch in name.strip() if not ch.isspace())
    syllables = []
    i = 0
    n = len(cleaned)

    while i < n:
        ch = cleaned[i]

        # Independent vowels
        if ch in SHORT_INDEP_VOWELS or ch in LONG_INDEP_VOWELS:
            weight = "G" if ch in LONG_INDEP_VOWELS else "L"
            text = ch
            i += 1
            while i < n and cleaned[i] in HEAVY_MODIFIERS:
                text += cleaned[i]
                weight = "G"
                i += 1
            syllables.append({"text": text, "weight": weight})
            continue

        # Consonants
        if _is_sinhala_consonant(ch):
            # Case 1: Pure Hal consonant (e.g., ක් in ලක්මාලී) -> closes previous syllable & makes it Guru
            if i + 1 < n and cleaned[i + 1] == HAL:
                is_conjunct = (i + 3 < n and cleaned[i + 2] == ZWJ and _is_sinhala_consonant(cleaned[i + 3]))
                if not is_conjunct:
                    hal_chunk = ch + HAL
                    if syllables:
                        syllables[-1]["text"] += hal_chunk
                        syllables[-1]["weight"] = "G"
                    i += 2
                    continue
                else:
                    # Conjunct onset (e.g., ක්‍ර, ප්‍්‍ය) makes preceding syllable Guru
                    if syllables:
                        syllables[-1]["weight"] = "G"
                    onset = cleaned[i : i + 4]
                    i += 4
            else:
                onset = ch
                i += 1

            # Collect attached vowel signs & anusvara/visarga
            weight = "L"
            text = onset
            while i < n and (
                cleaned[i] in SHORT_VOWEL_SIGNS
                or cleaned[i] in LONG_VOWEL_SIGNS
                or cleaned[i] in HEAVY_MODIFIERS
                or cleaned[i] == HAL
            ):
                m = cleaned[i]
                text += m
                if m in LONG_VOWEL_SIGNS or m in HEAVY_MODIFIERS or m == HAL:
                    weight = "G"
                i += 1

            syllables.append({"text": text, "weight": weight})
            continue

        # Skip non-Sinhala characters
        i += 1

    return syllables


def analyze_sinhala_name_gana(name_sinhala: str) -> dict:
    syllables = parse_sinhala_syllables(name_sinhala)
    if len(syllables) < 3:
        return {
            "valid": False,
            "error": "Please enter a Sinhala Unicode name with at least 3 syllables (e.g., චාමර, දේවානී, තරංගා, සඳුනි).",
            "syllables": syllables,
        }

    first_three = syllables[:3]
    pattern = "".join(s["weight"] for s in first_three)
    gana_info = ASHTA_GANA[pattern]

    return {
        "valid": True,
        "name": name_sinhala.strip(),
        "syllables": syllables,
        "first_three": first_three,
        "pattern": pattern,
        "pattern_sinhala": " - ".join("ගුරු" if s["weight"] == "G" else "ලඝු" for s in first_three),
        "gana": gana_info,
    }


def get_baby_naming_guide(year: int, month: int, day: int, hour: int, minute: int, lat: float, lon: float) -> dict:
    chart = calculate_kendara(year, month, day, hour, minute, lat, lon)
    nak = chart["nakshatra"]
    moon = next(p for p in chart["planets"] if p["name"].startswith("Moon"))

    # Extract raw Sinhala syllable prefixes from Nakshatra letters (e.g., "නා (Na)" -> "න")
    pada_letter_raw = nak["baby_letter"].split(" ")[0]
    pada_base_char = pada_letter_raw[0]
    all_base_chars = {item.split(" ")[0][0] for item in nak["all_letters"]}

    matched_names = []
    other_suba_names = []
    for item in STARTER_BABY_NAMES:
        analysis = analyze_sinhala_name_gana(item["si"])
        enriched = {
            **item,
            "gana_si": analysis["gana"]["name_si"] if analysis["valid"] else "-",
            "gana_status": analysis["gana"]["status"] if analysis["valid"] else "-",
            "pattern": analysis["pattern"] if analysis["valid"] else "-",
            "exact_pada_match": item["si"].startswith(pada_base_char),
        }
        if item["si"][0] in all_base_chars:
            matched_names.append(enriched)
        elif enriched["gana_status"] == "Suba":
            other_suba_names.append(enriched)

    # Sort exact Pada matches first
    matched_names.sort(key=lambda x: (not x["exact_pada_match"], x["gana_status"] != "Suba"))

    return {
        "lagna": chart["lagna"]["rasi"],
        "moon_rasi": moon["rasi"],
        "nakshatra": nak,
        "recommended_names": matched_names,
        "sample_suba_names": other_suba_names[:10],
    }
