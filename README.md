# 💱 Currency Converter Chat

A chat-style currency converter built with Streamlit. Type a natural
request like `100 USD to EUR` and get an instant conversion — fully
**offline**, powered by a bundled static exchange-rate snapshot (no
internet connection or API key needed).

## What's included
```
currency_converter/
├── data/
│   └── exchange_rates.csv       # static rate snapshot, 32 currencies
├── currency_converter_chat.py   # the Streamlit chat app
└── requirements.txt
```

## Example queries
- `100 USD to EUR`
- `convert 50 euros to inr`
- `250 rupees in dollars`
- `1000 yen to usd`
- `help` — shows example commands
- `list currencies` — shows every supported currency and its rate

Both ISO codes (USD, EUR, INR...) and common names/aliases (dollar,
euro, rupee, yen, pound, yuan, etc.) are recognized.

## Run it
```bash
pip install -r requirements.txt
streamlit run currency_converter_chat.py
```

## About the data
`data/exchange_rates.csv` is a **static snapshot** (as of 2026-07-29,
based on recently observed market rates), covering 32 major world
currencies. It does not update automatically — this is intentional,
per your request for an offline/no-API build.

To refresh the rates later, just edit `rate_per_usd` values in that
CSV (or replace it with a fresh export from any exchange-rate source) —
the app picks up whatever is in the file, no code changes needed.

**Note:** because these are static snapshot rates, don't use this for
real financial transactions — only for demos, learning, or offline use
where live accuracy isn't required.
