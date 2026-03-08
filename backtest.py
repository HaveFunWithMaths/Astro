#!/usr/bin/env python3
"""
AstroTrading – Backtesting Engine
Evaluates how well astro signals correlate with next-day / intraday moves.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict


class AstroBacktester:
    """
    Simple signal-based backtest:
      BULLISH signal → go long at next open, exit at next close.
      BEARISH signal → go short at next open, exit at next close.
      NEUTRAL        → flat / no trade.
    """

    def __init__(self, initial_capital: float = 100_000):
        self.initial_capital = initial_capital

    def run(self, df: pd.DataFrame) -> Dict:
        """
        df must have columns: Open, High, Low, Close, signal
        Returns summary dict and trade log DataFrame.
        """
        cap    = self.initial_capital
        trades = []
        equity = [cap]
        pos    = 0          # 0=flat, 1=long, -1=short
        entry_price = 0.0
        entry_date  = None

        for i in range(len(df) - 1):
            row  = df.iloc[i]
            nxt  = df.iloc[i + 1]
            sig  = row.get('signal', 'NEUTRAL')
            ep   = float(nxt['Open'])   # enter next day open
            xp   = float(nxt['Close'])  # exit next day close

            if sig == 'BULLISH':
                pnl = (xp - ep) / ep * cap
                trades.append({
                    'entry_date': nxt.name,
                    'type': 'LONG',
                    'entry': ep, 'exit': xp,
                    'pnl': round(pnl, 2),
                    'pnl_pct': round((xp - ep) / ep * 100, 3),
                    'yoga':  row.get('yoga', ''),
                    'moon_nak': row.get('moon_nak', ''),
                    'maha': row.get('maha', ''),
                    'antar': row.get('antar', ''),
                })
                cap += pnl

            elif sig == 'BEARISH':
                pnl = (ep - xp) / ep * cap
                trades.append({
                    'entry_date': nxt.name,
                    'type': 'SHORT',
                    'entry': ep, 'exit': xp,
                    'pnl': round(pnl, 2),
                    'pnl_pct': round((ep - xp) / ep * 100, 3),
                    'yoga':  row.get('yoga', ''),
                    'moon_nak': row.get('moon_nak', ''),
                    'maha': row.get('maha', ''),
                    'antar': row.get('antar', ''),
                })
                cap += pnl

            equity.append(cap)

        tdf = pd.DataFrame(trades)
        wins  = (tdf['pnl'] > 0).sum() if not tdf.empty else 0
        total = len(tdf)
        win_r = wins / total * 100 if total else 0
        avg_w = tdf[tdf['pnl'] > 0]['pnl_pct'].mean() if not tdf.empty else 0
        avg_l = tdf[tdf['pnl'] < 0]['pnl_pct'].mean() if not tdf.empty else 0
        pf    = (abs(tdf[tdf['pnl'] > 0]['pnl'].sum()) /
                 max(abs(tdf[tdf['pnl'] < 0]['pnl'].sum()), 1)) if not tdf.empty else 0
        ret   = (cap - self.initial_capital) / self.initial_capital * 100

        # Max drawdown
        eq    = pd.Series(equity)
        roll_max = eq.cummax()
        dd    = (eq - roll_max) / roll_max * 100
        max_dd = dd.min()

        # Sharpe (daily returns, annualised)
        if len(equity) > 1:
            daily_r = pd.Series(equity).pct_change().dropna()
            sharpe  = daily_r.mean() / max(daily_r.std(), 1e-9) * np.sqrt(252)
        else:
            sharpe = 0

        summary = dict(
            initial=self.initial_capital,
            final=round(cap, 2),
            total_return_pct=round(ret, 2),
            num_trades=total,
            win_rate=round(win_r, 1),
            avg_win_pct=round(avg_w, 3),
            avg_loss_pct=round(avg_l, 3),
            profit_factor=round(pf, 2),
            max_drawdown_pct=round(max_dd, 2),
            sharpe=round(sharpe, 2),
            equity_curve=equity,
        )
        return summary, tdf

    def plot(self, df: pd.DataFrame, summary: Dict,
             trades: pd.DataFrame, label: str) -> go.Figure:
        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            subplot_titles=(
                f'{label} — Close Price  (signal shading)',
                'Equity Curve',
                'Trade P&L per trade'
            ),
            vertical_spacing=0.08,
            row_heights=[0.4, 0.35, 0.25]
        )

        fig.add_trace(go.Scatter(
            x=df.index, y=df['Close'],
            mode='lines', name='Close',
            line=dict(color='#80d8ff', width=1.5)
        ), row=1, col=1)

        # Colour background by signal
        for i, row in df.iterrows():
            sig = row.get('signal', 'NEUTRAL')
            clr = ('rgba(0,230,118,0.12)' if sig == 'BULLISH' else
                   'rgba(255,82,82,0.12)'  if sig == 'BEARISH' else
                   'rgba(0,0,0,0)')
            if clr != 'rgba(0,0,0,0)':
                fig.add_vrect(x0=i, x1=i, fillcolor=clr,
                              line_width=0, row=1, col=1)

        # Equity
        fig.add_trace(go.Scatter(
            x=list(range(len(summary['equity_curve']))),
            y=summary['equity_curve'],
            mode='lines', name='Equity',
            line=dict(color='#ffd740', width=2),
            fill='tozeroy', fillcolor='rgba(255,215,64,0.08)'
        ), row=2, col=1)

        # Trade bars
        if not trades.empty:
            colors = ['#00e676' if p > 0 else '#ff5252' for p in trades['pnl']]
            fig.add_trace(go.Bar(
                x=trades['entry_date'],
                y=trades['pnl'],
                name='Trade P&L',
                marker_color=colors,
                hovertemplate='%{x}<br>P&L: $%{y:.0f}'
            ), row=3, col=1)

        ann = (f"Trades: {summary['num_trades']}  |  "
               f"Win Rate: {summary['win_rate']:.1f}%  |  "
               f"Return: {summary['total_return_pct']:+.1f}%  |  "
               f"Sharpe: {summary['sharpe']:.2f}  |  "
               f"Max DD: {summary['max_drawdown_pct']:.1f}%  |  "
               f"PF: {summary['profit_factor']:.2f}")

        fig.update_layout(
            title=dict(
                text=f'🔬  Backtest Results — {label}<br><sup>{ann}</sup>',
                font=dict(size=14, color='#e0e0e0'), x=0.5
            ),
            template='plotly_dark',
            height=800,
            plot_bgcolor='#0d1117',
            paper_bgcolor='#0d1117',
            font=dict(color='#e0e0e0'),
            margin=dict(l=60, r=40, t=100, b=40),
        )
        return fig

    def print_summary(self, summary: Dict):
        print('\n  ╔═ BACKTEST RESULTS ════════════════════════════════╗')
        print(f"  ║  Initial Capital  : ${summary['initial']:>12,.0f}")
        print(f"  ║  Final Capital    : ${summary['final']:>12,.2f}")
        print(f"  ║  Total Return     : {summary['total_return_pct']:>10.2f}%")
        print(f"  ║  No. of Trades    : {summary['num_trades']:>12}")
        print(f"  ║  Win Rate         : {summary['win_rate']:>10.1f}%")
        print(f"  ║  Avg Win          : {summary['avg_win_pct']:>10.3f}%")
        print(f"  ║  Avg Loss         : {summary['avg_loss_pct']:>10.3f}%")
        print(f"  ║  Profit Factor    : {summary['profit_factor']:>12.2f}")
        print(f"  ║  Max Drawdown     : {summary['max_drawdown_pct']:>10.2f}%")
        print(f"  ║  Sharpe Ratio     : {summary['sharpe']:>12.2f}")
        print('  ╚════════════════════════════════════════════════════╝\n')
