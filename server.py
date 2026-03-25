from fastapi import FastAPI
import swisseph as swe
from datetime import datetime
import os

app = FastAPI()

# ===============================
# 🔥 SET EPHEMERIS PATH (CRITICAL)
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EPHE_PATH = os.path.join(BASE_DIR, "ephe")

swe.set_ephe_path(EPHE_PATH)

print(f"Ephemeris path set to: {EPHE_PATH}")

# ===============================
# PLANETS CONFIG
# ===============================
PLANETS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE,   # North Node
    "Ketu": swe.MEAN_NODE    # Will adjust 180°
}

# ===============================
# UTILS
# ===============================

def get_julian_day(dt):
    return swe.julday(
        dt.year,
        dt.month,
        dt.day,
        dt.hour + dt.minute / 60.0 + dt.second / 3600.0
    )


def normalize(deg):
    """Keep value within 0–360"""
    return deg % 360


# ===============================
# AYANAMSHA
# ===============================

def get_lahiri_ayanamsha(jd):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return swe.get_ayanamsa(jd)


def get_khullar_ayanamsha(jd):
    """
    🔥 Replace offset with your actual Khullar logic later
    """
    lahiri = get_lahiri_ayanamsha(jd)
    offset = 0.1  # placeholder (IMPORTANT: refine this)
    return lahiri + offset


# ===============================
# MAIN API
# ===============================

@app.get("/planets")
def get_planets():
    now = datetime.utcnow()

    jd = get_julian_day(now)
    ayanamsha = get_khullar_ayanamsha(jd)

    result = {}

    for name, planet in PLANETS.items():

        lon, lat, dist = swe.calc_ut(jd, planet)[0]

        tropical = normalize(lon)

        # Handle Ketu (always opposite Rahu)
        if name == "Ketu":
            tropical = normalize(tropical + 180)

        sidereal = tropical - ayanamsha
        sidereal = normalize(sidereal)

        # ===============================
        # 🔥 DEBUG OUTPUT (YOUR FORMAT)
        # ===============================
        print(f"Planet: {name}")
        print(f"tropicalvalue : {tropical}")
        print(f"sidereal values : {sidereal}")
        print("--------------------------")

        result[name] = {
            "tropical": round(tropical, 6),
            "sidereal": round(sidereal, 6)
        }

    return {
        "ayanamsha_used": round(ayanamsha, 6),
        "timestamp_utc": now.isoformat(),
        "planets": result
    }