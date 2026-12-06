"""Extract earlier company-tagged FNSPID records from the existing raw archive."""
import duckdb
import pandas as pd
from .common import ROOT,CACHE,OUT,event,write_json,digest


def extract():
    source=ROOT/'data_local/news_backfill/All_external.csv'
    companies=pd.read_csv(ROOT/'CURRENT_COMPANIES.csv').ticker.tolist()
    aliases={'FB':'META','GOOG':'GOOGL','BRK.B':'BRK-B','BRKB':'BRK-B','UTX':'RTX','RTN':'RTX'}
    symbols=companies+list(aliases)
    con=duckdb.connect();con.execute("SET threads=4");con.execute("SET memory_limit='2GB'")
    target=CACHE/'external_company_news.parquet'
    if not target.exists():
        tokens=','.join("'"+s+"'" for s in symbols)
        query=f"""COPY (SELECT Date AS publication,Article_title AS headline,Stock_symbol AS symbol,
                Url AS url,Publisher AS publisher,Article AS body
            FROM read_csv('{source.as_posix()}',all_varchar=true,header=true,max_line_size=20000000,
                          strict_mode=false)
            WHERE Stock_symbol IN ({tokens}) AND substr(Date,1,4) BETWEEN '2010' AND '2023')
            TO '{target.as_posix()}' (FORMAT PARQUET,COMPRESSION ZSTD)"""
        event('data','Scanning existing 5.73GB FNSPID archive for earlier and additional company records')
        con.execute(query)
    stats=con.execute(f"SELECT substr(publication,1,4) AS year,count(*) AS rows,count(DISTINCT symbol) AS symbols FROM read_parquet('{target.as_posix()}') GROUP BY year ORDER BY year").df()
    stats.to_csv(OUT/'earlier_news_counts.csv',index=False)
    write_json(OUT/'earlier_news_manifest.json',{'source':'FNSPID All_external.csv',
        'source_url':'https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/All_external.csv',
        'raw_bytes':source.stat().st_size,'extracted_sha256':digest(target),'alias_map':aliases,
        'rows':int(stats.rows.sum()),'parser':'DuckDB strict_mode=false; no ignore_errors',
        'note':'This is an additional source, not proof of correct company relevance or as-of text.'})
    event('data','Finished extraction from existing raw source',counts=stats.to_dict('records'))
    print(stats.to_string(index=False),flush=True)


if __name__=='__main__': extract()
