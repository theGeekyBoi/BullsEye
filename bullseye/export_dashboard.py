"""Small saved assets let the dashboard run without processing article bodies."""
import pandas as pd
from .common import ROOT,CACHE,OUT,event


def export_assets():
    refs=pd.read_parquet(CACHE/'article_references.parquet')
    grid=pd.read_parquet(CACHE/'news_grid.parquet')
    sample=refs.sort_values(['row_id','eligible_trading_date','article_id'],ascending=[True,False,True]).groupby('row_id').head(3)
    sample=sample.merge(grid[['row_id','ticker','prediction_date']],on='row_id',validate='many_to_one')
    sample[['ticker','prediction_date','headline','eligible_trading_date','Url','Publisher']].to_parquet(OUT/'dashboard_articles.parquet',index=False)
    p=pd.read_csv(ROOT/'data_local/daily_prices_replay.csv',usecols=['ticker','date','adjusted_close']).rename(columns={'adjusted_close':'close'})
    p.to_parquet(OUT/'dashboard_prices.parquet',index=False)
    event('dashboard','Exported compact real replay assets',article_examples=len(sample),price_rows=len(p))


if __name__=='__main__': export_assets()
