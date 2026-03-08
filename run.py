#!/usr/bin/env python3
"""
AstroTrading — Main Runner
═══════════════════════════
Usage examples:

  # Daily report for today (Dow Jones)
  python run.py --market DOW --report

  # Analysis + chart for 2023
  python run.py --market DOW --start 2023-01-01 --end 2024-01-01

  # Backtest on Nifty 2022-2023
  python run.py --market NIFTY --start 2022-01-01 --end 2023-12-31 --backtest

  # Intraday timings for today (Bank Nifty)
  python run.py --market BANKNIFTY --intraday

  # Intraday with 5-min bars for a specific date
  python run.py --market NIFTY --start 2024-01-15 --end 2024-01-16 --interval 5m --intraday
"""

import argparse
import sys
from datetime import datetime
import pytz

# Ensure UTF-8 output on Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from astro_trading import AstroMarket
from backtest import AstroBacktester


def main():
    parser = argparse.ArgumentParser(
        description='Vedic Astro-Trading System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument('--market',   choices=['DOW','NIFTY','BANKNIFTY'],
                        default='DOW', help='Market to analyse')
    parser.add_argument('--start',    default='2023-01-01',
                        help='Start date YYYY-MM-DD')
    parser.add_argument('--end',      default='2024-01-01',
                        help='End date YYYY-MM-DD')
    parser.add_argument('--interval', default='1d',
                        choices=['1d','1h','30m','15m','5m'],
                        help='Bar interval (intraday bars need premium yfinance)')
    parser.add_argument('--report',   action='store_true',
                        help='Print detailed daily report for today')
    parser.add_argument('--intraday', action='store_true',
                        help='Print intraday timing table for today (or --start date)')
    parser.add_argument('--backtest', action='store_true',
                        help='Run simple backtest on the date range')
    parser.add_argument('--no-chart', action='store_true',
                        help='Skip generating HTML chart')
    args = parser.parse_args()

    print()
    print('╔══════════════════════════════════════════════════════╗')
    print('║   🌙  VEDIC ASTRO-TRADING SYSTEM  v2.0              ║')
    print('║   Lahiri Ayanamsha | Vimshottari Dasa | Panchanga   ║')
    print('║   Laghu Parashari  | Planetary Aspects              ║')
    print('╚══════════════════════════════════════════════════════╝')
    print(f'   Market   : {args.market}')
    print(f'   Period   : {args.start}  →  {args.end}')
    print(f'   Interval : {args.interval}')
    print()

    am = AstroMarket(market=args.market)
    tz = am.tz

    # ── Daily report ────────────────────────────────────────────
    if args.report:
        today = datetime.now(tz)
        am.daily_report(today)

    # ── Intraday timings ─────────────────────────────────────────
    if args.intraday:
        try:
            date_dt = tz.localize(datetime.strptime(args.start, '%Y-%m-%d'))
        except Exception:
            date_dt = datetime.now(tz)

        print(f'\n  ⏰  INTRADAY TIMINGS  —  {am.label}')
        print(f'      {date_dt.strftime("%A %d %B %Y")}')
        print('  ' + '─' * 68)

        timings_df, exact_df = am.intraday_timings(date_dt, interval_min=15)

        print(f'  {"Time":6}  {"Hora":8}  {"Moon Nak":20}  '
              f'{"Tithi":5}  {"Score":6}  {"Sig":4}  Event')
        print('  ' + '─' * 68)
        for _, r in timings_df.iterrows():
            ev = r['Event'][:35] if r['Event'] else ''
            arrow = '▲' if r['Signal'] == 'UP' else '▼'
            print(f"  {r['Time']:6}  {r['Hora']:8}  {r['Moon Nak']:20}  "
                  f"{r['Tithi']:5}  {r['Score']:+6.2f}  {arrow:4}  {ev}")

        if not exact_df.empty:
            print(f'\n  ⚡  EXACT ASPECT TIMINGS (Image-10 style)')
            print('  ' + '─' * 60)
            print(f'  {"Time":6}  {"Planet1":10}  {"Planet2":10}  {"Aspect":18}  Angle')
            print('  ' + '─' * 60)
            for _, r in exact_df.iterrows():
                print(f"  {r['time']:6}  {r['planet1']:10}  {r['planet2']:10}"
                      f"  {r['aspect']:18}  {r['angle']}°")

    # ── Main analysis + chart ────────────────────────────────────
    if not args.report and not args.intraday:
        df, fig = am.run(args.start, args.end, args.interval)

        # ── Backtest ────────────────────────────────────────────
        if args.backtest:
            bt = AstroBacktester(initial_capital=100_000)
            summary, trades = bt.run(df)
            bt.print_summary(summary)

            if not args.no_chart:
                bt_fig = bt.plot(df, summary, trades, am.label)
                bt_fig.write_html(f'backtest_{args.market.lower()}.html')
                print(f'  📊 Backtest chart → backtest_{args.market.lower()}.html')

        if not args.no_chart:
            out = f'astro_{args.market.lower()}_{args.start[:7]}_{args.end[:7]}.html'
            fig.write_html(out)
            print(f'\n  ✅ Chart saved → {out}')
            print('     Open in any browser (interactive with hover tooltips)\n')

        # Save CSV
        csv_out = f'astro_{args.market.lower()}_data.csv'
        df.to_csv(csv_out)
        print(f'  ✅ Data saved  → {csv_out}\n')

        return df, fig

    print()


if __name__ == '__main__':
    main()
