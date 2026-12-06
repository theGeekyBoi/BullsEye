from pathlib import Path
import pandas as pd
import yfinance as yf
tickers = pd.read_csv("CURRENT_COMPANIES.csv").ticker.tolist() + ["SPY"]
parts = []
for i in range(0,len(tickers),8):
    batch = tickers[i:i+8]
    raw = yf.download(batch,start="2009-01-01",end="2017-01-03",auto_adjust=True,group_by="ticker",progress=False)
    for ticker in batch:
        a = raw[ticker].dropna(subset=["Close"]).reset_index()
        if a.empty and ticker != "PLTR":
            raise ValueError(ticker)
        parts.append(a.assign(ticker=ticker))
    print(batch,flush=True)
pd.concat(parts,ignore_index=True)[["ticker","Date","Open","High","Low","Close","Volume"]].rename(columns={"Date":"date"}).to_csv("data_local/price_study_early.csv",index=False,float_format="%.12g")
