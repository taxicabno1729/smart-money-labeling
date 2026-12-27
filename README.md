# Smart Money Labeling & Wallet Intelligence

Label and analyze wallet-level skill metrics for cryptocurrency wallets using public on-chain data (Etherscan, Chainalysis, etc.). The pipeline:

- Extracts wallet activity from trade data (a synthetic sample is bundled)
- Computes skill-level metrics: PnL, win rate, drawdown, Sharpe ratio
- Applies documented smart-money labeling rules (`high_risk`, `medium_risk`, `low_risk`, `unknown`)
- Validates labels against data-quality rules

## Project Structure

```
smart-money-labeling/
├── README.md
├── data/
│   ├── sample_transactions.csv       # synthetic trade fixture (wallet, timestamp, pnl_usd)
│   └── labels.csv                    # sample labels fixture
├── notebooks/
│   ├── wallet_metrics.ipynb          # exploratory analysis notebook
│   └── smart_money_labels.ipynb      # labeling rules & validation notebook
├── src/
│   ├── main.py                       # CLI entry point (--demo)
│   ├── metrics.py                    # wallet metric computation
│   ├── labels.py                     # rule-based labeling
│   └── validate_labels.py            # label validation logic
├── tests/                            # pytest suite
├── .github/workflows/ci.yml          # GitHub Actions CI
└── requirements.txt                  # Python dependencies
```

## Quick Start

```bash
cd smart-money-labeling
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.main --demo
pytest -q
```

## Tests

The suite covers the metric maths (PnL, win rate, drawdown, Sharpe),
label assignment boundaries, validation failure modes (null labels, out-of-range
PnL / win rate, missing columns) and the committed sample fixtures:

```bash
pytest -q
```

## Data

`data/sample_transactions.csv` and `data/labels.csv` are small **synthetic
fixtures** with dummy `0x…` wallet addresses. No live exchange APIs are called.

## Tech Stack

- **Python** (pandas, numpy)
- **GitHub Actions** (CI/CD)
- **Wallet Metrics**: PnL, win rate, drawdown, Sharpe
- **Smart-Money Labels**: rule-based risk tiers

## License

Apache-2.0 — see [LICENSE](LICENSE). Copyright notice in [NOTICE](NOTICE).
