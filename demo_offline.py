#!/usr/bin/env python3
"""
demo_offline.py  –  Offline demo of core Vedic calculations.
Run this FIRST to verify your installation works before fetching market data.
"""

try:
    import swisseph as swe
    print("✔  pyswisseph   OK")
except ImportError:
    print("✖  pyswisseph NOT installed.  Run: pip install pyswisseph")
    exit(1)

try:
    import pytz; print("✔  pytz         OK")
except ImportError:
    print("✖  pytz NOT installed.")
    exit(1)

from datetime import datetime
import pytz

# Patch minimal stubs so we can import without yfinance/plotly
import sys, types
for mod in ['yfinance','plotly','plotly.graph_objects','plotly.subplots']:
    if mod not in sys.modules:
        sys.modules[mod] = types.ModuleType(mod)

# Now import our engine
from astro_trading import VedicCalc, NAKSHATRAS, YOGA_NAMES, VAAR_NAMES

print("\n══════════════════════════════════════════════════")
print("  OFFLINE DEMO  –  Vedic Astro Calculations")
print("══════════════════════════════════════════════════\n")

tz  = pytz.timezone('America/New_York')
# Use a known historical date for reproducibility
dt  = tz.localize(datetime(2024, 1, 15, 9, 30, 0))

calc = VedicCalc(lat=40.7128, lon=-74.0060, tz_str='America/New_York')

# ── Planetary positions ──────────────────────────────────
print("  PLANETARY POSITIONS  (Sidereal / Lahiri)")
print("  " + "─" * 56)
planets = calc.get_planets(dt)
for nm, p in planets.items():
    retro = " ℞" if p.retrograde else "  "
    print(f"  {nm:10} | {p.rashi:12} {p.deg_in_rashi:5.1f}°{retro} | "
          f"{p.nakshatra:22} P{p.nak_pada}")

# ── Panchanga ────────────────────────────────────────────
print("\n  PANCHANGA")
print("  " + "─" * 40)
pan = calc.get_panchanga(dt)
print(f"  Vaar     : {pan.vaar} (Lord: {pan.vaar_lord})")
print(f"  Hora     : {pan.hora_lord}")
print(f"  Tithi    : {pan.tithi} – {pan.tithi_name} ({pan.paksha} Paksha)")
print(f"  Yoga     : {pan.yoga}  {'✔' if pan.yoga_auspic else '✖ INAUSPICIOUS'}")
print(f"  Karana   : {pan.karana}  {'✔' if pan.karana_ok else '✖ VISHTI/BHADRA'}")
print(f"  Moon Nak : {pan.moon_nak} (Lord: {pan.moon_nak_lord})")
print(f"  Score    : {pan.panch_score:+.3f}")

# ── Vimshottari Dasa (NYSE birth: 17 May 1792) ───────────
print("\n  VIMSHOTTARI DASA  (NYSE birth: 17-May-1792)")
print("  " + "─" * 55)
birth = tz.localize(datetime(1792, 5, 17, 10, 0, 0))
dasa  = calc.get_vimshottari_dasa(birth, dt)
print(f"  Maha       : {dasa.maha:10}  "
      f"{dasa.maha_start.strftime('%d/%m/%Y')} → {dasa.maha_end.strftime('%d/%m/%Y')}")
print(f"  Antar      : {dasa.antar:10}  "
      f"{dasa.antar_start.strftime('%d/%m/%Y')} → {dasa.antar_end.strftime('%d/%m/%Y')}")
print(f"  Pratyantar : {dasa.pratyantar:10}  "
      f"{dasa.prat_start.strftime('%d/%m/%Y')} → {dasa.prat_end.strftime('%d/%m/%Y')}")
print(f"  Dasa Score : {dasa.dasa_score:+.3f}")

# ── Aspects ──────────────────────────────────────────────
print("\n  KEY ASPECTS")
print("  " + "─" * 55)
aspects = calc.get_aspects(planets)
for a in aspects[:10]:
    sym = '▲' if a.score > 0 else '▼'
    print(f"  {sym} {a.planet1:9} ∠ {a.planet2:9}  "
          f"{a.aspect:16}  orb={a.orb:.1f}°  sc={a.score:+.1f}")

# ── Lagna ─────────────────────────────────────────────────
lagna, lon = calc.get_lagna(dt)
print(f"\n  Lagna (Ascendant) : {lagna}  ({lon:.2f}°)")

print("\n══════════════════════════════════════════════════")
print("  Demo complete.  All core calculations working.")
print("  Run  python run.py --help  to start trading analysis.")
print("══════════════════════════════════════════════════\n")
