from pathlib import Path
import pandas as pd
import yfinance as yf
import time

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "Ticker_info"
TICKER_FILE = DATA_DIR / "ticker_list.csv"
OUTPUT_DIR = BASE_DIR / "data" / "stock_data"


def load_tickers(csv_path=TICKER_FILE):
    """
    Load ticker symbols from CSV file.
    
    CSV format:
        AAPL
        MSFT
        TSLA
    """
    
    df = pd.read_csv(csv_path, header=None)

    tickers = (
        df[0]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    return tickers

def get_stock_data(
    ticker,
    period="max",
    interval="1d",
    auto_adjust=True
):
    """
    Download stock data for a single ticker.
    
    Parameters:
        ticker (str): Stock ticker
        period (str): e.g. 1mo, 6mo, 1y, 5y, max
        interval (str): e.g. 1d, 1h, 1wk
    """

    stock = yf.Ticker(ticker)

    df = stock.history(
        period=period,
        interval=interval,
        auto_adjust=auto_adjust
    )

    if df.empty:
        print(f"No data found for {ticker}")
        return None

    df.reset_index(inplace=True)

    return df


def save_stock_data(df, ticker, output_dir=OUTPUT_DIR):
    """
    Save stock data to CSV.
    """

    output_path = output_dir / f"{ticker}.csv"

    df.to_csv(output_path, index=False)

    print(f"Saved: {output_path}")

def download_all_tickers(
    period,
    interval
):
    """
    Download stock data for all tickers in ticker_list.csv
    """

    tickers = load_tickers()

    all_data = {}

    for ticker in tickers:

        df = get_stock_data(
            ticker=ticker,
            period=period,
            interval=interval
        )
        save_stock_data(df, ticker)
        all_data[ticker] = df

        # Avoid DDOS
        time.sleep(1)

    return all_data

def combine_all_data(all_data):
    """
    Combine all ticker data into one DataFrame.
    """

    combined = []

    for ticker, df in all_data.items():

        temp = df.copy()

        temp["Ticker"] = ticker

        combined.append(temp)

    return pd.concat(combined, ignore_index=True)


if __name__ == "__main__":

    data = download_all_tickers(
        period="max",
        interval="1d"
    )

    combined_df = combine_all_data(data)

    combined_output = OUTPUT_DIR / "all_stock_data.csv"

    combined_df.to_csv(combined_output, index=False)

    print(f"\nCombined file saved to:")
    print(combined_output)



API_key = "2OA1TYSA5QIJGS3A"