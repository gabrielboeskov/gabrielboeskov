import yfinance as yf
import pandas as pd
from datetime import datetime
import lxml
import requests
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FOLDER = os.path.join(BASE_DIR, "..", "data\Ticker_info")

HEADERS = {
"User-Agent": "Mozilla/5.0"
}

def get_table(url, table_index=0):

    response = requests.get(url, headers=HEADERS)

    tables = pd.read_html(response.text)

    return tables[table_index]

def get_sp500():

    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    df = get_table(url)

    # Clean ticker formatting
    df["Symbol"] = (
        df["Symbol"]
        .astype(str)
        .str.strip()
        .str.replace(".", "-", regex=False)
    )
    df = df.rename(columns={
        "Symbol": "Ticker"
    })

    # Add source metadata
    df["Index"] = "S&P 500"
    df["Region"] = "USA"

    return df


def get_stoxx600():

    url = "https://en.wikipedia.org/wiki/STOXX_Europe_600"
    response = requests.get(url, headers=HEADERS)
    tables = pd.read_html(response.text)

    for table in tables:
        if "Ticker" in table.columns:
            df = table
    
    # Clean symbols
    df["Ticker"] = (
        df["Ticker"]
        .astype(str)
        .str.strip()
        .str.replace(".", "-", regex=False)
    )

    # Add metadata
    df["Index"] = "STOXX Europe 600"
    df["Region"] = "Europe"

    return df

def collect_save():
    sp500_df = get_sp500()
    stoxx600_df = get_stoxx600()

    ticker_df = pd.concat(
        [sp500_df["Ticker"], stoxx600_df["Ticker"]],
        ignore_index=True,
        sort=False
        )

    ticker_path = os.path.join(
        DATA_FOLDER,
        "ticker_list.csv"
        )
    
    info_eu_path = os.path.join(
        DATA_FOLDER,
        "info_eu.csv"
        )
    
    info_us_path = os.path.join(
        DATA_FOLDER,
        "info_us.csv"
        )

    ticker_df.to_csv(ticker_path, index=False)
    stoxx600_df.to_csv(info_eu_path, index=False)
    sp500_df.to_csv(info_us_path, index=False)

collect_save()

#API_key = "2OA1TYSA5QIJGS3A"