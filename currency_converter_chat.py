"""
currency_converter_chat.py — Chat-style Currency Converter (Streamlit)

Type things like:
    100 USD to EUR
    convert 50 euros to inr
    250 rupees in dollars
    help
    list currencies

Uses a bundled static exchange-rate snapshot (data/exchange_rates.csv) —
fully offline, no internet/API calls needed.

Run locally with:
    streamlit run currency_converter_chat.py
"""

import re
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
RATES_PATH = ROOT / "data" / "exchange_rates.csv"

st.set_page_config(page_title="Currency Converter Chat", page_icon="💱", layout="centered")

# ---------------------------------------------------------------------
# Load rate data
# ---------------------------------------------------------------------
@st.cache_data
def load_rates():
    df = pd.read_csv(RATES_PATH)
    df["code"] = df["code"].str.upper()
    return df


rates_df = load_rates()
RATES = dict(zip(rates_df["code"], rates_df["rate_per_usd"]))
NAMES = dict(zip(rates_df["code"], rates_df["name"]))
SYMBOLS = dict(zip(rates_df["code"], rates_df["symbol"]))
AS_OF = rates_df["as_of_date"].iloc[0]

# Common aliases -> ISO code (currency names, symbols, slang)
ALIASES = {
    "dollar": "USD", "dollars": "USD", "usd": "USD", "us dollar": "USD", "buck": "USD", "bucks": "USD",
    "euro": "EUR", "euros": "EUR", "eur": "EUR",
    "pound": "GBP", "pounds": "GBP", "gbp": "GBP", "quid": "GBP", "sterling": "GBP",
    "yen": "JPY", "jpy": "JPY",
    "rupee": "INR", "rupees": "INR", "inr": "INR",
    "aussie dollar": "AUD", "aud": "AUD",
    "canadian dollar": "CAD", "cad": "CAD", "loonie": "CAD",
    "franc": "CHF", "francs": "CHF", "chf": "CHF",
    "yuan": "CNY", "rmb": "CNY", "cny": "CNY",
    "hk dollar": "HKD", "hkd": "HKD",
    "singapore dollar": "SGD", "sgd": "SGD",
    "kiwi dollar": "NZD", "nzd": "NZD",
    "peso": "MXN", "pesos": "MXN", "mxn": "MXN",
    "php": "PHP",
    "rupiah": "IDR", "idr": "IDR",
    "baht": "THB", "thb": "THB",
    "ringgit": "MYR", "myr": "MYR",
    "rand": "ZAR", "zar": "ZAR",
    "ruble": "RUB", "rubles": "RUB", "rub": "RUB",
    "won": "KRW", "krw": "KRW",
    "lira": "TRY", "try": "TRY",
    "krona": "SEK", "sek": "SEK",
    "krone": "NOK", "nok": "NOK",
    "dkk": "DKK",
    "zloty": "PLN", "pln": "PLN",
    "riyal": "SAR", "sar": "SAR",
    "dirham": "AED", "aed": "AED",
    "real": "BRL", "reais": "BRL", "brl": "BRL",
    "egyptian pound": "EGP", "egp": "EGP",
    "dong": "VND", "vnd": "VND",
    "pkr": "PKR",
    "taka": "BDT", "bdt": "BDT",
    "naira": "NGN", "ngn": "NGN",
}
for code in RATES:
    ALIASES[code.lower()] = code


def resolve_currency(token: str):
    token = token.strip().lower().rstrip(".,!?")
    if token in ALIASES:
        return ALIASES[token]
    return None


QUERY_RE = re.compile(
    r"([\d,]*\.?\d+)\s*([a-zA-Z]{2,15}(?:\s[a-zA-Z]{2,15})?)\s+(?:to|in|into|=>|->)\s+([a-zA-Z]{2,15}(?:\s[a-zA-Z]{2,15})?)",
    re.IGNORECASE,
)


def parse_query(text: str):
    text = text.strip()
    m = QUERY_RE.search(text)
    if not m:
        return None
    amount_str, from_tok, to_tok = m.groups()
    try:
        amount = float(amount_str.replace(",", ""))
    except ValueError:
        return None
    from_code = resolve_currency(from_tok)
    to_code = resolve_currency(to_tok)
    if not from_code or not to_code:
        return None
    return amount, from_code, to_code


def convert(amount, from_code, to_code):
    usd_amount = amount / RATES[from_code]
    result = usd_amount * RATES[to_code]
    return result


def format_money(amount, code):
    symbol = SYMBOLS.get(code, "")
    if code in ("JPY", "IDR", "KRW", "VND"):  # currencies typically shown without decimals
        return f"{symbol}{amount:,.0f} {code}"
    return f"{symbol}{amount:,.2f} {code}"


def bot_reply(user_text: str) -> str:
    text_lower = user_text.strip().lower()

    if text_lower in ("help", "?", "commands"):
        return (
            "Try things like:\n\n"
            "- `100 USD to EUR`\n"
            "- `convert 50 euros to inr`\n"
            "- `250 rupees in dollars`\n\n"
            "Type **list currencies** to see everything I support."
        )

    if "list currencies" in text_lower or text_lower in ("currencies", "list"):
        lines = [f"- **{c}** — {NAMES[c]}" for c in sorted(RATES.keys())]
        return f"I support {len(RATES)} currencies (snapshot as of {AS_OF}):\n\n" + "\n".join(lines)

    if text_lower in ("hi", "hello", "hey"):
        return "Hey! Give me something like `100 USD to EUR` and I'll convert it for you."

    parsed = parse_query(user_text)
    if not parsed:
        return (
            "I couldn't parse that. Try a format like `100 USD to EUR`, "
            "or type **help** for examples."
        )

    amount, from_code, to_code = parsed
    if from_code not in RATES:
        return f"I don't recognize the currency `{from_code}`. Type **list currencies** to see what I support."
    if to_code not in RATES:
        return f"I don't recognize the currency `{to_code}`. Type **list currencies** to see what I support."

    result = convert(amount, from_code, to_code)
    rate = convert(1, from_code, to_code)
    return (
        f"**{format_money(amount, from_code)} = {format_money(result, to_code)}**\n\n"
        f"(1 {from_code} = {rate:.4f} {to_code}, snapshot rates as of {AS_OF})"
    )


# ---------------------------------------------------------------------
# Chat UI
# ---------------------------------------------------------------------
st.title("💱 Currency Converter Chat")
st.caption(
    f"Chat-style currency converter using a static offline rate snapshot "
    f"({len(RATES)} currencies, as of {AS_OF}). No internet/API calls — fully offline."
)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! Ask me things like `100 USD to EUR`. Type **help** for more examples."}
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("e.g. 100 USD to EUR")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    reply = bot_reply(user_input)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)

with st.sidebar:
    st.subheader("Supported currencies")
    st.dataframe(rates_df[["code", "name", "rate_per_usd"]].set_index("code"), height=400)
    st.caption(f"Static snapshot as of {AS_OF}. Rates do not update live.")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()
