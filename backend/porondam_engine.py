from datetime import datetime
from astro_engine import calculate_kendara, RASI_LIST, NAKSHATRAS

NAKSHATRA_NAMES = [n[0] for n in NAKSHATRAS]
RASI_NAMES = [r[0] for r in RASI_LIST]

# --- 27 NAKSHATRA LOOKUP TABLES (0 = Ashwini ... 26 = Revati) ---
# Gana: 0 = Deva (දේව), 1 = Manushya (මනුෂ්‍ය), 2 = Rakshasa (රාක්ෂ)
GANA_MAP = [
    0, 1, 2, 1, 0, 1, 0, 0, 2,
    2, 1, 1, 0, 2, 0, 2, 0, 2,
    2, 1, 1, 0, 2, 2, 1, 1, 0,
]
GANA_LABELS = ["Deva (දේව)", "Manushya (මනුෂ්‍ය)", "Rakshasa (රාක්ෂ)"]

# Yoni (14 symbolic animals)
YONI_MAP = [
    "Horse", "Elephant", "Sheep", "Serpent", "Serpent", "Dog", "Cat", "Sheep", "Cat",
    "Rat", "Rat", "Cow", "Buffalo", "Tiger", "Buffalo", "Tiger", "Deer", "Deer",
    "Dog", "Monkey", "Mongoose", "Monkey", "Lion", "Horse", "Lion", "Cow", "Elephant",
]
YONI_ENEMIES = {
    frozenset({"Cow", "Tiger"}),
    frozenset({"Elephant", "Lion"}),
    frozenset({"Horse", "Buffalo"}),
    frozenset({"Dog", "Deer"}),
    frozenset({"Rat", "Cat"}),
    frozenset({"Monkey", "Sheep"}),
    frozenset({"Serpent", "Mongoose"}),
}

# Rajju: 0=Pada, 1=Uru, 2=Nabhi, 3=Kantha, 4=Shira
RAJJU_MAP = [
    0, 1, 2, 3, 4, 3, 2, 1, 0,
    0, 1, 2, 3, 4, 3, 2, 1, 0,
    0, 1, 2, 3, 4, 3, 2, 1, 0,
]
RAJJU_LABELS = ["Pada (පාද)", "Uru (ඌරු)", "Nabhi (නාභි)", "Kantha (කණ්ඨ)", "Shira (ශිර)"]

# Vedha opposing pairs (0-indexed)
VEDHA_PAIRS = {
    frozenset({0, 17}), frozenset({1, 16}), frozenset({2, 15}), frozenset({3, 14}),
    frozenset({5, 21}), frozenset({6, 20}), frozenset({7, 19}), frozenset({8, 18}),
    frozenset({9, 26}), frozenset({10, 25}), frozenset({11, 24}), frozenset({12, 23}),
    frozenset({4, 13}), frozenset({13, 22}), frozenset({4, 22}),
}

# Vruksha: Kiri (Milky/Nurturing) vs Hara (Timber/Structured)
VRUKSHA_MAP = [
    "Kiri", "Hara", "Hara", "Kiri", "Hara", "Hara", "Kiri", "Kiri", "Kiri",
    "Hara", "Kiri", "Kiri", "Kiri", "Hara", "Hara", "Kiri", "Hara", "Hara",
    "Hara", "Kiri", "Kiri", "Kiri", "Hara", "Hara", "Kiri", "Kiri", "Kiri",
]

# Pakshi (5 Birds)
PAKSHI_MAP = [
    "Bherunda", "Bherunda", "Bherunda", "Bherunda", "Bherunda",
    "Pingala", "Pingala", "Pingala", "Pingala", "Pingala", "Pingala",
    "Kaka", "Kaka", "Kaka", "Kaka", "Kaka", "Kaka",
    "Kukkuta", "Kukkuta", "Kukkuta", "Kukkuta", "Kukkuta",
    "Mayura", "Mayura", "Mayura", "Mayura", "Mayura",
]
PAKSHI_ENEMIES = {
    frozenset({"Bherunda", "Mayura"}),
    frozenset({"Pingala", "Kaka"}),
    frozenset({"Kaka", "Kukkuta"}),
}

# Bhutha (5 Elements)
BHUTHA_MAP = [
    "Earth", "Earth", "Earth", "Earth", "Earth",
    "Water", "Water", "Water", "Water", "Water", "Water",
    "Fire", "Fire", "Fire", "Fire", "Fire", "Fire",
    "Air", "Air", "Air", "Air", "Air",
    "Ether", "Ether", "Ether", "Ether", "Ether",
]
BHUTHA_CLASH = {frozenset({"Water", "Fire"}), frozenset({"Earth", "Air"})}

# Gothra (7 Sages)
GOTHRA_MAP = [
    "Marichi", "Vasishta", "Angirasa", "Atri", "Pulastya", "Pulaha", "Kratu",
    "Marichi", "Vasishta", "Angirasa", "Atri", "Pulastya", "Pulaha", "Kratu",
    "Marichi", "Vasishta", "Angirasa", "Atri", "Pulastya", "Pulaha", "Kratu",
    "Marichi", "Vasishta", "Angirasa", "Atri", "Pulastya", "Pulaha",
]

# Linga (Nakshatra Energetic Polarity: Masculine/Yang vs Feminine/Yin)
LINGA_MAP = [
    "Yang", "Yin", "Yin", "Yin", "Yin", "Yin", "Yang", "Yang", "Yin",
    "Yin", "Yin", "Yin", "Yang", "Yin", "Yang", "Yin", "Yang", "Yin",
    "Yang", "Yin", "Yin", "Yang", "Yin", "Yang", "Yang", "Yang", "Yin",
]

# Nadi: 0=Adi (Vata), 1=Madhya (Pitta), 2=Antya (Kapha)
NADI_MAP = [
    0, 1, 2, 2, 1, 0, 0, 1, 2,
    2, 1, 0, 0, 1, 2, 2, 1, 0,
    0, 1, 2, 2, 1, 0, 0, 1, 2,
]
NADI_LABELS = ["Adi / Vata (ආදි)", "Madhya / Pitta (මධ්‍ය)", "Antya / Kapha (අන්ත්‍ය)"]

# --- 12 RASI LOOKUP TABLES (0 = Mesha ... 11 = Meena) ---
RASI_LORD = [
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter",
]

# Varna rank: 3=Brahmin, 2=Kshatriya, 1=Vaishya, 0=Shudra
VARNA_RANK = [2, 1, 0, 3, 2, 1, 0, 3, 2, 1, 0, 3]
VARNA_NAMES = {3: "Brahmin", 2: "Kshatriya", 1: "Vaishya", 0: "Shudra"}

# Vashya map: Rasi index -> set of Rasi indices naturally drawn to it
VASHYA_MAP = {
    0: {4, 7},        # Mesha -> Simha, Vrischika
    1: {3, 6},        # Vrishabha -> Kataka, Thula
    2: {5},           # Mithuna -> Kanya
    3: {7, 8},        # Kataka -> Vrischika, Dhanu
    4: {6},           # Simha -> Thula
    5: {2, 11},       # Kanya -> Mithuna, Meena
    6: {5, 9},        # Thula -> Kanya, Makara
    7: {3},           # Vrischika -> Kataka
    8: {11},          # Dhanu -> Meena
    9: {0, 10},       # Makara -> Mesha, Kumbha
    10: {0},          # Kumbha -> Mesha
    11: {9},          # Meena -> Makara
}

# Natural planetary friendships (Naisargika Maitri)
PLANET_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}
PLANET_ENEMIES = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
}

# Weekday lords (Python weekday(): 0=Mon .. 6=Sun)
WEEKDAY_LORDS = ["Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Sun"]
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def get_planet_relation(p1: str, p2: str) -> str:
    if p1 == p2:
        return "Same"
    r1 = "Friend" if p2 in PLANET_FRIENDS[p1] else ("Enemy" if p2 in PLANET_ENEMIES[p1] else "Neutral")
    r2 = "Friend" if p1 in PLANET_FRIENDS[p2] else ("Enemy" if p1 in PLANET_ENEMIES[p2] else "Neutral")
    if r1 == "Friend" and r2 == "Friend":
        return "Best Friends"
    if "Enemy" not in (r1, r2) and "Friend" in (r1, r2):
        return "Friendly"
    if r1 == "Enemy" and r2 == "Enemy":
        return "Enemy"
    return "Neutral"


def evaluate_kuja_dosha(chart: dict) -> dict:
    """Checks Sri Lankan Kuja (Mars/Bhauma) Dosha from Lagna and Moon with standard cancellations."""
    lagna_idx = RASI_NAMES.index(chart["lagna"]["rasi"][0])
    mars = next(p for p in chart["planets"] if p["name"].startswith("Mars"))
    moon = next(p for p in chart["planets"] if p["name"].startswith("Moon"))

    mars_rasi_idx = RASI_NAMES.index(mars["rasi"][0])
    moon_rasi_idx = RASI_NAMES.index(moon["rasi"][0])

    mars_from_lagna = mars["house"]
    mars_from_moon = ((mars_rasi_idx - moon_rasi_idx) % 12) + 1

    dosha_houses = {1, 2, 4, 7, 8, 12}
    from_lagna = mars_from_lagna in dosha_houses
    from_moon = mars_from_moon in dosha_houses

    # Cancellation if Mars is in own sign (Mesha=0, Vrischika=7) or exalted (Makara=9)
    own_or_exalted = mars_rasi_idx in {0, 7, 9}

    has_dosha = (from_lagna or from_moon) and not own_or_exalted
    severity = "None"
    if has_dosha:
        if mars_from_lagna in {7, 8} or mars_from_moon in {7, 8}:
            severity = "Strong"
        else:
            severity = "Moderate"

    return {
        "has_dosha": has_dosha,
        "severity": severity,
        "mars_rasi": mars["rasi"],
        "mars_from_lagna": mars_from_lagna,
        "mars_from_moon": mars_from_moon,
        "cancelled_by_dignity": (from_lagna or from_moon) and own_or_exalted,
    }


def _nak_score_dir(n_from: int, n_to: int) -> float:
    """Nakshatra/Tara count (1..27) -> remainder mod 9."""
    dist = ((n_to - n_from) % 27) + 1
    rem = dist % 9
    # Auspicious Taras: 2 (Sampat), 4 (Kshema), 6 (Sadhana), 8 (Mitra), 0/9 (Parama Mitra)
    if rem in {2, 4, 6, 8, 0}:
        return 1.0
    if rem == 1:  # Janma (same nakshatra)
        return 0.5
    return 0.0  # 3 (Vipat), 5 (Pratyak), 7 (Naidhana)


def _rasi_score_dir(r_from: int, r_to: int) -> float:
    dist = ((r_to - r_from) % 12) + 1
    if dist in {1, 7, 9, 10, 11}:
        return 1.0
    if dist in {3, 4, 5}:
        return 0.5
    return 0.0  # 2/12, 6/8


def calculate_porondam(p1: dict, p2: dict, force_inclusive: bool = False) -> dict:
    """
    Calculates Sri Lankan 20 Porondam + Kuja Dosha for ANY gender combination.
    - Traditional Mode: Auto-enabled when one partner is Female and one is Male (unless force_inclusive=True).
    - Inclusive Mutual Mode: Auto-enabled for Same-Sex, Non-Binary, or custom pairings.
    """
    g1 = p1.get("gender", "other").lower()
    g2 = p2.get("gender", "other").lower()

    is_hetero = ({g1, g2} == {"female", "male"})
    mode = "inclusive" if (force_inclusive or not is_hetero) else "traditional"

    # In Traditional Mode, set anchor A = Female, B = Male per classic Sri Lankan texts
    if mode == "traditional" and g1 == "male" and g2 == "female":
        a_in, b_in = p2, p1
    else:
        a_in, b_in = p1, p2

    chart_a = calculate_kendara(a_in["year"], a_in["month"], a_in["day"], a_in["hour"], a_in["minute"], a_in["lat"], a_in["lon"])
    chart_b = calculate_kendara(b_in["year"], b_in["month"], b_in["day"], b_in["hour"], b_in["minute"], b_in["lat"], b_in["lon"])

    nak_a = NAKSHATRA_NAMES.index(chart_a["nakshatra"]["name_en"])
    nak_b = NAKSHATRA_NAMES.index(chart_b["nakshatra"]["name_en"])

    moon_a = next(p for p in chart_a["planets"] if p["name"].startswith("Moon"))
    moon_b = next(p for p in chart_b["planets"] if p["name"].startswith("Moon"))
    rasi_a = RASI_NAMES.index(moon_a["rasi"][0])
    rasi_b = RASI_NAMES.index(moon_b["rasi"][0])

    dist_ab = ((nak_b - nak_a) % 27) + 1
    dist_ba = ((nak_a - nak_b) % 27) + 1

    factors = []

    def add_factor(num, name_en, name_si, score, detail):
        status = "Suba" if score >= 0.85 else ("Madhyama" if score >= 0.45 else "Asuba")
        factors.append({
            "no": num,
            "name_en": name_en,
            "name_si": name_si,
            "score": round(score, 2),
            "max": 1.0,
            "status": status,
            "detail": detail,
        })

    # 1. Nakshatra (නැකත්)
    if mode == "traditional":
        s1 = _nak_score_dir(nak_a, nak_b)
        d1 = f"Count {dist_ab} from {chart_a['nakshatra']['name_en']} to {chart_b['nakshatra']['name_en']}"
    else:
        s1 = (_nak_score_dir(nak_a, nak_b) + _nak_score_dir(nak_b, nak_a)) / 2.0
        d1 = f"Mutual Tara balance (counts {dist_ab} & {dist_ba})"
    add_factor(1, "Nakshatra (Destiny & Bond)", "නැකත් පොරොන්දම", s1, d1)

    # 2. Gana (ගණ)
    ga, gb = GANA_MAP[nak_a], GANA_MAP[nak_b]
    if ga == gb:
        s2 = 1.0
    elif {ga, gb} == {0, 1}:  # Deva + Manushya
        s2 = 0.75 if mode == "inclusive" else (1.0 if ga == 0 else 0.5)
    elif {ga, gb} == {1, 2}:  # Manushya + Rakshasa
        s2 = 0.5 if mode == "inclusive" else (0.5 if ga == 1 else 0.0)
    else:  # Deva + Rakshasa
        s2 = 0.25 if mode == "inclusive" else (0.5 if ga == 0 else 0.0)
    add_factor(2, "Gana (Temperament)", "ගණ පොරොන්දම", s2, f"{GANA_LABELS[ga]} & {GANA_LABELS[gb]}")

    # 3. Mahendra (මහේන්ද්‍ර)
    mah_set = {4, 7, 10, 13, 16, 19, 22, 25}
    if mode == "traditional":
        s3 = 1.0 if dist_ab in mah_set else 0.0
    else:
        hits = (1 if dist_ab in mah_set else 0) + (1 if dist_ba in mah_set else 0)
        s3 = 1.0 if hits == 2 else (0.75 if hits == 1 else 0.0)
    add_factor(
        3,
        "Mahendra (Prosperity & Growth)" if mode == "inclusive" else "Mahendra (Progeny & Prosperity)",
        "මහේන්ද්‍ර පොරොන්දම",
        s3,
        f"Mutual harmonic distance ({dist_ab} / {dist_ba})" if mode == "inclusive" else f"Nakshatra span: {dist_ab}",
    )

    # 4. Sthree Deerga (ස්ත්‍රී දීර්ඝ)
    if mode == "traditional":
        s4 = 1.0 if dist_ab >= 14 else (0.5 if dist_ab >= 8 else 0.0)
        d4 = f"Span of {dist_ab} Nakshatras (14+ ideal)"
    else:
        best_span = max(dist_ab, dist_ba)
        s4 = 1.0 if best_span >= 14 else (0.5 if best_span >= 9 else 0.0)
        d4 = f"Long-term emotional span: {best_span} Nakshatras"
    add_factor(
        4,
        "Relationship Longevity" if mode == "inclusive" else "Sthree Deerga",
        "ස්ත්‍රී දීර්ඝ පොරොන්දම",
        s4,
        d4,
    )

    # 5. Yoni (යෝනි)
    ya, yb = YONI_MAP[nak_a], YONI_MAP[nak_b]
    if ya == yb:
        s5 = 1.0
    elif frozenset({ya, yb}) in YONI_ENEMIES:
        s5 = 0.0
    else:
        s5 = 0.75
    add_factor(5, "Yoni (Intimacy & Instinct)", "යෝනි පොරොන්දම", s5, f"{ya} & {yb}")

    # 6. Rasi (රාශි)
    if mode == "traditional":
        s6 = _rasi_score_dir(rasi_a, rasi_b)
    else:
        s6 = (_rasi_score_dir(rasi_a, rasi_b) + _rasi_score_dir(rasi_b, rasi_a)) / 2.0
    add_factor(6, "Rasi (Emotional Alignment)", "රාශි පොරොන්දම", s6, f"{RASI_LIST[rasi_a][0]} & {RASI_LIST[rasi_b][0]}")

    # 7. Rasi Adhipathi (රාශ්‍යාධිපති)
    la, lb = RASI_LORD[rasi_a], RASI_LORD[rasi_b]
    rel = get_planet_relation(la, lb)
    s7 = 1.0 if rel in {"Same", "Best Friends", "Friendly"} else (0.5 if rel == "Neutral" else 0.0)
    add_factor(7, "Rasi Adhipathi (Mental Harmony)", "රාශ්‍යාධිපති පොරොන්දම", s7, f"{la} & {lb} ({rel})")

    # 8. Vashya (වශ්‍ය)
    a_attracts_b = rasi_b in VASHYA_MAP[rasi_a]
    b_attracts_a = rasi_a in VASHYA_MAP[rasi_b]
    if a_attracts_b or b_attracts_a or rasi_a == rasi_b:
        s8 = 1.0
        d8 = "Strong magnetic attraction between Moon signs"
    else:
        s8 = 0.5
        d8 = "Balanced / independent attraction"
    add_factor(8, "Vashya (Mutual Attraction)", "වශ්‍ය පොරොන්දම", s8, d8)

    # 9. Rajju (රජ්ජු)
    ra, rb = RAJJU_MAP[nak_a], RAJJU_MAP[nak_b]
    s9 = 1.0 if ra != rb else 0.0
    add_factor(9, "Rajju (Bond Strength & Longevity)", "රජ්ජු පොරොන්දම", s9, f"{RAJJU_LABELS[ra]} & {RAJJU_LABELS[rb]}")

    # 10. Vedha (වේධ)
    is_vedha = frozenset({nak_a, nak_b}) in VEDHA_PAIRS
    s10 = 0.0 if is_vedha else 1.0
    add_factor(10, "Vedha (Obstacle Check)", "වේධ පොරොන්දම", s10, "Vedha clash detected" if is_vedha else "Clear — no Vedha clash")

    # 11. Vruksha (වෘක්ෂ)
    va, vb = VRUKSHA_MAP[nak_a], VRUKSHA_MAP[nak_b]
    if va == "Kiri" and vb == "Kiri":
        s11 = 1.0
    elif "Kiri" in (va, vb):
        s11 = 0.75
    else:
        s11 = 0.25 if mode == "inclusive" else 0.0
    add_factor(
        11,
        "Vruksha (Vitality & Nurturing)" if mode == "inclusive" else "Vruksha (Fertility & Vitality)",
        "වෘක්ෂ පොරොන්දම",
        s11,
        f"{va} & {vb}",
    )

    # 12. Ayusha (ආයුෂ)
    ayu_a = (nak_a * 2 + 1) % 7
    ayu_b = (nak_b * 2 + 1) % 7
    if mode == "traditional":
        s12 = 1.0 if ayu_b >= ayu_a else 0.5
    else:
        s12 = 1.0 if abs(ayu_a - ayu_b) <= 2 else 0.5
    add_factor(12, "Ayusha (Life-Span Harmony)", "ආයුෂ පොරොන්දම", s12, "Balanced life-cycle rhythm")

    # 13. Pakshi (පක්ෂි)
    pa, pb = PAKSHI_MAP[nak_a], PAKSHI_MAP[nak_b]
    if pa == pb:
        s13 = 1.0
    elif frozenset({pa, pb}) in PAKSHI_ENEMIES:
        s13 = 0.0
    else:
        s13 = 0.75
    add_factor(13, "Pakshi (Mindset Compatibility)", "පක්ෂි පොරොන්දම", s13, f"{pa} & {pb}")

    # 14. Bhutha (භූත)
    ba, bb = BHUTHA_MAP[nak_a], BHUTHA_MAP[nak_b]
    if ba == bb:
        s14 = 1.0
    elif frozenset({ba, bb}) in BHUTHA_CLASH:
        s14 = 0.0
    else:
        s14 = 0.75
    add_factor(14, "Bhutha (Elemental Harmony)", "භූත පොරොන්දම", s14, f"{ba} & {bb}")

    # 15. Gothra (ගෝත්‍ර)
    goa, gob = GOTHRA_MAP[nak_a], GOTHRA_MAP[nak_b]
    s15 = 1.0 if goa != gob else 0.5
    add_factor(15, "Gothra (Lineage & Diversity)", "ගෝත්‍ර පොරොන්දම", s15, f"{goa} & {gob}")

    # 16. Varna (වර්ණ)
    vra, vrb = VARNA_RANK[rasi_a], VARNA_RANK[rasi_b]
    if mode == "traditional":
        s16 = 1.0 if vrb >= vra else 0.5
    else:
        s16 = 1.0 if abs(vra - vrb) <= 1 else 0.5
    add_factor(
        16,
        "Varna (Mutual Respect & Values)" if mode == "inclusive" else "Varna (Social Compatibility)",
        "වර්ණ පොරොන්දම",
        s16,
        f"{VARNA_NAMES[vra]} & {VARNA_NAMES[vrb]}",
    )

    # 17. Linga (ලිංග)
    lia, lib = LINGA_MAP[nak_a], LINGA_MAP[nak_b]
    if mode == "traditional":
        s17 = 1.0 if (lia == "Yin" and lib == "Yang") else (0.5 if lia == lib else 0.0)
        d17 = f"{lia} (Female chart) & {lib} (Male chart)"
    else:
        s17 = 1.0 if lia != lib else 0.75
        d17 = f"Energetic polarity: {lia} & {lib} ({'Complementary' if lia != lib else 'Mirrored'})"
    add_factor(
        17,
        "Energetic Polarity (Yin/Yang)" if mode == "inclusive" else "Linga (Gender Harmony)",
        "ලිංග පොරොන්දම",
        s17,
        d17,
    )

    # 18. Nadi (නාඩි)
    na, nb = NADI_MAP[nak_a], NADI_MAP[nak_b]
    if na != nb:
        s18 = 1.0
        d18 = f"{NADI_LABELS[na]} & {NADI_LABELS[nb]} (Different — Ideal)"
    elif rasi_a != rasi_b:
        s18 = 0.5
        d18 = f"Same Nadi ({NADI_LABELS[na]}), softened by different Moon Rasis"
    else:
        s18 = 0.0
        d18 = f"Same Nadi ({NADI_LABELS[na]})"
    add_factor(18, "Nadi (Health & Constitutional Balance)", "නාඩි පොරොන්දම", s18, d18)

    # 19. Dina (දින)
    wd_a = datetime(a_in["year"], a_in["month"], a_in["day"]).weekday()
    wd_b = datetime(b_in["year"], b_in["month"], b_in["day"]).weekday()
    wd_rel = get_planet_relation(WEEKDAY_LORDS[wd_a], WEEKDAY_LORDS[wd_b])
    s19 = 1.0 if wd_rel in {"Same", "Best Friends", "Friendly"} else (0.5 if wd_rel == "Neutral" else 0.0)
    add_factor(19, "Dina (Daily Rhythm & Luck)", "දින පොරොන්දම", s19, f"{WEEKDAY_NAMES[wd_a]} & {WEEKDAY_NAMES[wd_b]} ({wd_rel})")

    # 20. Graha (ග්‍රහ) — Lagna Lord Harmony
    lag_lord_a = RASI_LORD[RASI_NAMES.index(chart_a["lagna"]["rasi"][0])]
    lag_lord_b = RASI_LORD[RASI_NAMES.index(chart_b["lagna"]["rasi"][0])]
    g_rel = get_planet_relation(lag_lord_a, lag_lord_b)
    s20 = 1.0 if g_rel in {"Same", "Best Friends", "Friendly"} else (0.5 if g_rel == "Neutral" else 0.0)
    add_factor(20, "Graha (Lagna Planetary Harmony)", "ග්‍රහ පොරොන්දම", s20, f"Lagna lords {lag_lord_a} & {lag_lord_b} ({g_rel})")

    # --- KUJA DOSHA CHECK ---
    kuja_a = evaluate_kuja_dosha(chart_a)
    kuja_b = evaluate_kuja_dosha(chart_b)
    if kuja_a["has_dosha"] and kuja_b["has_dosha"]:
        kuja_verdict = "Balanced (Cancelled) — Both partners carry Kuja Dosha, which neutralizes its negative impact."
        kuja_status = "Suba"
    elif not kuja_a["has_dosha"] and not kuja_b["has_dosha"]:
        kuja_verdict = "Clear — Neither chart shows active Kuja Dosha."
        kuja_status = "Suba"
    else:
        kuja_verdict = "Unmatched Kuja Dosha — One partner carries active Kuja Dosha. Full chart Dosha cancellation & remedies recommended."
        kuja_status = "Asuba"

    total_score = round(sum(f["score"] for f in factors), 1)
    pct = round((total_score / 20.0) * 100)

    if pct >= 70 and kuja_status == "Suba":
        overall = "Excellent Match (ඉතා සුබයි)"
    elif pct >= 55:
        overall = "Good / Compatible Match (සුබයි)"
    elif pct >= 45:
        overall = "Average — Review Planetary Chart (මධ්‍යමයි)"
    else:
        overall = "Challenging — Detailed Astrologer Review Advised (විමසා බැලිය යුතුයි)"

    return {
        "mode": mode,
        "mode_label": "Inclusive Mutual Mode (All Genders)" if mode == "inclusive" else "Traditional Mode (Female → Male)",
        "total_score": total_score,
        "max_score": 20,
        "percentage": pct,
        "overall_verdict": overall,
        "partner1": {
            "name": a_in.get("name") or "Partner 1",
            "gender": a_in.get("gender", "other"),
            "lagna": chart_a["lagna"]["rasi"],
            "moon_rasi": moon_a["rasi"],
            "nakshatra": chart_a["nakshatra"],
            "kuja": kuja_a,
        },
        "partner2": {
            "name": b_in.get("name") or "Partner 2",
            "gender": b_in.get("gender", "other"),
            "lagna": chart_b["lagna"]["rasi"],
            "moon_rasi": moon_b["rasi"],
            "nakshatra": chart_b["nakshatra"],
            "kuja": kuja_b,
        },
        "kuja_summary": {
            "status": kuja_status,
            "verdict": kuja_verdict,
        },
        "factors": factors,
    }
