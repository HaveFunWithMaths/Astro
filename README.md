# 🌙 Vedic Astro-Trading System v2.0

A Python-based market timing system grounded in **Lahiri Ayanamsha Jyotish** —
combining Vimshottari Dasa, Panchanga, Laghu Parashari principles, and
planetary aspects to generate directional signals for **Dow Jones, Nifty 50**,
and **Bank Nifty** — with an emphasis on **intraday** turning points.

---

## Installation

```bash
pip install pyswisseph yfinance pandas numpy plotly pytz
# or:
pip install -r requirements.txt
```

> **Swiss Ephemeris data files** are bundled with pyswisseph.
> No separate download needed for dates 1800–2400 CE.

---

## Quick Start

```bash
# 1. Print today's report (Dow Jones)
python run.py --market DOW --report

# 2. Full analysis + interactive chart  (2023)
python run.py --market DOW --start 2023-01-01 --end 2024-01-01

# 3. Backtest on Nifty
python run.py --market NIFTY --start 2020-01-01 --end 2024-01-01 --backtest

# 4. Intraday timing table for today (Bank Nifty)
python run.py --market BANKNIFTY --intraday

# 5. Intraday for a specific historical date
python run.py --market DOW --start 2024-01-15 --end 2024-01-16 --intraday
```

---

## Astrological Framework

### 1. Lahiri Ayanamsha
All planetary longitudes are computed **sidereally** using the
**Lahiri (Chitrapaksha) Ayanamsha** via Swiss Ephemeris —
the standard for Vedic / Indian astrology.
Current value ≈ 24° 07' (increases ~50.3" per year).

### 2. Panchanga (Five Limbs of Time)

| Limb      | Calculation | Market Impact |
|-----------|-------------|---------------|
| **Vaar**  | Day-lord (Sun=Sun, Mon=Moon, …) | Jupiter/Venus day → bullish bias |
| **Tithi** | (Moon – Sun) / 12°; 1-30 | Ekadashi/Dwitiya → bullish; Ashtami/Chaturdashi → bearish |
| **Yoga**  | (Sun + Moon) / 13°20' → 27 Yogas | Vishkambha, Vajra, Vyatipata, Vaidhriti, Parigha → sell pressure |
| **Karana**| Half a Tithi → 11 Karanas | Vishti (Bhadra) → strong negative; avoid new positions |
| **Nakshatra** | Moon's 27-star position | Hasta/Rohini/Pushya/Shravana → bullish; Ardra/Mula/Ashlesha → bearish |

**Hora** (planetary hour) is also tracked intraday — Jupiter/Venus hora = bullish bias.

### 3. Vimshottari Dasa (120-year cycle)

The program computes the dasa for the **birth chart of the exchange**:

| Market | Birth Date Used |
|--------|----------------|
| Dow Jones / NYSE | 17 May 1792 (NYSE founding), New York |
| Nifty 50 | 3 Nov 1994 (NSE inception), Mumbai |
| Bank Nifty | 13 Sep 2000 (Bank Nifty launch), Mumbai |

**Hierarchy**: Maha Dasa (50%) → Antar Dasa (30%) → Pratyantar (20%)

**Planetary scoring**:
- Jupiter, Venus, Moon, Mercury → bullish
- Saturn, Mars, Rahu, Ketu, Sun → bearish

### 4. Laghu Parashari Principles

For each Lagna the system identifies:
- **Yogakaraka** planets (lords of both Kendra + Trikona)
- **Functional Benefics** (lords of benefic houses)
- **Functional Malefics** (lords of 6, 8, 12)

The dasa lords are then rated against the Lagna's scheme:
Yogakaraka (+3) > Benefic (+1.5) > Neutral (0) > Malefic (−2)

### 5. Planetary Aspects

Both **Western** (precise degree-based) and **Vedic special** aspects:

```
Aspect_V(P1, P2) = position of P2 with reference to P1

Jupiter  5th & 9th house aspects  (120° & 240°)
Mars     4th & 8th house aspects  (90° & 210°)
Saturn   3rd & 10th house aspects (60° & 270°)
Rahu/Ketu 5th & 9th aspects
```

Near-exact aspects (orb < 0.7°) are flagged as **intraday turning points**
in the timing table — replicating the "Astro Timings" output in Image 10.

---

## Signal Logic

```
TOTAL  =  Panchanga × 0.35
         + Dasa × 0.30
         + Laghu Parashari × 0.20
         + Aspects × 0.15

BULLISH  if TOTAL >  +1.5
BEARISH  if TOTAL <  −1.5
NEUTRAL  otherwise
```

---

## Output Files

| File | Description |
|------|-------------|
| `astro_dow_2023-01_2024-01.html` | 5-panel interactive Plotly chart |
| `astro_dow_data.csv` | Full data with all astro columns |
| `backtest_dow.html` | Equity curve + trade P&L chart |

---

## Chart Panels (5 rows)

1. **Candlestick + Signal markers** — ▲ green (bullish) / ▼ red (bearish)
2. **Panchanga Score** — bar chart (green/red), threshold lines at ±2
3. **Vimshottari Dasa Score** — Maha/Antar/Pratyantar combination
4. **Laghu Parashari Score** — functional nature of dasa lords vs Lagna
5. **Combined Signal** — cyan line, colour-coded markers, thresholds at ±1.5

Red-shaded vertical bands = inauspicious Yoga periods (Vishkambha, Vajra, etc.)

---

## Intraday Timing Table

```
Time   Hora      Moon Nak            Tithi  Score   Sig  Event
09:30  Jupiter   Hasta               12     +3.20   ▲
09:45  Jupiter   Hasta               12     +2.90   ▲
10:00  Venus     Hasta               12     +3.10   ▲
10:45  Venus     Hasta               12     -0.20   ▲   ⚡ REVERSAL
11:00  Mercury   Hasta               12     -1.40   ▼   Jupiter∠Moon Trine
```

The **Exact Aspect Timings** table shows the moment each planetary
aspect becomes precise — these are the highest-probability turning points.

---

## Extending the System

### Add Yogini Dasa
```python
# Yogini Dasa uses a 36-year cycle with 8 lords
YOGINI_ORDER = ['Mangala','Pingala','Dhanya','Bhramari',
                'Bhadrika','Ulka','Siddha','Sankata']
YOGINI_YEARS = [1, 2, 3, 4, 5, 6, 7, 8]
```

### Add Transit Analysis
```python
# Check transits over natal planets
def check_transit(natal_lon, transit_lon, orb=3.0):
    diff = abs(natal_lon - transit_lon) % 360
    if diff > 180: diff = 360 - diff
    return diff <= orb
```

### Tune signal thresholds
Edit the scoring constants in `astro_trading.py`:
- `VAAR_SCORE` — adjust day-lord weights
- `TITHI_SCORE` — 30-element list for each tithi
- Signal threshold: change `1.5` in `analyze_day()`

---

## Disclaimer

This software is for **research and educational purposes only**.
Astrological correlations with markets are not guaranteed.
Always use proper risk management. Past performance does not
guarantee future results.

---

*"The stars incline, they do not compel."*
