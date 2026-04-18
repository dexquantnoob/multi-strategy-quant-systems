from matplotlib import dates
import requests
import pandas as pd
import yfinance as yf
from io import StringIO
from bs4 import BeautifulSoup
from datetime import datetime

def get_sp500_instruments():
    res = requests.get('https://en.wikipedia.org/wiki/List_of_S%26P_500_companies',
                       headers={'User-Agent': 'Mozilla/5.0'})
    soup = BeautifulSoup(res.content, 'lxml')
    table = soup.find_all('table')[0]
    df = pd.read_html(StringIO(str(table)))[0]
    return list(df["Symbol"])

#tickers = get_sp500_instruments()
#print(tickers)

def get_sp500_df():
    symbols = get_sp500_instruments()
    ohlcvs ={}
    for symbol in symbols:
        symbol_yf = symbol.replace(".", "-") 
        symbol_df = yf.Ticker(symbol_yf).history(period="10y")
        # we are interested in the OHLCV mainly
        ohlcvs[symbol] = symbol_df[['Open', 'High', 'Low', 'Close', 'Volume']].rename(
            columns={
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume"
            }
        )
        print(symbol)
        print(ohlcvs[symbol])
    instruments = list(ohlcvs.keys())

    dfs = []
    for inst in instruments:
        inst_df = ohlcvs[inst]
        inst_df.columns = ["{} {}".format(inst, x) for x in inst_df.columns]
        dfs.append(inst_df)
    df = pd.concat(dfs, axis=1)
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df.index.name = "date"
    
    return df, instruments

#df, instruments = get_sp500_df()
# we've attained the data, but before we can trade, we need to fill in the missing data
# df.to_excel("./data/sp500_data.xlsx") 

def extend_dataframe(traded, df):
    df.index = pd.Series(df.index).apply(lambda x: format_date(x))
    open_cols = list(map(lambda x: str(x) + " open", traded))
    high_cols = list(map(lambda x: str(x) + " high", traded))
    low_cols = list(map(lambda x: str(x) + " low", traded))
    closed_cols = list(map(lambda x: str(x) + " close", traded))
    volume_cols = list(map(lambda x: str(x) + " volume", traded))
    historical_data = df.copy()
    # ohlcv for all traded instruments
    historical_data = historical_data[open_cols + high_cols + low_cols + closed_cols + volume_cols]
    # fill missing data by first forward filling, such that [] [] [] a b c [] [] [] becomes a b c c c c
    historical_data.ffill(inplace=True) 
    # fill missing data by backward filling, such that [] [] [] a b c c c c  becomes a a a a b c c c c 
    historical_data.bfill(inplace=True)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", pd.errors.PerformanceWarning)
        for inst in traded:
            # close to close return statistic
            historical_data["{} % ret".format(inst)] = historical_data["{} close".format(inst)] / historical_data["{} close".format(inst)].shift(1) -1
            # historical rolling standard deviation of returns as realized volatility proxy
            historical_data["{} % vol".format(inst)] = historical_data["{} % ret".format(inst)].rolling(25).std()
            # test if stock is actively trading by using rough measure of non-zero price change from previous time step
            historical_data["{} active".format(inst)] = historical_data["{} close".format(inst)] != historical_data["{} close".format(inst)].shift(1)
    historical_data = historical_data.copy()
    return historical_data

#df, instruments = get_sp500_df()
#df = extend_dataframe(instruments, df=df)
#df.to_excel("./data/sp500_hist.xlsx")

def format_date(date):
    # Convert 2014-02-06 00:00:00 to datetime.date(2014, 2, 6)
    yymmdd = list(map(lambda x: int(x), str(date).split(" ")[0].split("-")))
    return datetime(yymmdd[0], yymmdd[1], yymmdd[2]).date()

df = pd.read_excel("./data/sp500_hist.xlsx").set_index("date")



# Lets create a functionality to standardize the date column into Python datetime objects

'''
Note there are multiple ways to fill missing data, depending on your requirements and purpose
Some options
1. Ffill -> bfill
2. Brownian motion/bridge
3. GARCH/CARCH Copula etc
4. Synthetic data, such as GAN and Stochastic Volatility Neural Networks

The choices differ for your requirements. For instance, in backtesting you might favor (1),
while in training neural models you might favor (4)

Note that the data cycle can be very complicated, with entire research teams dedicated to obtaining,
processing and extracting signals from structured/unstructed data.
What we shoe today barely scratches the surface of the entire process, since we are dealing with well
behaved data that is structured and already cleaned for us by Yahoo Finance API.

'''

# now lets try to create a main driver and call this function from the driver. 