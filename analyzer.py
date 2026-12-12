import csv
import math
from datetime import datetime
from statistics import mean, stdev


class TradeGuardAnalyzer:
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self.trades = []

    def load_trades(self):
        with open(self.csv_path, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                entry_time = datetime.strptime(row["entry_time"], "%Y-%m-%d %H:%M")
                exit_time = datetime.strptime(row["exit_time"], "%Y-%m-%d %H:%M")
                hold_minutes = max((exit_time - entry_time).total_seconds() / 60, 1)

                capital = float(row["capital_deployed"])
                pnl = float(row["pnl"])
                return_pct = (pnl / capital) * 100

                self.trades.append({
                    "symbol": row["symbol"].strip().upper(),
                    "entry_time": entry_time,
                    "exit_time": exit_time,
                    "hold_minutes": hold_minutes,
                    "capital": capital,
                    "pnl": pnl,
                    "return_pct": return_pct
                })
        self.trades.sort(key=lambda x: x["entry_time"])

    def detect_revenge_trades(self, cooldown_minutes=30, size_multiplier=1.4):
        revenge_flags = []
        for i in range(1, len(self.trades)):
            prev_trade = self.trades[i - 1]
            curr_trade = self.trades[i]

            if prev_trade["pnl"] < 0:
                gap_minutes = (curr_trade["entry_time"] - prev_trade["exit_time"]).total_seconds() / 60
                if 0 <= gap_minutes <= cooldown_minutes and curr_trade["capital"] >= prev_trade["capital"] * size_multiplier:
                    revenge_flags.append({
                        "symbol": curr_trade["symbol"],
                        "gap_mins": round(gap_minutes, 1),
                        "prev_loss": prev_trade["pnl"],
                        "new_capital": curr_trade["capital"],
                        "outcome_pnl": curr_trade["pnl"]
                    })
        return revenge_flags

    def disposition_effect_analysis(self):
        winners = [t for t in self.trades if t["pnl"] > 0]
        losers = [t for t in self.trades if t["pnl"] < 0]

        avg_win_hold = mean([t["hold_minutes"] for t in winners]) if winners else 0
        avg_loss_hold = mean([t["hold_minutes"] for t in losers]) if losers else 0
        avg_win_pnl = mean([t["pnl"] for t in winners]) if winners else 0
        avg_loss_pnl = abs(mean([t["pnl"] for t in losers])) if losers else 0

        # Ratio > 1.0 indicates holding losers longer than winners (classic disposition bias)
        hold_bias_ratio = round(avg_loss_hold / avg_win_hold, 2) if avg_win_hold > 0 else 0
        reward_risk_ratio = round(avg_win_pnl / avg_loss_pnl, 2) if avg_loss_pnl > 0 else 0

        return {
            "win_rate_pct": round((len(winners) / len(self.trades)) * 100, 1),
            "avg_win_hold_mins": round(avg_win_hold, 1),
            "avg_loss_hold_mins": round(avg_loss_hold, 1),
            "hold_bias_ratio": hold_bias_ratio,
            "reward_risk_ratio": reward_risk_ratio
        }

    def sharpe_and_drawdown(self):
        returns = [t["return_pct"] for t in self.trades]
        avg_ret = mean(returns)
        vol = stdev(returns) if len(returns) > 1 else 1
        sharpe_proxy = round((avg_ret / vol) * math.sqrt(len(returns)), 2) if vol > 0 else 0

        cumulative = 0
        peak = 0
        max_dd = 0
        for t in self.trades:
            cumulative += t["pnl"]
            if cumulative > peak:
                peak = cumulative
            drawdown = peak - cumulative
            if drawdown > max_dd:
                max_dd = drawdown

        return {
            "net_pnl": round(cumulative, 2),
            "max_drawdown": round(max_dd, 2),
            "trade_sharpe_score": sharpe_proxy
        }

    def generate_report(self):
        self.load_trades()
        revenge = self.detect_revenge_trades()
        disp = self.disposition_effect_analysis()
        risk = self.sharpe_and_drawdown()

        score = 100
        score -= len(revenge) * 12
        if disp["hold_bias_ratio"] > 1.2:
            score -= 15
        if disp["reward_risk_ratio"] < 1.0:
            score -= 15
        score = max(0, min(100, score))

        print("=" * 55)
        print("      TRADEGUARD: BEHAVIORAL & RISK AUDIT REPORT")
        print("=" * 55)
        print(f"Total Trades Analyzed : {len(self.trades)}")
        print(f"Net P&L               : INR {risk['net_pnl']:,.2f}")
        print(f"Max Drawdown          : INR {risk['max_drawdown']:,.2f}")
        print(f"Win Rate              : {disp['win_rate_pct']}%")
        print(f"Reward-to-Risk Ratio  : {disp['reward_risk_ratio']}x")
        print(f"Trade Sharpe Score    : {risk['trade_sharpe_score']}")
        print("-" * 55)
        print(f"BEHAVIORAL DISCIPLINE SCORE: {score} / 100")
        print("-" * 55)
        print(f"Avg Winner Hold Time  : {disp['avg_win_hold_mins']} mins")
        print(f"Avg Loser Hold Time   : {disp['avg_loss_hold_mins']} mins")
        print(f"Disposition Bias Ratio: {disp['hold_bias_ratio']}x (>1.2x = holding losers too long)")
        print(f"Revenge Trades Flagged: {len(revenge)}")
        for r in revenge:
            print(f"  -> {r['symbol']} entered {r['gap_mins']}m after loss | Capital: INR {r['new_capital']:,.0f} | Result: INR {r['outcome_pnl']:,.0f}")
        print("=" * 55)


if __name__ == "__main__":
    analyzer = TradeGuardAnalyzer("sample_trades.csv")
    analyzer.generate_report()