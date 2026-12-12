# TradeGuard AI — Behavioral & Risk Discipline Analyzer

A zero-dependency Python quantitative tool that audits equity trade logs to detect psychological trading biases, revenge-trading patterns, and risk-management leaks.

## Why It Exists
Most retail traders lose capital not from bad stock selection, but from emotional execution—doubling position sizes immediately after a loss or holding losing positions far longer than winners. TradeGuard quantifies these hidden habits into an actionable **Discipline Score (0–100)**.

## Key Features
- **Revenge-Trading Detection:** Identifies rapid re-entries (<30 mins after a loss) paired with abnormal position-size escalation.
- **Disposition Effect Ratio:** Compares average holding duration of winning vs. losing trades to expose premature profit-taking.
- **Risk & Drawdown Engine:** Computes peak-to-trough drawdown, reward-to-risk asymmetry, and trade-level Sharpe metrics.

## How to Run
```bash
python analyzer.py