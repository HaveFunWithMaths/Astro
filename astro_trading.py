#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║          VEDIC ASTRO-TRADING SYSTEM  v2.0                       ║
║  Lahiri Ayanamsha | Vimshottari Dasa | Panchanga                ║
║  Laghu Parashari Principles | Planetary Aspects                  ║
║  Markets: Dow Jones, Nifty 50, Bank Nifty                       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import swisseph as swe
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import pytz
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# ═══════════════════════════════════════════════════════════════════
#  CONSTANTS & LOOKUP TABLES
# ═══════════════════════════════════════════════════════════════════

# Planet IDs  (Swiss Ephemeris)
PLANETS_SE = {
    'Sun':     swe.SUN,
    'Moon':    swe.MOON,
    'Mercury': swe.MERCURY,
    'Venus':   swe.VENUS,
    'Mars':    swe.MARS,
    'Jupiter': swe.JUPITER,
    'Saturn':  swe.SATURN,
    'Rahu':    swe.MEAN_NODE,   # True node: swe.TRUE_NODE
}

NAKSHATRAS = [
    'Ashwini','Bharani','Krittika','Rohini','Mrigashira','Ardra',
    'Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni',
    'Hasta','Chitra','Swati','Vishakha','Anuradha','Jyeshtha',
    'Mula','Purva Ashadha','Uttara Ashadha','Shravana','Dhanishtha',
    'Shatabhisha','Purva Bhadrapada','Uttara Bhadrapada','Revati'
]

# Vimshottari dasha lords in order, starting from Ketu
NAKSHATRA_LORDS = [
    'Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury',
    'Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury',
    'Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury'
]

VIMSHOTTARI_ORDER  = ['Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury']
VIMSHOTTARI_YEARS  = {'Ketu':7,'Venus':20,'Sun':6,'Moon':10,'Mars':7,
                       'Rahu':18,'Jupiter':16,'Saturn':19,'Mercury':17}
VIMSHOTTARI_TOTAL  = 120  # years

RASHIS      = ['Aries','Taurus','Gemini','Cancer','Leo','Virgo',
               'Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
RASHI_LORDS = ['Mars','Venus','Mercury','Moon','Sun','Mercury',
               'Venus','Mars','Jupiter','Saturn','Saturn','Jupiter']

TITHI_NAMES = [
    'Pratipada','Dwitiya','Tritiya','Chaturthi','Panchami',
    'Shashthi','Saptami','Ashtami','Navami','Dashami',
    'Ekadashi','Dwadashi','Trayodashi','Chaturdashi','Purnima'
]

YOGA_NAMES = [
    'Vishkambha','Priti','Ayushman','Saubhagya','Shobhana','Atiganda',
    'Sukarma','Dhriti','Shula','Ganda','Vriddhi','Dhruva',
    'Vyaghata','Harshana','Vajra','Siddhi','Vyatipata','Variyana',
    'Parigha','Shiva','Siddha','Sadhya','Shubha','Shukla',
    'Brahma','Indra','Vaidhriti'
]

KARANA_MOVABLE = ['Bava','Balava','Kaulava','Taitila','Gara','Vanija','Vishti']
KARANA_FIXED   = ['Shakuni','Chatushpada','Naga','Kimstughna']

VAAR_NAMES  = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
VAAR_LORDS  = ['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn']

# Hora lords (Chaldean order: Sa Ma Su Ve Me Mo) – starting from sunrise
HORA_ORDER  = ['Sun','Venus','Mercury','Moon','Saturn','Jupiter','Mars']
# Day-lord to first-hora mapping
HORA_FIRST  = {'Sun':0,'Moon':5,'Mars':6,'Mercury':2,'Jupiter':4,'Venus':1,'Saturn':3}

# ── Yoga quality ──
INAUSPICIOUS_YOGAS = {'Vishkambha','Atiganda','Shula','Ganda','Vyaghata',
                       'Vajra','Vyatipata','Parigha','Vaidhriti'}

# ── Nakshatra market tendency ──
BULLISH_NAKS = {'Ashwini','Rohini','Mrigashira','Punarvasu','Pushya',
                'Uttara Phalguni','Hasta','Chitra','Swati','Anuradha',
                'Uttara Ashadha','Shravana','Dhanishtha','Revati'}
BEARISH_NAKS = {'Bharani','Ardra','Ashlesha','Magha','Purva Phalguni',
                'Vishakha','Jyeshtha','Mula','Purva Ashadha',
                'Shatabhisha','Purva Bhadrapada','Krittika'}

# ── Laghu Parashari – Functional natures per Lagna ──
LP = {
    'Aries':       {'yk':['Saturn'],   'fb':['Sun','Mars','Jupiter','Saturn'],  'fm':['Mercury','Venus','Rahu','Ketu']},
    'Taurus':      {'yk':['Saturn'],   'fb':['Mercury','Saturn','Venus'],        'fm':['Jupiter','Sun','Moon','Rahu']},
    'Gemini':      {'yk':[],           'fb':['Venus','Mercury','Saturn'],        'fm':['Sun','Jupiter','Mars','Rahu']},
    'Cancer':      {'yk':['Mars'],     'fb':['Moon','Mars','Jupiter'],           'fm':['Mercury','Venus','Saturn','Rahu']},
    'Leo':         {'yk':['Mars'],     'fb':['Sun','Mars','Jupiter'],            'fm':['Mercury','Venus','Saturn','Rahu']},
    'Virgo':       {'yk':['Venus'],    'fb':['Mercury','Venus'],                 'fm':['Moon','Jupiter','Mars','Rahu']},
    'Libra':       {'yk':['Saturn'],   'fb':['Mercury','Venus','Saturn'],        'fm':['Sun','Jupiter','Mars','Rahu']},
    'Scorpio':     {'yk':['Moon'],     'fb':['Moon','Jupiter','Sun'],            'fm':['Mercury','Venus','Saturn','Rahu']},
    'Sagittarius': {'yk':['Sun'],      'fb':['Sun','Mars','Jupiter'],            'fm':['Mercury','Venus','Saturn','Rahu']},
    'Capricorn':   {'yk':['Venus'],    'fb':['Venus','Mercury','Saturn'],        'fm':['Moon','Jupiter','Mars','Rahu']},
    'Aquarius':    {'yk':['Venus'],    'fb':['Venus','Saturn','Mars'],           'fm':['Moon','Sun','Jupiter','Rahu']},
    'Pisces':      {'yk':['Moon'],     'fb':['Moon','Mars','Jupiter'],           'fm':['Mercury','Venus','Saturn','Rahu']},
}

# Vaar market tendency
VAAR_SCORE = {'Sun':1.2,'Moon':0.8,'Mars':-1.5,'Mercury':0.5,
              'Jupiter':1.5,'Venus':1.0,'Saturn':-1.2}

# Tithi market quality: index = tithi-1 (0-29)
TITHI_SCORE = [
    0.5,  1.0,  1.5,  -0.5, 1.0,   # 1-5
    0.5,  1.0, -1.5,  -1.0, 1.0,   # 6-10
    1.5,  1.0,  0.5,  -1.5,-0.5,   # 11-15 (15=Purnima mildly bearish)
    0.5,  1.0,  0.5,   0.0,-0.5,   # 16-20
   -0.5,  0.5, -0.5,  -1.0, 0.5,   # 21-25
    0.5, -0.5,  0.5,  -1.5,-2.0    # 26-30 (30=Amavasya very bearish)
]

# ═══════════════════════════════════════════════════════════════════
#  DATA CLASSES
# ═══════════════════════════════════════════════════════════════════

@dataclass
class Planet:
    name:          str
    longitude:     float   # Sidereal (Lahiri), 0-360
    rashi:         str
    rashi_lord:    str
    deg_in_rashi:  float
    nakshatra:     str
    nak_lord:      str
    nak_pada:      int
    speed:         float   # deg/day
    retrograde:    bool

@dataclass
class Panchanga:
    dt:           datetime
    vaar:         str
    vaar_lord:    str
    tithi:        int      # 1-30
    tithi_name:   str
    paksha:       str      # Shukla / Krishna
    yoga:         str
    yoga_auspic:  bool
    karana:       str
    karana_ok:    bool
    moon_nak:     str
    moon_nak_lord:str
    moon_rashi:   str
    sun_rashi:    str
    hora_lord:    str      # current Hora ruler
    panch_score:  float    # Panchanga contribution (-10..+10)

@dataclass
class Dasa:
    maha:        str
    maha_start:  datetime
    maha_end:    datetime
    antar:       str
    antar_start: datetime
    antar_end:   datetime
    pratyantar:  str
    prat_start:  datetime
    prat_end:    datetime
    dasa_score:  float

@dataclass
class AspectEvent:
    planet1:  str
    planet2:  str
    aspect:   str
    angle:    float
    orb:      float
    applying: bool
    score:    float
    nature:   str

# ═══════════════════════════════════════════════════════════════════
#  VEDIC EPHEMERIS CALCULATOR
# ═══════════════════════════════════════════════════════════════════

class VedicCalc:
    """Core Vedic astronomy engine using Swiss Ephemeris + Lahiri Ayanamsha."""

    def __init__(self, lat: float, lon: float, tz_str: str):
        self.lat = lat
        self.lon = lon
        self.tz  = pytz.timezone(tz_str)
        swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)

    # ── Utility ──────────────────────────────────────────────────

    def to_jd(self, dt: datetime) -> float:
        if dt.tzinfo is None:
            dt = self.tz.localize(dt)
        u = dt.astimezone(pytz.utc)
        return swe.julday(u.year, u.month, u.day,
                          u.hour + u.minute / 60.0 + u.second / 3600.0)

    @staticmethod
    def lon_to_rashi(lon: float) -> Tuple[str, str, float]:
        r = int(lon / 30)
        return RASHIS[r], RASHI_LORDS[r], lon % 30

    @staticmethod
    def lon_to_nak(lon: float) -> Tuple[str, str, int]:
        span = 360.0 / 27
        n = int(lon / span)
        pada = int((lon % span) / (span / 4)) + 1
        return NAKSHATRAS[n], NAKSHATRA_LORDS[n], pada

    # ── Planetary Positions ───────────────────────────────────────

    def get_planets(self, dt: datetime) -> Dict[str, Planet]:
        jd    = self.to_jd(dt)
        flags = swe.FLG_SWIEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL
        result = {}

        for name, pid in PLANETS_SE.items():
            xx, _ = swe.calc_ut(jd, pid, flags)
            lon   = xx[0] % 360
            speed = xx[3]
            rashi, rl, deg = self.lon_to_rashi(lon)
            nak, nl, pada  = self.lon_to_nak(lon)
            result[name] = Planet(name, lon, rashi, rl, deg, nak, nl, pada,
                                  speed, speed < 0)

        # Ketu = Rahu + 180°
        rahu_lon  = result['Rahu'].longitude
        ketu_lon  = (rahu_lon + 180) % 360
        rashi, rl, deg = self.lon_to_rashi(ketu_lon)
        nak, nl, pada  = self.lon_to_nak(ketu_lon)
        result['Ketu'] = Planet('Ketu', ketu_lon, rashi, rl, deg, nak, nl, pada,
                                -result['Rahu'].speed, True)
        return result

    def get_lagna(self, dt: datetime) -> Tuple[str, float]:
        jd = self.to_jd(dt)
        # Placidus houses with sidereal flag
        cusps, ascmc = swe.houses_ex(jd, self.lat, self.lon, b'P',
                                      swe.FLG_SIDEREAL)
        asc_lon = ascmc[0] % 360
        rashi, _, _ = self.lon_to_rashi(asc_lon)
        return rashi, asc_lon

    # ── Panchanga ─────────────────────────────────────────────────

    def get_panchanga(self, dt: datetime) -> Panchanga:
        planets = self.get_planets(dt)
        sun_lon  = planets['Sun'].longitude
        moon_lon = planets['Moon'].longitude

        # Vaar
        if dt.tzinfo is None:
            dt_l = self.tz.localize(dt)
        else:
            dt_l = dt.astimezone(self.tz)
        # Python weekday: Mon=0 → Vedic: Sun=0
        vd = (dt_l.weekday() + 1) % 7
        vaar      = VAAR_NAMES[vd]
        vaar_lord = VAAR_LORDS[vd]

        # Tithi  (each tithi = 12° Moon-Sun arc)
        diff         = (moon_lon - sun_lon) % 360
        tithi_f      = diff / 12.0
        tithi_num    = min(int(tithi_f) + 1, 30)
        paksha       = 'Shukla' if tithi_num <= 15 else 'Krishna'
        t_idx        = (tithi_num - 1) % 15
        tithi_name   = TITHI_NAMES[t_idx]

        # Yoga (each yoga = 13°20' of Sun+Moon)
        yoga_f    = ((sun_lon + moon_lon) % 360) / (360 / 27)
        yoga_num  = int(yoga_f)
        yoga_name = YOGA_NAMES[yoga_num]
        yoga_ok   = yoga_name not in INAUSPICIOUS_YOGAS

        # Karana (half-tithi)
        kar_idx = int(diff / 6.0)
        if kar_idx == 0:
            karana = KARANA_FIXED[3]       # Kimstughna
        elif kar_idx >= 57:
            karana = KARANA_FIXED[kar_idx - 57] if kar_idx - 57 < 3 else KARANA_MOVABLE[0]
        else:
            karana = KARANA_MOVABLE[(kar_idx - 1) % 7]
        karana_ok = karana != 'Vishti'

        # Hora lord at dt
        hora_lord = self._hora_lord(dt_l, vaar_lord)

        # Panchanga score
        sc = self._score_panchanga(vaar_lord, tithi_num, paksha,
                                    yoga_ok, karana_ok, planets['Moon'].nakshatra,
                                    hora_lord)

        return Panchanga(
            dt=dt, vaar=vaar, vaar_lord=vaar_lord,
            tithi=tithi_num, tithi_name=tithi_name, paksha=paksha,
            yoga=yoga_name, yoga_auspic=yoga_ok,
            karana=karana, karana_ok=karana_ok,
            moon_nak=planets['Moon'].nakshatra,
            moon_nak_lord=planets['Moon'].nak_lord,
            moon_rashi=planets['Moon'].rashi,
            sun_rashi=planets['Sun'].rashi,
            hora_lord=hora_lord,
            panch_score=sc
        )

    def _hora_lord(self, dt_local: datetime, vaar_lord: str) -> str:
        """Return Hora lord for the given local datetime."""
        # Approximate sunrise at 06:00 local
        sunrise = dt_local.replace(hour=6, minute=0, second=0, microsecond=0)
        minutes_since = max(0, (dt_local - sunrise).total_seconds() / 60)
        hora_num = int(minutes_since / 60) % 24
        base_idx = HORA_FIRST.get(vaar_lord, 0)
        return HORA_ORDER[(base_idx + hora_num) % 7]

    def _score_panchanga(self, vaar_lord, tithi, paksha, yoga_ok,
                          karana_ok, moon_nak, hora_lord) -> float:
        sc = 0.0
        sc += VAAR_SCORE.get(vaar_lord, 0)
        sc += TITHI_SCORE[tithi - 1]
        sc += 0.5 if paksha == 'Shukla' else -0.5
        sc += 2.0 if yoga_ok else -2.5
        sc += 0.5 if karana_ok else -2.0
        if moon_nak in BULLISH_NAKS:
            sc += 1.5
        elif moon_nak in BEARISH_NAKS:
            sc -= 1.5
        sc += VAAR_SCORE.get(hora_lord, 0) * 0.4
        return round(sc, 3)

    # ── Vimshottari Dasa ─────────────────────────────────────────

    def get_vimshottari_dasa(self, birth_dt: datetime, query_dt: datetime) -> Dasa:
        if birth_dt.tzinfo is None:
            birth_dt = self.tz.localize(birth_dt)
        if query_dt.tzinfo is None:
            query_dt = self.tz.localize(query_dt)

        birth_planets = self.get_planets(birth_dt)
        moon_lon      = birth_planets['Moon'].longitude

        span     = 360.0 / 27
        nak_num  = int(moon_lon / span)
        nak_used = (moon_lon % span) / span   # fraction of nakshatra consumed

        start_lord  = NAKSHATRA_LORDS[nak_num]
        start_idx   = VIMSHOTTARI_ORDER.index(start_lord)
        balance_yrs = VIMSHOTTARI_YEARS[start_lord] * (1.0 - nak_used)

        # Build full Maha Dasa timeline
        timeline = []
        cur = birth_dt
        for i in range(120):  # up to 120 Maha periods
            idx_i  = (start_idx + i) % 9
            lord   = VIMSHOTTARI_ORDER[idx_i]
            yrs    = balance_yrs if i == 0 else VIMSHOTTARI_YEARS[lord]
            end    = cur + timedelta(days=yrs * 365.2425) # Using Gregorian year
            timeline.append({'lord': lord, 'start': cur, 'end': end})
            cur    = end
            if cur > query_dt + timedelta(days=10 * 365.25):
                break

        maha = next((d for d in timeline if d['start'] <= query_dt < d['end']),
                    timeline[-1])

        # Antar Dasa inside Maha
        maha_days   = (maha['end'] - maha['start']).days
        maha_idx    = VIMSHOTTARI_ORDER.index(maha['lord'])
        antar_tl    = []
        cur         = maha['start']
        for i in range(9):
            al    = VIMSHOTTARI_ORDER[(maha_idx + i) % 9]
            a_yrs = VIMSHOTTARI_YEARS[al] * maha_days / 365.25 / VIMSHOTTARI_TOTAL
            aend  = cur + timedelta(days=a_yrs * 365.25)
            antar_tl.append({'lord': al, 'start': cur, 'end': aend})
            cur   = aend
        antar = next((a for a in antar_tl if a['start'] <= query_dt < a['end']),
                     antar_tl[-1])

        # Pratyantar Dasa inside Antar
        antar_days  = (antar['end'] - antar['start']).days
        antar_idx   = VIMSHOTTARI_ORDER.index(antar['lord'])
        prat_tl     = []
        cur         = antar['start']
        for i in range(9):
            pl   = VIMSHOTTARI_ORDER[(antar_idx + i) % 9]
            p_yrs= VIMSHOTTARI_YEARS[pl] * antar_days / 365.25 / VIMSHOTTARI_TOTAL
            pend = cur + timedelta(days=p_yrs * 365.25)
            prat_tl.append({'lord': pl, 'start': cur, 'end': pend})
            cur  = pend
        prat = next((p for p in prat_tl if p['start'] <= query_dt < p['end']),
                    prat_tl[-1])

        sc = self._score_dasa(maha['lord'], antar['lord'], prat['lord'])
        return Dasa(
            maha=maha['lord'], maha_start=maha['start'], maha_end=maha['end'],
            antar=antar['lord'], antar_start=antar['start'], antar_end=antar['end'],
            pratyantar=prat['lord'], prat_start=prat['start'], prat_end=prat['end'],
            dasa_score=sc
        )

    def _score_dasa(self, maha: str, antar: str, prat: str) -> float:
        """Score dasa combination for market direction (-10..+10)."""
        BULLISH = {'Jupiter': 2.5, 'Venus': 2.0, 'Moon': 1.5, 'Mercury': 1.0}
        BEARISH  = {'Saturn': -2.0, 'Mars': -1.5, 'Rahu': -1.5, 'Ketu': -1.0, 'Sun': -0.5}
        def _s(p):
            return BULLISH.get(p, BEARISH.get(p, 0))
        return round(_s(maha) * 0.5 + _s(antar) * 0.3 + _s(prat) * 0.2, 3)

    # ── Planetary Aspects ─────────────────────────────────────────

    def get_aspects(self, planets: Dict[str, Planet]) -> List[AspectEvent]:
        """
        Western + Vedic special aspects.
        Aspect_V(P1, P2) = position of P2 w.r.t. P1 (as in Image 4).
        """
        events = []
        PLANET_LIST = ['Sun','Moon','Mercury','Venus','Mars',
                       'Jupiter','Saturn','Rahu','Ketu']

        # Western aspects
        W_ASPECTS = {
            0:   ('Conjunction',  1.0,  'conjunct'),
            30:  ('Semi-Sextile', 0.3,  'minor+'),
            45:  ('Semi-Square',  -0.4, 'minor-'),
            60:  ('Sextile',      0.7,  'positive'),
            72:  ('Quintile',     0.3,  'creative'),
            90:  ('Square',      -0.8,  'tension'),
            108: ('Bi-Quintile',  0.2,  'creative'),
            120: ('Trine',        0.9,  'harmonious'),
            135: ('Sesquiquadrate',-0.4,'minor-'),
            150: ('Quincunx',    -0.3,  'adjustment'),
            180: ('Opposition',  -0.7,  'challenge'),
        }
        ORB = 3.5

        for i, p1 in enumerate(PLANET_LIST):
            for p2 in PLANET_LIST[i+1:]:
                if p1 not in planets or p2 not in planets:
                    continue
                lon1, lon2 = planets[p1].longitude, planets[p2].longitude
                diff = abs(lon1 - lon2)
                if diff > 180:
                    diff = 360 - diff

                for ang, (name, sc, nat) in W_ASPECTS.items():
                    orb = abs(diff - ang)
                    if orb <= ORB:
                        applying = (lon1 < lon2 and planets[p1].speed > planets[p2].speed)
                        events.append(AspectEvent(
                            planet1=p1, planet2=p2,
                            aspect=name, angle=ang, orb=round(orb, 2),
                            applying=applying, score=sc, nature=nat
                        ))

        # Vedic special aspects (Aspect_V function as shown in Image 4)
        # All planets have 7th aspect by default (covered above as Opposition ≈ 180°)
        # Jupiter:  5th (120°) & 9th (240° = 120° from other side) → already in trine
        # Mars:     4th (90°) & 8th (210° = 150° other side)
        # Saturn:   3rd (60°) & 10th (270° = 90° other side)
        # Rahu/Ketu: 5th & 9th
        VEDIC_SPECIAL = {
            'Mars':    [(4, -0.9), (8, -0.7)],
            'Jupiter': [(5,  0.8), (9,  0.7)],
            'Saturn':  [(3, -0.6), (10,-0.8)],
            'Rahu':    [(5, -0.5), (9, -0.5)],
            'Ketu':    [(5, -0.4), (9, -0.4)],
        }

        for asp_planet, house_list in VEDIC_SPECIAL.items():
            if asp_planet not in planets:
                continue
            asp_lon = planets[asp_planet].longitude
            for house, sc in house_list:
                target_lon = (asp_lon + (house - 1) * 30) % 360
                for target in PLANET_LIST:
                    if target == asp_planet or target not in planets:
                        continue
                    t_lon = planets[target].longitude
                    diff  = abs(target_lon - t_lon)
                    if diff > 180:
                        diff = 360 - diff
                    if diff <= ORB:
                        events.append(AspectEvent(
                            planet1=asp_planet, planet2=target,
                            aspect=f'Vedic {house}th',
                            angle=(house-1)*30,
                            orb=round(diff, 2),
                            applying=False,
                            score=sc,
                            nature='vedic'
                        ))

        events.sort(key=lambda x: x.orb)
        return events

    # ── Exact Aspect Finder (for intraday timing) ──────────────────

    def find_exact_aspects_intraday(self, date: datetime,
                                     interval_min: int = 5) -> List[Dict]:
        """
        Find the TIME when each aspect becomes exact within a trading day.
        This replicates Image 10's 'Astro Timings' table.
        """
        if date.tzinfo is None:
            date = self.tz.localize(date)

        start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end   = start + timedelta(hours=24)
        prev_aspects = {}
        timings = []

        cur = start
        while cur < end:
            planets  = self.get_planets(cur)
            PLIST    = ['Sun','Moon','Mercury','Venus','Mars',
                        'Jupiter','Saturn','Rahu','Ketu']
            W_ANG    = [0, 30, 45, 60, 72, 90, 108, 120, 135, 150, 180]
            ANG_NAMES= ['Conjunction','Semi-Sextile','Semi-Square','Sextile',
                        'Quintile','Square','Bi-Quintile','Trine',
                        'Sesquiquadrate','Quincunx','Opposition']

            for i, p1 in enumerate(PLIST):
                for p2 in PLIST[i+1:]:
                    if p1 not in planets or p2 not in planets:
                        continue
                    diff = abs(planets[p1].longitude - planets[p2].longitude)
                    if diff > 180:
                        diff = 360 - diff
                    key = f"{p1}-{p2}"
                    for ang, aname in zip(W_ANG, ANG_NAMES):
                        orb = diff - ang
                        if key in prev_aspects and key + aname in prev_aspects:
                            prev_orb = prev_aspects[key + aname]
                            # Sign change → exact moment passed
                            if prev_orb * orb < 0:
                                timings.append({
                                    'time': cur.strftime('%H:%M'),
                                    'planet1': p1,
                                    'planet2': p2,
                                    'aspect': aname,
                                    'angle': ang
                                })
                        prev_aspects[key + aname] = orb
            cur += timedelta(minutes=interval_min)

        return timings


# ═══════════════════════════════════════════════════════════════════
#  MARKET ANALYZER
# ═══════════════════════════════════════════════════════════════════

MARKET_CONFIG = {
    'DOW': {
        'symbol':     '^DJI',
        'lat':        40.7128,
        'lon':        -74.0060,
        'tz':         'America/New_York',
        'birth':      datetime(1792, 5, 17, 10, 0, 0),
        'open_h':     9,  'open_m':  30,
        'close_h':   16,  'close_m':  0,
        'label':      'Dow Jones Industrial Average'
    },
    'NIFTY': {
        'symbol':     '^NSEI',
        'lat':        18.9220,
        'lon':        72.8347,
        'tz':         'Asia/Kolkata',
        'birth':      datetime(1994, 11, 3, 10, 0, 0),
        'open_h':     9,  'open_m':  15,
        'close_h':   15,  'close_m': 30,
        'label':      'Nifty 50'
    },
    'BANKNIFTY': {
        'symbol':     '^NSEBANK',
        'lat':        18.9220,
        'lon':        72.8347,
        'tz':         'Asia/Kolkata',
        'birth':      datetime(2000, 9, 13, 10, 0, 0),
        'open_h':     9,  'open_m':  15,
        'close_h':   15,  'close_m': 30,
        'label':      'Bank Nifty'
    }
}


class AstroMarket:
    """Full Vedic Astrology market analysis and chart engine."""

    def __init__(self, market: str = 'DOW'):
        cfg         = MARKET_CONFIG[market]
        self.market = market
        self.cfg    = cfg
        self.label  = cfg['label']
        self.calc   = VedicCalc(cfg['lat'], cfg['lon'], cfg['tz'])
        self.tz     = pytz.timezone(cfg['tz'])

    # ── Data fetch ───────────────────────────────────────────────

    def fetch(self, start: str, end: str, interval: str = '1d') -> pd.DataFrame:
        print(f"  Fetching {self.label} [{interval}] {start} → {end} …")
        df = yf.download(self.cfg['symbol'], start=start, end=end,
                         interval=interval, progress=False, auto_adjust=True)
        if df.empty:
            raise ValueError(f"No data returned for {self.cfg['symbol']}. "
                             "Check ticker / date range / internet.")

        # Flatten MultiIndex columns if present (common in newer yfinance versions)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df.index = pd.to_datetime(df.index)
        if df.index.tz is None:
            df.index = df.index.tz_localize('UTC')
        df.index = df.index.tz_convert(self.cfg['tz'])
        return df

    # ── Full-day analysis ─────────────────────────────────────────

    def analyze_day(self, dt: datetime) -> Dict:
        if dt.tzinfo is None:
            dt = self.tz.localize(dt)

        panch   = self.calc.get_panchanga(dt)
        planets = self.calc.get_planets(dt)
        lagna, lagna_lon = self.calc.get_lagna(dt)
        dasa    = self.calc.get_vimshottari_dasa(self.cfg['birth'], dt)
        aspects = self.calc.get_aspects(planets)

        # Laghu Parashari
        lp = LP.get(lagna, {'yk': [], 'fb': [], 'fm': []})
        def _nature(p):
            if p in lp['yk']: return 'Yogakaraka'
            if p in lp['fb']: return 'Benefic'
            if p in lp['fm']: return 'Malefic'
            return 'Neutral'
        lp_sc = {'Yogakaraka': 3.0, 'Benefic': 1.5,
                 'Neutral': 0.0,    'Malefic': -2.0}
        lp_score = (lp_sc[_nature(dasa.maha)] * 0.5 +
                    lp_sc[_nature(dasa.antar)] * 0.3 +
                    lp_sc[_nature(dasa.pratyantar)] * 0.2)

        aspect_sc = sum(a.score for a in aspects[:6])
        total = round(panch.panch_score * 0.35 +
                      dasa.dasa_score    * 0.30 +
                      lp_score           * 0.20 +
                      aspect_sc          * 0.15, 3)

        return dict(dt=dt, panchanga=panch, planets=planets,
                    lagna=lagna, dasa=dasa, aspects=aspects[:12],
                    lp_score=lp_score, lp_nature={'maha': _nature(dasa.maha),
                                                    'antar': _nature(dasa.antar)},
                    total=total,
                    signal='BULLISH' if total > 1.5 else
                           ('BEARISH' if total < -1.5 else 'NEUTRAL'))

    # ── Intraday timings ─────────────────────────────────────────

    def intraday_timings(self, date: datetime, interval_min: int = 15) -> pd.DataFrame:
        """
        Scan every `interval_min` minutes during trading hours,
        compute panchanga score, hora lord, and flag turning points.
        Replicates the Astro Timings output from Image 10.
        """
        if date.tzinfo is None:
            date = self.tz.localize(date)
        c = self.cfg
        start = date.replace(hour=c['open_h'],  minute=c['open_m'],  second=0)
        end   = date.replace(hour=c['close_h'], minute=c['close_m'], second=0)

        rows = []
        prev_sc = None
        cur     = start
        while cur <= end:
            p   = self.calc.get_panchanga(cur)
            pls = self.calc.get_planets(cur)
            asp = self.calc.get_aspects(pls)
            sc  = p.panch_score + sum(a.score for a in asp[:4]) * 0.3

            event = ''
            if prev_sc is not None and prev_sc * sc < 0:
                event = '⚡ REVERSAL'
            for a in asp:
                if a.orb < 0.7:
                    event += f' | {a.planet1}∠{a.planet2} {a.aspect}'

            rows.append({
                'Time':         cur.strftime('%H:%M'),
                'Hora':         p.hora_lord,
                'Moon Nak':     p.moon_nak,
                'Tithi':        p.tithi,
                'Yoga':         p.yoga,
                'Karana':       p.karana,
                'Score':        round(sc, 2),
                'Signal':       'UP' if sc > 0 else 'DOWN',
                'Event':        event.strip()
            })
            prev_sc = sc
            cur    += timedelta(minutes=interval_min)

        # Exact aspect timing table (like Image 10)
        exact = self.calc.find_exact_aspects_intraday(date, interval_min=5)

        timings_df = pd.DataFrame(rows)
        exact_df   = pd.DataFrame(exact) if exact else pd.DataFrame()
        return timings_df, exact_df

    # ── Batch analysis over date range ───────────────────────────

    def run(self, start: str, end: str, interval: str = '1d') -> Tuple[pd.DataFrame, go.Figure]:
        mkt = self.fetch(start, end, interval)
        print(f"  Running astrological analysis ({len(mkt)} bars)…")

        rows = []
        for ts in mkt.index:
            dt = ts.to_pydatetime()
            a  = self.analyze_day(dt)
            p  = a['panchanga']
            d  = a['dasa']
            rows.append({
                'date':         ts,
                'panch_score':  p.panch_score,
                'dasa_score':   d.dasa_score,
                'lp_score':     a['lp_score'],
                'total':        a['total'],
                'signal':       a['signal'],
                'yoga':         p.yoga,
                'yoga_ok':      p.yoga_auspic,
                'tithi':        p.tithi,
                'paksha':       p.paksha,
                'moon_nak':     p.moon_nak,
                'moon_nak_lord':p.moon_nak_lord,
                'vaar':         p.vaar,
                'vaar_lord':    p.vaar_lord,
                'hora':         p.hora_lord,
                'karana':       p.karana,
                'karana_ok':    p.karana_ok,
                'maha':         d.maha,
                'antar':        d.antar,
                'pratyantar':   d.pratyantar,
                'lagna':        a['lagna'],
                'maha_nature':  a['lp_nature']['maha'],
                'antar_nature': a['lp_nature']['antar'],
            })

        df = pd.DataFrame(rows).set_index('date')
        combined = mkt.join(df, how='inner')
        fig = self._chart(combined)
        return combined, fig

    # ── Chart ────────────────────────────────────────────────────

    def _chart(self, df: pd.DataFrame) -> go.Figure:
        fig = make_subplots(
            rows=5, cols=1,
            shared_xaxes=True,
            subplot_titles=(
                f'{self.label} – Price  (▲ Bullish  ▼ Bearish)',
                'Panchanga Score  (Tithi + Yoga + Nakshatra + Karana + Vaar)',
                'Vimshottari Dasa Score',
                'Laghu Parashari Score',
                'COMBINED SIGNAL  (threshold ±1.5)'
            ),
            vertical_spacing=0.04,
            row_heights=[0.40, 0.15, 0.15, 0.12, 0.18]
        )

        # ── Row 1: Candlestick + signal markers ──
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df['Open'], high=df['High'],
            low=df['Low'],   close=df['Close'],
            name='Price',
            increasing_line_color='#00e676',
            decreasing_line_color='#ff5252',
            increasing_fillcolor='#00e676',
            decreasing_fillcolor='#ff5252',
        ), row=1, col=1)

        bull = df[df['signal'] == 'BULLISH']
        bear = df[df['signal'] == 'BEARISH']

        if not bull.empty:
            fig.add_trace(go.Scatter(
                x=bull.index,
                y=bull['Low'] * 0.997,
                mode='markers+text',
                marker=dict(symbol='triangle-up', size=9,
                            color='#00e676', line=dict(color='white', width=0.5)),
                text=['▲'] * len(bull),
                textposition='bottom center',
                textfont=dict(size=8, color='#00e676'),
                name='Bullish',
                hovertemplate=(
                    '<b>%{x}</b><br>'
                    'Yoga: %{customdata[0]}<br>'
                    'Nak: %{customdata[1]}<br>'
                    'Maha: %{customdata[2]} / %{customdata[3]}'
                ),
                customdata=bull[['yoga','moon_nak','maha','antar']].values
            ), row=1, col=1)

        if not bear.empty:
            fig.add_trace(go.Scatter(
                x=bear.index,
                y=bear['High'] * 1.003,
                mode='markers+text',
                marker=dict(symbol='triangle-down', size=9,
                            color='#ff5252', line=dict(color='white', width=0.5)),
                text=['▼'] * len(bear),
                textposition='top center',
                textfont=dict(size=8, color='#ff5252'),
                name='Bearish',
                hovertemplate=(
                    '<b>%{x}</b><br>'
                    'Yoga: %{customdata[0]}<br>'
                    'Nak: %{customdata[1]}<br>'
                    'Maha: %{customdata[2]} / %{customdata[3]}'
                ),
                customdata=bear[['yoga','moon_nak','maha','antar']].values
            ), row=1, col=1)

        # ── Row 2: Panchanga bar ──
        pcolors = ['#00e676' if v > 0 else '#ff5252' for v in df['panch_score']]
        fig.add_trace(go.Bar(
            x=df.index, y=df['panch_score'],
            name='Panchanga', marker_color=pcolors,
            hovertemplate=(
                '<b>%{x}</b><br>Score: %{y}<br>'
                'Yoga: %{customdata[0]}  Tithi: %{customdata[1]}<br>'
                'Nak: %{customdata[2]}  Karana: %{customdata[3]}'
            ),
            customdata=df[['yoga','tithi','moon_nak','karana']].values
        ), row=2, col=1)
        for yv, clr in [(2.0,'#00e676'),(-2.0,'#ff5252'),(0,'#ffffff')]:
            fig.add_hline(y=yv, line_color=clr, line_dash='dot',
                          line_width=1, opacity=0.5, row=2, col=1)

        # ── Row 3: Dasa bar ──
        dcolors = ['#00bcd4' if v > 0 else '#ff9800' for v in df['dasa_score']]
        fig.add_trace(go.Bar(
            x=df.index, y=df['dasa_score'],
            name='Dasa', marker_color=dcolors,
            hovertemplate=(
                '<b>%{x}</b><br>Score: %{y}<br>'
                'Maha: %{customdata[0]}<br>'
                'Antar: %{customdata[1]}  (%{customdata[2]})<br>'
                'Pratyantar: %{customdata[3]}'
            ),
            customdata=df[['maha','antar','antar_nature','pratyantar']].values
        ), row=3, col=1)
        fig.add_hline(y=0, line_color='white', line_dash='dot',
                      line_width=1, opacity=0.4, row=3, col=1)

        # ── Row 4: LP score bar ──
        lcolors = ['#ab47bc' if v > 0 else '#ef9a9a' for v in df['lp_score']]
        fig.add_trace(go.Bar(
            x=df.index, y=df['lp_score'],
            name='Laghu Parashari', marker_color=lcolors,
            hovertemplate=(
                '<b>%{x}</b><br>LP Score: %{y}<br>'
                'Lagna: %{customdata[0]}<br>'
                'Maha Nature: %{customdata[1]}'
            ),
            customdata=df[['lagna','maha_nature']].values
        ), row=4, col=1)

        # ── Row 5: Combined signal line ──
        sig_colors = ['#00e676' if v > 1.5 else
                      ('#ff5252' if v < -1.5 else '#ffd740')
                      for v in df['total']]
        fig.add_trace(go.Scatter(
            x=df.index, y=df['total'],
            mode='lines+markers',
            name='Combined',
            line=dict(color='#80d8ff', width=2),
            marker=dict(color=sig_colors, size=7,
                        line=dict(color='white', width=0.5)),
            hovertemplate=(
                '<b>%{x}</b><br>Total: %{y}<br>'
                'Signal: %{customdata}'
            ),
            customdata=df['signal'].values
        ), row=5, col=1)
        for yv, clr in [(1.5,'#00e676'),(-1.5,'#ff5252'),(0,'#ffffff')]:
            fig.add_hline(y=yv, line_color=clr, line_dash='dash',
                          line_width=1, opacity=0.6, row=5, col=1)

        # ── Shade inauspicious yogas on all panels ──
        bad_yoga = df[~df['yoga_ok']]
        for ts in bad_yoga.index:
            for row_n in range(1, 6):
                fig.add_vrect(
                    x0=ts - timedelta(hours=12),
                    x1=ts + timedelta(hours=12),
                    fillcolor='rgba(255,82,82,0.08)',
                    line_width=0, row=row_n, col=1
                )

        # ── Layout ──
        fig.update_layout(
            title=dict(
                text=(f'🌙  Vedic Astro-Trading  —  {self.label}<br>'
                      '<sup>Lahiri Ayanamsha  |  Vimshottari Dasa  |'
                      '  Panchanga (Tithi · Yoga · Nakshatra · Karana · Vaar)'
                      '  |  Laghu Parashari</sup>'),
                font=dict(size=15, color='#e0e0e0'),
                x=0.5
            ),
            template='plotly_dark',
            height=1000,
            xaxis_rangeslider_visible=False,
            legend=dict(orientation='h', y=1.03, x=0, font_size=11),
            plot_bgcolor='#0d1117',
            paper_bgcolor='#0d1117',
            font=dict(color='#e0e0e0', size=11),
            margin=dict(l=60, r=40, t=100, b=40),
        )

        return fig

    # ── Detailed daily console report ─────────────────────────────

    def daily_report(self, dt: datetime = None):
        if dt is None:
            dt = datetime.now(self.tz)
        if dt.tzinfo is None:
            dt = self.tz.localize(dt)

        a = self.analyze_day(dt)
        p = a['panchanga']
        d = a['dasa']

        W = 72
        print('═' * W)
        print(f"  🌙  VEDIC ASTRO-TRADING REPORT  —  {self.label}")
        print(f"  📅  {dt.strftime('%A, %d %B %Y  %H:%M %Z')}")
        print('═' * W)

        print('\n  ╔═ PANCHANGA ════════════════════════════════════════╗')
        print(f"  ║  Vaar      : {p.vaar:12}  (Lord: {p.vaar_lord})")
        print(f"  ║  Hora      : {p.hora_lord}")
        print(f"  ║  Tithi     : {p.tithi:2} – {p.tithi_name}  ({p.paksha} Paksha)")
        print(f"  ║  Yoga      : {p.yoga:22} {'✔ Auspicious' if p.yoga_auspic else '✖ Inauspicious'}")
        print(f"  ║  Karana    : {p.karana:12}  {'✔ OK' if p.karana_ok else '✖ Vishti/Bhadra – avoid!'}")
        print(f"  ║  Moon Nak  : {p.moon_nak:20}  (Lord: {p.moon_nak_lord})")
        print(f"  ║  Moon Rashi: {p.moon_rashi:12}  Sun Rashi: {p.sun_rashi}")
        print(f"  ║  Score     : {p.panch_score:+.3f}")
        print('  ╚════════════════════════════════════════════════════╝')

        print('\n  ╔═ VIMSHOTTARI DASA ════════════════════════════════╗')
        print(f"  ║  Maha       : {d.maha:10}  {d.maha_start.strftime('%d/%m/%Y')} → {d.maha_end.strftime('%d/%m/%Y')}")
        print(f"  ║  Antar      : {d.antar:10}  {d.antar_start.strftime('%d/%m/%Y')} → {d.antar_end.strftime('%d/%m/%Y')}")
        print(f"  ║  Pratyantar : {d.pratyantar:10}  {d.prat_start.strftime('%d/%m/%Y')} → {d.prat_end.strftime('%d/%m/%Y')}")
        print(f"  ║  Dasa Score : {d.dasa_score:+.3f}")
        print('  ╚════════════════════════════════════════════════════╝')

        print('\n  ╔═ LAGHU PARASHARI ═════════════════════════════════╗')
        lp = LP.get(a['lagna'], {})
        print(f"  ║  Lagna      : {a['lagna']}")
        print(f"  ║  Yogakarakas: {', '.join(lp.get('yk',[]) or ['—'])}")
        print(f"  ║  Maha Nature: {a['lp_nature']['maha']}")
        print(f"  ║  Antar Nat  : {a['lp_nature']['antar']}")
        print(f"  ║  LP Score   : {a['lp_score']:+.3f}")
        print('  ╚════════════════════════════════════════════════════╝')

        print('\n  ╔═ PLANETARY POSITIONS (Sidereal / Lahiri) ═════════╗')
        for nm, pl in a['planets'].items():
            retro = ' ℞' if pl.retrograde else '  '
            print(f"  ║  {nm:10}: {pl.rashi:12} {pl.deg_in_rashi:5.1f}°{retro}  "
                  f"{pl.nakshatra}  P{pl.nak_pada}")
        print('  ╚════════════════════════════════════════════════════╝')

        print('\n  ╔═ KEY ASPECTS ══════════════════════════════════════╗')
        for asp in a['aspects'][:8]:
            sym = '▲' if asp.score > 0 else '▼'
            app = '→' if asp.applying else ' '
            print(f"  ║  {sym}{app} {asp.planet1:9} ∠ {asp.planet2:9}"
                  f"  {asp.aspect:16}  orb={asp.orb:.1f}°  sc={asp.score:+.1f}")
        print('  ╚════════════════════════════════════════════════════╝')

        bar = '█' * int(abs(a['total']) * 3)
        print(f"\n  ┌─ SIGNAL ────────────────────────────────────────────┐")
        print(f"  │  {a['signal']:8}   Score: {a['total']:+.3f}   {bar}")
        print(f"  └─────────────────────────────────────────────────────┘\n")
