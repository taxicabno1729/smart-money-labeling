# Smart Money Labeling & Wallet Intelligence

Label and analyze wallet-level skill metrics for cryptocurrency wallets using public on-chain data (Etherscan, Chainalysis, etc.). Build a pipeline that:

- Extracts wallet activity from blockchain transactions
- Computes skill-level metrics: PnL, win rate, drawdown, Sharpe ratio, CLTV/churn/propensity
- Applies smart-money labeling rules to flag high-risk behavior
- Validates labels via dbt-style tests and CI/CD

## Project Structure

```
smart-money-labeling/
├── README.md
├── notebooks/
│   ├── wallet_metrics.ipynb          # Main analysis notebook
│   └── smart_money_labels.ipynb      # Labeling rules & validation
├── src/
│   └── validate_labels.py            # Label validation logic
├── .github/workflows/ci.yml          # GitHub Actions CI
└── requirements.txt                  # Python dependencies
```

## Quick Start

```bash
cd smart-money-labeling
pip install -r requirements.txt
python -m src.main --demo
```

## Tech Stack

- **Python** (pandas, numpy, scikit-learn)
- **SQL / BigQuery** (data warehouse)
- **GitHub Actions** (CI/CD)
- **Wallet Metrics**: PnL, win rate, drawdown, Sharpe, CLTV, churn propensity
- **Smart-Money Labels**: AML/KYT risk tiers, transaction monitoring alerts

## License

MIT