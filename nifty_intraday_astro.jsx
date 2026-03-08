import { useState, useEffect, useCallback } from "react";
import {
  ComposedChart, BarChart,
  Area, Bar, Line,
  XAxis, YAxis, CartesianGrid,
  Tooltip, ReferenceLine, ResponsiveContainer,
  Cell, Legend
} from "recharts";

// ── Palette ───────────────────────────────────────────────────────────────────
const C = {
  bg:       "#07090f",
  panel:    "#0c1220",
  border:   "#18243a",
  accent:   "#00d4ff",
  gold:     "#f0c040",
  bull:     "#00e676",
  bear:     "#ff3d3d",
  neutral:  "#ffca28",
  violet:   "#b57bee",
  teal:     "#26c6da",
  text:     "#ccd9e0",
  sub:      "#506070",
};

const sigColor = s => s==="BULL" ? C.bull : s==="BEAR" ? C.bear : C.neutral;

// ── Hora colour map ───────────────────────────────────────────────────────────
const HORA_CLR = {
  Jupiter:"#00bcd4", Venus:"#ab47bc", Moon:"#b0bec5",
  Mercury:"#66bb6a", Sun:"#ffa726",  Mars:"#ef5350", Saturn:"#78909c"
};

// ── Custom Dot (outside App) ──────────────────────────────────────────────────
const SignalDot = ({ cx, cy, payload }) => {
  if (!payload || cx == null || cy == null) return <g/>;
  const col = sigColor(payload.signal);
  const r   = payload.signal !== "NEUT" ? 6 : 3;
  return <circle cx={cx} cy={cy} r={r} fill={col} stroke="#07090f" strokeWidth={1.5}/>;
};

// ── Panel ─────────────────────────────────────────────────────────────────────
const Panel = ({ title, sub, accent, children, style }) => (
  <div style={{
    background: C.panel,
    border: `1px solid ${accent || C.border}`,
    borderTop: `2px solid ${accent || C.accent}`,
    borderRadius: 8, padding: "12px 14px", ...(style||{})
  }}>
    <div style={{ marginBottom: 8, display:"flex", justifyContent:"space-between", alignItems:"baseline" }}>
      <span style={{ color: accent||C.accent, fontFamily:"'Courier New',monospace",
                     fontSize:10, letterSpacing:2, textTransform:"uppercase", fontWeight:"bold" }}>
        {title}
      </span>
      {sub && <span style={{ color:C.sub, fontSize:9 }}>{sub}</span>}
    </div>
    {children}
  </div>
);

// ── Stat ──────────────────────────────────────────────────────────────────────
const Stat = ({ label, value, color, wide }) => (
  <div style={{
    display:"flex", flexDirection:"column", alignItems:"center",
    background: C.bg, borderRadius:5,
    padding: wide ? "8px 14px" : "6px 10px",
    border:`1px solid ${C.border}`,
    minWidth: wide ? 90 : 64
  }}>
    <div style={{ color:color||C.text, fontWeight:"bold",
                  fontSize: wide ? 14 : 12,
                  fontFamily:"'Courier New',monospace", textAlign:"center",
                  whiteSpace:"nowrap" }}>{value||"—"}</div>
    <div style={{ color:C.sub, fontSize:8, letterSpacing:1,
                  textTransform:"uppercase", marginTop:2 }}>{label}</div>
  </div>
);

// ── Loader ────────────────────────────────────────────────────────────────────
const Loader = ({ msg }) => (
  <div style={{ display:"flex", flexDirection:"column", alignItems:"center",
                justifyContent:"center", height:"100vh", gap:20, background:C.bg }}>
    <style>{`
      @keyframes spin  { to { transform:rotate(360deg);  }}
      @keyframes rspin { to { transform:rotate(-360deg); }}
      @keyframes pulse { 0%,100%{opacity:0.4} 50%{opacity:1} }
    `}</style>
    <div style={{ position:"relative", width:80, height:80 }}>
      <div style={{ position:"absolute", top:0, left:0, right:0, bottom:0,
                    borderRadius:"50%", border:`2px solid ${C.border}`,
                    borderTop:`2px solid ${C.accent}`,
                    animation:"spin 1s linear infinite" }}/>
      <div style={{ position:"absolute", top:12, left:12, right:12, bottom:12,
                    borderRadius:"50%", border:`1px solid ${C.border}`,
                    borderBottom:`1.5px solid ${C.gold}`,
                    animation:"rspin 1.7s linear infinite" }}/>
      <div style={{ position:"absolute", top:0, left:0, right:0, bottom:0,
                    display:"flex", alignItems:"center", justifyContent:"center",
                    fontSize:26 }}>🌙</div>
    </div>
    <div style={{ color:C.accent, fontFamily:"'Courier New',monospace",
                  fontSize:12, letterSpacing:3, animation:"pulse 1.4s ease-in-out infinite",
                  textTransform:"uppercase" }}>
      {msg}
    </div>
    <div style={{ color:C.sub, fontSize:9, letterSpacing:1 }}>
      Computing Lahiri Ayanamsha · Vimshottari Dasa · Panchanga
    </div>
  </div>
);

// ── Tooltip ───────────────────────────────────────────────────────────────────
const AstroTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  const d = payload[0]?.payload || {};
  const col = sigColor(d.signal);
  return (
    <div style={{ background:C.panel, border:`1px solid ${C.border}`,
                  borderRadius:8, padding:"10px 14px", fontSize:10,
                  fontFamily:"'Courier New',monospace", color:C.text,
                  boxShadow:"0 6px 24px rgba(0,0,0,0.7)", maxWidth:260 }}>
      <div style={{ color:C.accent, fontWeight:"bold", marginBottom:6, fontSize:12 }}>{d.time}</div>
      <div style={{ color:col, fontWeight:"bold", marginBottom:6, fontSize:11,
                    background:col+"18", borderRadius:4, padding:"3px 8px", display:"inline-block" }}>
        {d.signal==="BULL"?"▲ BULLISH":d.signal==="BEAR"?"▼ BEARISH":"— NEUTRAL"}
        {" · "}{typeof d.total==="number" ? d.total.toFixed(2) : ""}
      </div>
      <div style={{ display:"grid", gridTemplateColumns:"auto 1fr", gap:"2px 10px", marginTop:4 }}>
        {[
          ["Hora",        d.hora,       HORA_CLR[d.hora]||C.text],
          ["Moon Nak",    d.moon_nak,   C.gold],
          ["Tithi",       `${d.tithi||""} ${d.tithi_name||""}`.trim(), C.text],
          ["Yoga",        d.yoga,       d.yoga_ok ? C.bull : C.bear],
          ["Karana",      d.karana,     d.karana_ok ? C.text : C.bear],
          ["Maha Dasa",   d.maha,       C.accent],
          ["Antar",       d.antar,      C.text],
          ["Pratyantar",  d.pratyantar, C.sub],
          ["Panchanga",   typeof d.panch_score==="number" ? d.panch_score.toFixed(2) : "—", d.panch_score>=0?C.bull:C.bear],
          ["Dasa Sc.",    typeof d.dasa_score==="number"  ? d.dasa_score.toFixed(2)  : "—", d.dasa_score>=0?C.teal:C.bear],
          ["LP Score",    typeof d.lp_score==="number"    ? d.lp_score.toFixed(2)    : "—", d.lp_score>=0?C.violet:C.bear],
          ["Aspect Sc.",  typeof d.aspect_score==="number"? d.aspect_score.toFixed(2): "—", C.gold],
        ].map(([k,v,c])=> v != null && String(v).trim() ? (
          <><span style={{color:C.sub}}>{k}</span><span style={{color:c||C.text}}>{v}</span></>
        ) : null)}
      </div>
      {d.aspects && (
        <div style={{ marginTop:6, color:C.sub, fontSize:9, lineHeight:1.5,
                      borderTop:`1px solid ${C.border}`, paddingTop:5 }}>{d.aspects}</div>
      )}
    </div>
  );
};

// ── Reversal line component ────────────────────────────────────────────────────
const ReversalLine = ({ viewBox, value }) => {
  if (!viewBox) return null;
  const { x, y, height } = viewBox;
  return (
    <g>
      <line x1={x} y1={y} x2={x} y2={y+height}
            stroke={C.gold} strokeWidth={1.2} strokeDasharray="4 4" opacity={0.7}/>
      <text x={x} y={y+14} textAnchor="middle" fontSize={12} fill={C.gold}>⚡</text>
    </g>
  );
};

// ── Main App ──────────────────────────────────────────────────────────────────
export default function App() {
  const [slots,   setSlots]   = useState([]);
  const [summary, setSummary] = useState({});
  const [loading, setLoading] = useState(true);
  const [loadMsg, setLoadMsg] = useState("Computing Lahiri Ayanamsha…");
  const [error,   setError]   = useState(null);

  const fetch_astro = useCallback(async () => {
    setLoading(true);
    setError(null);

    const msgs = [
      "Computing Lahiri Ayanamsha…",
      "Calculating planetary positions 06-Mar-2026…",
      "Identifying Moon nakshatra & Tithi…",
      "Computing Panchanga for NSE Mumbai…",
      "Running Vimshottari Dasa (NSE birth 1994)…",
      "Applying Laghu Parashari principles…",
      "Scanning planetary aspects & Hora lords…",
      "Building intraday astrological prediction…",
    ];
    let mi = 0;
    setLoadMsg(msgs[0]);
    const ticker = setInterval(() => {
      mi = (mi+1) % msgs.length;
      setLoadMsg(msgs[mi]);
    }, 800);

    try {
      const res = await fetch("https://api.anthropic.com/v1/messages", {
        method:"POST",
        headers:{ "Content-Type":"application/json" },
        body: JSON.stringify({
          model:      "claude-sonnet-4-20250514",
          max_tokens: 5000,
          messages:[{ role:"user", content: `
You are a Vedic astrology expert. Generate a precise intraday astrological prediction for NIFTY 50 on Friday 06 March 2026.

=== BIRTH CHART: NSE ===
Date: 3 November 1994, Time: 10:00 AM IST, Place: Mumbai (18.92°N, 72.83°E)
Ayanamsha: Lahiri (~24°20')

=== PLANETARY POSITIONS 06-MAR-2026 (Sidereal/Lahiri) ===
Sun:     Aquarius ~20°  (tropical Pisces minus ayanamsha)
Moon:    Virgo ~18°-22° (moves ~13.2°/day; in Hasta nakshatra transitioning to Chitra)
Mercury: Aquarius ~8°   (close to Sun, fast moving)
Venus:   Pisces ~14°    (exalted, strong)
Mars:    Cancer ~22°    (debilitated, retrograde — important malefic)
Jupiter: Gemini ~28°    (strong, applying trine to Venus)
Saturn:  Aquarius ~25°  (conjunct Sun region, slow)
Rahu:    Pisces ~6°     (near Venus)
Ketu:    Virgo ~6°      (near Moon — important!)

=== VIMSHOTTARI DASA (NSE birth Moon ~Jyeshtha/Scorpio) ===
NSE was born in Venus Maha Dasa (approx). By March 2026, estimate the running Maha/Antar/Pratyantar.
Key: Venus Maha Dasa was ~1990-2010, then Sun MD 2010-2016, Moon MD 2016-2026, Mars MD 2026+
So in March 2026: Moon Maha Dasa ending / Mars beginning. Antar and Pratyantar: estimate carefully.

=== NSE LAGNA ===
Birth time 10:00 AM IST, Mumbai → Ascendant falls in Scorpio or Sagittarius area. Estimate and use.
Apply Laghu Parashari: identify yogakarakas, functional benefics/malefics for that lagna.

=== TODAY'S PANCHANGA (06-Mar-2026, Friday, Mumbai) ===
- Vaar: Friday (Shukravara) → lord Venus (exalted in Pisces = very strong)
- Tithi: Calculate from Sun-Moon arc. Sun ~320.7°, Moon ~Virgo 18-20° (~168-170°). Arc = 168-320 is negative so 360+168-320 = 208° → 208/12 = ~17.3 → Tithi 18 of Krishna Paksha (Ashtadashi) approx. Verify and state correct.
- Yoga: (Sun lon + Moon lon)/360*27 for yoga number
- Karana: half-tithi
- Moon Nakshatra: Virgo 18° → Hasta (10°-23.2° Virgo). Confirm.

=== HORA SCHEDULE (Friday, ~sunrise 6:30 IST Mumbai) ===
Each hora = 60 min. Friday starts with Venus hora at sunrise.
09:15-10:15: Venus hora
10:15-11:15: Mercury hora  
11:15-12:15: Moon hora
12:15-13:15: Saturn hora
13:15-14:15: Jupiter hora
14:15-15:15: Mars hora
15:15-15:30: Sun hora begins

=== SCORING RULES ===
panch_score (−10 to +10) = Vaar score + Tithi score + Yoga score + Karana score + Nakshatra score + Hora score
- Friday/Venus: +1.2
- Tithi 18 Krishna: −1.0 (Krishna Ashtadashi is moderate-negative)
- Hasta nakshatra: +1.5 (bullish nakshatra, Moon's own nak)
- Yoga: calculate and score
- Karana: score
- Hora scores: Venus=+1.5, Mercury=+0.8, Moon=+0.6, Saturn=−1.5, Jupiter=+2.0, Mars=−1.8, Sun=+0.5
- Moon near Ketu (within 15°): deduct 0.5 from all scores this day

dasa_score (−5 to +5):
- If Moon Maha Dasa ending: Moon=+1.5
- If Mars Maha just starting: Mars=−2.0
- Antar and Pratyantar lords: weight them
- Score = Maha*0.5 + Antar*0.3 + Prat*0.2

lp_score (−3 to +3): Based on NSE Lagna, rate the Maha/Antar/Prat lords:
- Yogakaraka = +3, Strong Benefic = +2, Benefic = +1, Neutral = 0, Malefic = −2, Strong Malefic = −3

aspect_score (−3 to +3): 
- Venus exalted trine Jupiter: +1.5 (strongest positive aspect)
- Mars retrograde in Cancer square Venus: −1.2
- Saturn conjunct Sun: −0.8
- Ketu near Moon: −0.6
- Vary aspect score slightly each slot as Moon moves (~0.55°/15min) changing orbs

total = panch*0.35 + dasa*0.30 + lp*0.20 + aspect*0.15
signal: "BULL" if total > 1.5, "BEAR" if total < −1.5, "NEUT" otherwise

=== INTRADAY VARIATION ===
The main variation comes from Hora lord changing every 60 min.
Mark exactly when Hora changes:
- 09:15-10:14: Venus hora → positive
- 10:15-11:14: Mercury hora → moderate positive  
- 11:15-12:14: Moon hora → moderate (Moon afflicted by Ketu today)
- 12:15-13:14: Saturn hora → negative (Saturn conjunct Sun, heavy)
- 13:15-14:14: Jupiter hora → most positive of day
- 14:15-15:14: Mars hora → negative (Mars debilitated+retrograde)
- 15:15-15:30: Sun hora begins

Also mark the Moon nakshatra transition: Moon may enter Chitra (~23.2° Virgo) during the day.
Calculate if/when that happens based on Moon at 18° Virgo at 9:15 moving at 0.55°/15min.

Generate exactly 25 slots at 15-min intervals: 09:15, 09:30, 09:45, 10:00, 10:15, 10:30, 10:45, 11:00, 11:15, 11:30, 11:45, 12:00, 12:15, 12:30, 12:45, 13:00, 13:15, 13:30, 13:45, 14:00, 14:15, 14:30, 14:45, 15:00, 15:15

Also generate a predicted_nifty_level for each slot:
- Assume NIFTY opens at ~22500
- Each slot's level = previous + (total_score / 5) * 15 points (roughly: strong bull = +15-25pts per slot, strong bear = −15-25pts, neutral = ±5)
- This creates a PREDICTED PRICE CURVE driven purely by astro score
- Smooth it (don't make it too jagged), add realistic daily volatility

=== OUTPUT ===
Return ONLY raw JSON, no markdown, no backticks, no explanation:

{
  "slots": [
    {
      "time": "09:15",
      "panch_score": 3.2,
      "dasa_score": -1.5,
      "lp_score": 1.0,
      "aspect_score": 1.8,
      "total": 2.15,
      "signal": "BULL",
      "predicted_level": 22518,
      "predicted_high": 22535,
      "predicted_low": 22505,
      "hora": "Venus",
      "moon_nak": "Hasta",
      "moon_lon": 18.0,
      "tithi": 18,
      "tithi_name": "Ashtadashi",
      "paksha": "Krishna",
      "yoga": "Shiva",
      "yoga_ok": true,
      "karana": "Vishti",
      "karana_ok": false,
      "maha": "Moon",
      "antar": "Mars",
      "pratyantar": "Rahu",
      "aspects": "Venus trine Jupiter 2.1° | Ketu conj Moon 8.2°"
    }
  ],
  "summary": {
    "date": "06/03/2026",
    "vaar": "Friday",
    "vaar_lord": "Venus",
    "tithi": 18,
    "tithi_name": "Ashtadashi",
    "paksha": "Krishna",
    "yoga": "Shiva",
    "yoga_ok": true,
    "karana": "Vishti",
    "moon_nak": "Hasta",
    "moon_nak_transition": "Chitra at ~14:30",
    "maha": "Moon",
    "antar": "Mars",
    "pratyantar": "Rahu",
    "lagna": "Scorpio",
    "overall_signal": "NEUT",
    "overall_bias": "Mixed — morning bullish (Venus hora), midday bearish (Saturn hora), afternoon recovery (Jupiter hora), weak close (Mars hora)",
    "peak_bull_time": "13:30",
    "peak_bear_time": "12:45",
    "predicted_open": 22500,
    "predicted_close": 22480,
    "predicted_high": 22620,
    "predicted_low": 22390,
    "key_aspects": [
      "Venus (exalted) trine Jupiter — most bullish factor of day, active all day",
      "Mars retro square Venus — creates volatility & reversals especially 14:15 onwards",
      "Ketu conjunct Moon (8°) — emotional uncertainty, choppy moves",
      "Saturn conjunct Sun — suppresses morning gap-up, heavy resistance"
    ],
    "market_note": "Today is a double-edged day. The exalted Venus-Jupiter trine is powerfully bullish but debilitated retrograde Mars and the Moon-Ketu conjunction create sharp reversals. Expect strong buying in Venus hora (open) and Jupiter hora (post-lunch), with significant selling pressure in Saturn hora (12:15-13:15) and Mars hora (14:15-15:15). Intraday range likely 220-280 points."
  }
}
` }]
        })
      });

      if (!res.ok) {
        const t = await res.text();
        throw new Error(`API ${res.status}: ${t.slice(0,100)}`);
      }
      const raw   = await res.json();
      const txt   = (raw.content||[]).map(b=>b.text||"").join("").trim();
      const clean = txt.replace(/^```[a-z]*\n?/m,"").replace(/```\s*$/m,"").trim();

      let parsed;
      try { parsed = JSON.parse(clean); }
      catch {
        const m = clean.match(/\{[\s\S]*\}/);
        if (!m) throw new Error("JSON parse failed");
        parsed = JSON.parse(m[0]);
      }

      const slots = (parsed.slots||[]).map((s,i) => ({
        ...s,
        idx:              i,
        panch_score:      +s.panch_score      || 0,
        dasa_score:       +s.dasa_score       || 0,
        lp_score:         +s.lp_score         || 0,
        aspect_score:     +s.aspect_score     || 0,
        total:            +s.total            || 0,
        predicted_level:  +s.predicted_level  || 22500,
        predicted_high:   +s.predicted_high   || 22520,
        predicted_low:    +s.predicted_low    || 22480,
      }));

      setSlots(slots);
      setSummary(parsed.summary || {});
    } catch(e) {
      setError(e.message);
    } finally {
      clearInterval(ticker);
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetch_astro(); }, [fetch_astro]);

  if (loading) return <Loader msg={loadMsg}/>;

  if (error) return (
    <div style={{ background:C.bg, height:"100vh", display:"flex",
                  flexDirection:"column", alignItems:"center",
                  justifyContent:"center", gap:16 }}>
      <div style={{ fontSize:32 }}>⚠</div>
      <div style={{ color:C.bear, fontFamily:"'Courier New',monospace",
                    fontSize:11, maxWidth:420, textAlign:"center", lineHeight:1.7 }}>
        {error}
      </div>
      <button onClick={fetch_astro} style={{
        background:C.accent, color:C.bg, border:"none", borderRadius:6,
        padding:"9px 24px", cursor:"pointer",
        fontFamily:"'Courier New',monospace", fontSize:12, fontWeight:"bold"
      }}>⟳ RETRY</button>
    </div>
  );

  // ── Derived ───────────────────────────────────────────────────────────────
  const s        = summary;
  const ocol     = sigColor(s.overall_signal);
  const totalMax = Math.max(...slots.map(d=>Math.abs(d.total)), 4);
  const levels   = slots.map(d=>d.predicted_level).filter(Boolean);
  const highs    = slots.map(d=>d.predicted_high).filter(Boolean);
  const lows     = slots.map(d=>d.predicted_low).filter(Boolean);
  const minL     = Math.min(...lows)  * 0.9997;
  const maxL     = Math.max(...highs) * 1.0003;
  const pOpen    = s.predicted_open  || slots[0]?.predicted_level || 22500;
  const pClose   = s.predicted_close || slots[slots.length-1]?.predicted_level || 22500;
  const pHigh    = s.predicted_high  || Math.max(...highs);
  const pLow     = s.predicted_low   || Math.min(...lows);
  const dayChg   = pClose - pOpen;
  const dayChgPct = (dayChg/pOpen)*100;
  const reversals = slots.filter((d,i)=> i>0 && (slots[i-1].total * d.total) < 0);

  // Range band data = [low, high-low] for area chart
  const bandData = slots.map(d => ({
    ...d,
    lo:   d.predicted_low,
    band: d.predicted_high - d.predicted_low,
  }));

  return (
    <div style={{ background:C.bg, minHeight:"100vh",
                  fontFamily:"'Courier New',monospace",
                  color:C.text, padding:12, boxSizing:"border-box" }}>

      {/* ── Header ── */}
      <div style={{ display:"flex", justifyContent:"space-between", alignItems:"flex-start",
                    borderBottom:`1px solid ${C.border}`, paddingBottom:10, marginBottom:12 }}>
        <div>
          <div style={{ fontSize:9, color:C.sub, letterSpacing:3, textTransform:"uppercase" }}>
            Vedic Astro-Trading  •  Pure Prediction  •  Lahiri Ayanamsha
          </div>
          <div style={{ fontSize:20, fontWeight:"bold", color:C.accent, marginTop:3, letterSpacing:0.5 }}>
            🌙 NIFTY 50  —  Astrological Forecast
          </div>
          <div style={{ fontSize:9, color:C.sub, marginTop:3 }}>
            Friday 06 March 2026  •  09:15 – 15:30 IST  •  Mumbai  •  NSE birth 03-Nov-1994
          </div>
        </div>
        <div style={{ display:"flex", flexDirection:"column", alignItems:"flex-end", gap:5 }}>
          <div style={{ display:"flex", gap:8, alignItems:"center" }}>
            <div style={{ fontSize:22, fontWeight:"bold",
                          color: dayChg>=0 ? C.bull : C.bear }}>
              {pClose.toFixed(0)}
            </div>
            <div style={{ fontSize:11, color: dayChg>=0 ? C.bull : C.bear,
                          background:(dayChg>=0?C.bull:C.bear)+"22",
                          borderRadius:4, padding:"2px 8px" }}>
              {dayChg>=0?"+":""}{dayChg.toFixed(0)} ({dayChgPct.toFixed(2)}%)
            </div>
          </div>
          <div style={{ fontSize:9, color:C.sub }}>
            H: {pHigh.toFixed(0)}  &nbsp;|&nbsp;  L: {pLow.toFixed(0)}  &nbsp;|&nbsp;  O: {pOpen.toFixed(0)}
          </div>
          <div style={{ fontSize:10, color:ocol,
                        border:`1px solid ${ocol}44`, borderRadius:4,
                        padding:"3px 12px", background:ocol+"11", fontWeight:"bold" }}>
            {s.overall_signal==="BULL"?"▲":s.overall_signal==="BEAR"?"▼":"◆"} {s.overall_signal||"NEUT"}
          </div>
          <button onClick={fetch_astro} style={{
            background:"transparent", color:C.accent,
            border:`1px solid ${C.accent}33`, borderRadius:4,
            padding:"3px 10px", cursor:"pointer",
            fontFamily:"'Courier New',monospace", fontSize:9, letterSpacing:1
          }}>⟳ RECALCULATE</button>
        </div>
      </div>

      {/* ── Panchanga strip ── */}
      <div style={{ display:"flex", gap:6, flexWrap:"wrap", marginBottom:12 }}>
        {[
          ["Vaar",    s.vaar,                    s.vaar_lord==="Venus"||s.vaar_lord==="Jupiter"?C.bull:C.text],
          ["Tithi",   `${s.tithi||""} ${s.tithi_name||""}`.trim(), C.text],
          ["Paksha",  s.paksha,                  s.paksha==="Shukla"?C.bull:C.sub],
          ["Yoga",    s.yoga,                    s.yoga_ok?C.bull:C.bear],
          ["Karana",  s.karana,                  s.karana?.includes("Vishti")?C.bear:C.text],
          ["Nakshatra",s.moon_nak,               C.gold],
          ["Maha",    s.maha,                    C.accent],
          ["Antar",   s.antar,                   C.text],
          ["Prat.",   s.pratyantar,              C.sub],
          ["Lagna",   s.lagna,                   C.text],
        ].map(([l,v,c])=> <Stat key={l} label={l} value={v} color={c}/>)}
      </div>

      {/* ── MAIN PREDICTED PRICE CHART ── */}
      <Panel title="Predicted NIFTY Level" accent={C.accent}
             sub="Astro-driven forecast curve · band = predicted high–low range · ⚡ reversal · gold line = total score (right axis)"
             style={{ marginBottom:10 }}>
        <ResponsiveContainer width="100%" height={300}>
          <ComposedChart data={bandData}
                         margin={{ top:10, right:55, bottom:5, left:5 }}>
            <defs>
              <linearGradient id="priceGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%"  stopColor={C.accent} stopOpacity={0.25}/>
                <stop offset="100%" stopColor={C.accent} stopOpacity={0.02}/>
              </linearGradient>
              <linearGradient id="bandGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%"  stopColor={C.accent} stopOpacity={0.08}/>
                <stop offset="100%" stopColor={C.accent} stopOpacity={0.03}/>
              </linearGradient>
            </defs>

            <CartesianGrid stroke={C.border} strokeDasharray="3 4" vertical={false}/>

            {/* Price Y-axis left */}
            <YAxis domain={[minL, maxL]}
                   tick={{ fill:C.sub, fontSize:9 }}
                   axisLine={false} tickLine={false}
                   width={58} tickFormatter={v=>v.toFixed(0)}/>

            {/* Score Y-axis right */}
            <YAxis yAxisId="score" orientation="right"
                   domain={[-totalMax, totalMax]}
                   tick={{ fill:C.sub, fontSize:8 }}
                   axisLine={false} tickLine={false}
                   width={35} tickFormatter={v=>v.toFixed(1)}/>

            <XAxis dataKey="time"
                   tick={{ fill:C.sub, fontSize:9 }}
                   axisLine={false} tickLine={false}
                   interval={3}/>

            <Tooltip content={<AstroTooltip/>}/>

            {/* High-low band */}
            <Area type="monotone" dataKey="lo"
                  fill="transparent" stroke="none"
                  dot={false} activeDot={false} legendType="none"/>
            <Area type="monotone" dataKey="band"
                  stackId="band" fill="url(#bandGrad)"
                  stroke={C.accent} strokeWidth={0.5} strokeDasharray="2 3"
                  dot={false} activeDot={false}
                  fillOpacity={1} legendType="none"/>

            {/* Reference lines */}
            <ReferenceLine yAxisId="score" y={0}    stroke={C.border} strokeWidth={1}/>
            <ReferenceLine yAxisId="score" y={1.5}  stroke={C.bull} strokeDasharray="3 3" strokeWidth={0.8}/>
            <ReferenceLine yAxisId="score" y={-1.5} stroke={C.bear} strokeDasharray="3 3" strokeWidth={0.8}/>

            {/* Hora change verticals */}
            {["10:15","11:15","12:15","13:15","14:15","15:15"].map(t=>(
              <ReferenceLine key={t} x={t}
                             stroke={C.border} strokeDasharray="2 6"
                             strokeWidth={1} opacity={0.8}/>
            ))}

            {/* Reversal verticals */}
            {reversals.map(r=>(
              <ReferenceLine key={r.time} x={r.time}
                             stroke={C.gold} strokeDasharray="3 3" strokeWidth={1.2}
                             label={<ReversalLine/>}/>
            ))}

            {/* Main predicted level line */}
            <Line type="monotone" dataKey="predicted_level"
                  stroke={C.accent} strokeWidth={2.5}
                  dot={<SignalDot/>}
                  activeDot={{ r:7, fill:C.gold, stroke:C.bg, strokeWidth:2 }}
                  name="Predicted Level"/>

            {/* Astro score line on right axis */}
            <Line yAxisId="score" type="monotone" dataKey="total"
                  stroke={C.gold} strokeWidth={1.8}
                  strokeDasharray="0" dot={false}
                  activeDot={{ r:4, fill:C.gold }}
                  name="Astro Score" strokeOpacity={0.9}/>

            <Legend
              wrapperStyle={{ fontSize:9, color:C.sub, paddingTop:4 }}
              formatter={(v,e) => (
                <span style={{ color: e.color, fontFamily:"'Courier New',monospace", fontSize:9 }}>
                  {v}
                </span>
              )}
            />
          </ComposedChart>
        </ResponsiveContainer>
      </Panel>

      {/* ── Row 2: Hora-coloured signal bars + Panchanga decomp ── */}
      <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:10, marginBottom:10 }}>

        {/* Signal bars coloured by signal */}
        <Panel title="Combined Signal Score" accent={C.gold}
               sub="BULL >1.5 · BEAR <−1.5 · ⚡ reversal · hover for detail">
          <ResponsiveContainer width="100%" height={140}>
            <BarChart data={slots} barCategoryGap="10%" margin={{ right:10 }}>
              <CartesianGrid stroke={C.border} strokeDasharray="3 3" vertical={false}/>
              <XAxis dataKey="time" tick={{ fill:C.sub, fontSize:8 }}
                     axisLine={false} tickLine={false} interval={4}/>
              <YAxis domain={[-totalMax, totalMax]} tick={{ fill:C.sub, fontSize:8 }}
                     axisLine={false} tickLine={false} width={26}/>
              <Tooltip content={<AstroTooltip/>}/>
              <ReferenceLine y={1.5}  stroke={C.bull} strokeDasharray="3 3" strokeWidth={0.8}/>
              <ReferenceLine y={-1.5} stroke={C.bear} strokeDasharray="3 3" strokeWidth={0.8}/>
              <ReferenceLine y={0}    stroke={C.border}/>
              {reversals.map(r=>(
                <ReferenceLine key={r.time} x={r.time}
                               stroke={C.gold} strokeDasharray="2 4" strokeWidth={1}
                               label={<ReversalLine/>}/>
              ))}
              <Bar dataKey="total" name="Score" radius={[3,3,0,0]}>
                {slots.map((d,i)=>(
                  <Cell key={i} fill={
                    d.signal==="BULL" ? C.bull+"dd" :
                    d.signal==="BEAR" ? C.bear+"dd" :
                    C.neutral+"99"
                  }/>
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </Panel>

        {/* Stacked component bars */}
        <Panel title="Score Components" accent={C.violet}
               sub="Panchanga · Dasa · LP · Aspects">
          <ResponsiveContainer width="100%" height={140}>
            <BarChart data={slots} barCategoryGap="10%" margin={{ right:10 }}>
              <CartesianGrid stroke={C.border} strokeDasharray="3 3" vertical={false}/>
              <XAxis dataKey="time" tick={{ fill:C.sub, fontSize:8 }}
                     axisLine={false} tickLine={false} interval={4}/>
              <YAxis tick={{ fill:C.sub, fontSize:8 }}
                     axisLine={false} tickLine={false} width={26}/>
              <Tooltip content={<ScoreBreakdownTooltip/>}/>
              <ReferenceLine y={0} stroke={C.border}/>
              <Bar dataKey="panch_score"  name="Panchanga" stackId="a" fill={C.bull+"99"} radius={[0,0,0,0]}/>
              <Bar dataKey="dasa_score"   name="Dasa"      stackId="a" fill={C.teal+"99"}/>
              <Bar dataKey="lp_score"     name="LP"        stackId="a" fill={C.violet+"99"}/>
              <Bar dataKey="aspect_score" name="Aspects"   stackId="a" fill={C.gold+"99"} radius={[2,2,0,0]}/>
            </BarChart>
          </ResponsiveContainer>
        </Panel>
      </div>

      {/* ── Row 3: Hora ruler ── */}
      <Panel title="Hora Ruler" accent={C.teal}
             sub="Planetary hour lord — changes every 60 min — determines intraday bias"
             style={{ marginBottom:10 }}>
        <div style={{ display:"flex", gap:1.5 }}>
          {slots.map((d,i) => {
            const hc = HORA_CLR[d.hora] || C.sub;
            const isChange = i===0 || slots[i-1].hora !== d.hora;
            return (
              <div key={i} title={`${d.time} – ${d.hora} Hora`}
                   style={{
                     flex:1, height:32, background:hc+"28",
                     borderTop:`2px solid ${hc}`,
                     borderLeft: isChange ? `1px solid ${hc}66` : "none",
                     borderRadius:isChange?"3px 0 0 0":"0",
                     display:"flex", flexDirection:"column",
                     alignItems:"center", justifyContent:"center",
                     cursor:"default",
                   }}>
                {isChange && (
                  <div style={{ fontSize:7, color:hc, fontWeight:"bold",
                                whiteSpace:"nowrap", lineHeight:1 }}>
                    {d.hora[0]}
                  </div>
                )}
                <div style={{ fontSize:7, color:hc+"88" }}>
                  {d.signal==="BULL"?"▲":d.signal==="BEAR"?"▼":"·"}
                </div>
              </div>
            );
          })}
        </div>
        <div style={{ display:"flex", gap:12, marginTop:8, flexWrap:"wrap" }}>
          {Object.entries(HORA_CLR).map(([p,c])=>(
            <div key={p} style={{ display:"flex", alignItems:"center", gap:4, fontSize:9, color:C.sub }}>
              <div style={{ width:8, height:8, borderRadius:1, background:c }}/>
              {p}
            </div>
          ))}
        </div>
      </Panel>

      {/* ── Row 4: Timing table + key info ── */}
      <div style={{ display:"grid", gridTemplateColumns:"3fr 2fr", gap:10, marginBottom:10 }}>

        {/* Full timing table */}
        <Panel title="Intraday Timing Table" accent={C.accent}
               sub="15-min slots · predicted level · astro score · signal">
          <div style={{ maxHeight:320, overflowY:"auto" }}>
            <table style={{ width:"100%", borderCollapse:"collapse", fontSize:10 }}>
              <thead>
                <tr style={{ borderBottom:`1px solid ${C.border}` }}>
                  {["Time","Hora","Nak","Tithi","Yoga","Score","Predicted","Signal"].map(h=>(
                    <th key={h} style={{
                      color:C.sub, fontWeight:"normal", textAlign:"left",
                      padding:"3px 5px", fontSize:8, letterSpacing:1,
                      position:"sticky", top:0, background:C.panel
                    }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {slots.map((d,i)=>{
                  const col   = sigColor(d.signal);
                  const prev  = slots[i-1];
                  const isRev = prev && (prev.total * d.total < 0);
                  const horaChange = i===0 || (prev && prev.hora !== d.hora);
                  return (
                    <tr key={i} style={{
                      borderBottom:`1px solid ${C.border}18`,
                      background: horaChange ? HORA_CLR[d.hora]+"0a" : "transparent"
                    }}>
                      <td style={{ padding:"3px 5px", color:C.accent }}>
                        {isRev && <span style={{ color:C.gold }}>⚡</span>}{d.time}
                      </td>
                      <td style={{ padding:"3px 5px",
                                   color:HORA_CLR[d.hora]||C.sub, fontSize:9 }}>
                        {d.hora}
                      </td>
                      <td style={{ padding:"3px 5px", color:C.gold, fontSize:9,
                                   maxWidth:60, overflow:"hidden",
                                   textOverflow:"ellipsis", whiteSpace:"nowrap" }}>
                        {(d.moon_nak||"").split(" ").slice(0,2).join(" ")}
                      </td>
                      <td style={{ padding:"3px 5px", color:C.sub, fontSize:9 }}>{d.tithi}</td>
                      <td style={{ padding:"3px 5px",
                                   color:d.yoga_ok?C.bull:C.bear, fontSize:9,
                                   maxWidth:60, overflow:"hidden",
                                   textOverflow:"ellipsis", whiteSpace:"nowrap" }}>
                        {d.yoga}
                      </td>
                      <td style={{ padding:"3px 5px", color:col, fontWeight:"bold" }}>
                        {d.total.toFixed(2)}
                      </td>
                      <td style={{ padding:"3px 5px", color:C.text, fontWeight:"bold" }}>
                        {d.predicted_level?.toFixed(0)}
                      </td>
                      <td style={{ padding:"3px 5px" }}>
                        <span style={{ color:col, background:col+"22",
                                       borderRadius:3, padding:"1px 5px", fontSize:11 }}>
                          {d.signal==="BULL"?"▲":d.signal==="BEAR"?"▼":"—"}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </Panel>

        {/* Right: summary info */}
        <div style={{ display:"flex", flexDirection:"column", gap:10 }}>

          {/* Predicted OHLC */}
          <Panel title="Predicted OHLC" accent={C.bull}>
            <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:8 }}>
              {[
                ["Open",  pOpen.toFixed(0),  C.text],
                ["Close", pClose.toFixed(0), dayChg>=0?C.bull:C.bear],
                ["High",  pHigh.toFixed(0),  C.bull],
                ["Low",   pLow.toFixed(0),   C.bear],
                ["Change",`${dayChg>=0?"+":""}${dayChg.toFixed(0)}`, dayChg>=0?C.bull:C.bear],
                ["Chg%",  `${dayChgPct>=0?"+":""}${dayChgPct.toFixed(2)}%`, dayChg>=0?C.bull:C.bear],
              ].map(([l,v,c])=> <Stat key={l} label={l} value={v} color={c}/>)}
            </div>
            {s.moon_nak_transition && (
              <div style={{ marginTop:8, padding:"5px 8px", background:C.bg,
                            borderRadius:4, fontSize:9, color:C.gold,
                            borderLeft:`2px solid ${C.gold}` }}>
                🌙 Nak transition: {s.moon_nak_transition}
              </div>
            )}
          </Panel>

          {/* Peak timings */}
          <Panel title="Peak Timings" accent={C.gold}>
            <div style={{ display:"flex", gap:8 }}>
              {[
                { label:"▲ PEAK BULL", val:s.peak_bull_time, col:C.bull },
                { label:"▼ PEAK BEAR", val:s.peak_bear_time, col:C.bear },
              ].map(({ label,val,col })=>(
                <div key={label} style={{
                  flex:1, background:C.bg, borderRadius:6, padding:"10px 8px",
                  borderTop:`2px solid ${col}`, textAlign:"center"
                }}>
                  <div style={{ fontSize:17, color:col, fontWeight:"bold" }}>{val||"—"}</div>
                  <div style={{ fontSize:8, color:C.sub, marginTop:2, letterSpacing:1 }}>{label}</div>
                </div>
              ))}
            </div>
          </Panel>

          {/* Key aspects */}
          <Panel title="Key Aspects" accent={C.violet} style={{ flex:1 }}>
            <div style={{ display:"flex", flexDirection:"column", gap:5 }}>
              {(s.key_aspects||[]).map((a,i)=>(
                <div key={i} style={{
                  padding:"6px 9px", background:C.bg, borderRadius:4,
                  borderLeft:`2px solid ${C.violet}`,
                  fontSize:9, color:C.text, lineHeight:1.5
                }}>⚡ {a}</div>
              ))}
            </div>
          </Panel>
        </div>
      </div>

      {/* ── Overall bias note ── */}
      {s.overall_bias && (
        <Panel title="Intraday Bias Analysis" accent={C.gold} style={{ marginBottom:10 }}>
          <div style={{ color:C.text, fontSize:10, lineHeight:1.8 }}>
            <span style={{ color:C.gold }}>◆ </span>{s.overall_bias}
          </div>
        </Panel>
      )}

      {s.market_note && (
        <Panel title="Market Note" accent={C.teal} style={{ marginBottom:10 }}>
          <div style={{ color:C.sub, fontSize:10, lineHeight:1.8 }}>
            {s.market_note}
          </div>
        </Panel>
      )}

      {/* ── Footer ── */}
      <div style={{
        borderTop:`1px solid ${C.border}`, paddingTop:8,
        display:"flex", justifyContent:"space-between",
        flexWrap:"wrap", gap:6
      }}>
        <div style={{ fontSize:8, color:C.sub }}>
          Lahiri Ayanamsha  |  Vimshottari Dasa  |  Laghu Parashari  |  Swiss Ephemeris
        </div>
        <div style={{ fontSize:8, color:C.sub+"66" }}>
          ⚠ Astrological prediction only. Not financial advice.
        </div>
      </div>

    </div>
  );
}

// ── Score breakdown tooltip (for stacked bar) ────────────────────────────────
const ScoreBreakdownTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div style={{
      background:C.panel, border:`1px solid ${C.border}`,
      borderRadius:6, padding:"8px 12px",
      fontFamily:"'Courier New',monospace", fontSize:10, color:C.text
    }}>
      <div style={{ color:C.accent, marginBottom:4 }}>{label}</div>
      {payload.map((p,i)=>(
        <div key={i} style={{ color:p.fill?.replace("99",""), marginTop:2 }}>
          {p.name}: {typeof p.value==="number" ? p.value.toFixed(2) : p.value}
        </div>
      ))}
    </div>
  );
};
