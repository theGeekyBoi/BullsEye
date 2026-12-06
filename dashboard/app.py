"""Historical dashboard backed by the exact saved research outputs."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/final_system'
st.set_page_config(page_title='BullsEye',page_icon='🎯',layout='wide')


@st.cache_data
def csv(name): return pd.read_csv(OUT/name)


@st.cache_data
def daily_prices():
    local=ROOT/'data_local/daily_prices_replay.csv'
    if local.exists():
        return pd.read_csv(local,usecols=['ticker','date','adjusted_close']).rename(columns={'adjusted_close':'close'})
    return pd.read_parquet(OUT/'dashboard_prices.parquet')


def main():
    st.title('BullsEye')
    st.caption('Price history + company news → five-session forecast → company ranking → historical portfolio replay')
    if not (OUT/'validation_company_days.csv').exists():
        st.info('Run the validation pipeline first. See RUN_FINAL_SYSTEM.md.');return
    stages=['test','validation'] if (OUT/'test_company_days.csv').exists() else ['validation']
    stage=st.sidebar.selectbox('Experiment period',stages,format_func=lambda s:'Final test · 2022–2023' if s=='test' else 'Validation · 2021')
    data=csv(f'{stage}_company_days.csv')
    dates=sorted(data.prediction_date.unique())
    date=st.sidebar.selectbox('Prediction date',dates,index=len(dates)-1)
    company=st.sidebar.selectbox('Company',sorted(data.ticker.unique()))
    config=json.loads((OUT/('frozen_config.json' if (OUT/'frozen_config.json').exists() else 'selected_models.json')).read_text())
    threshold=config.get('portfolio',{}).get('neutral_threshold_pp',.1)
    current=data.loc[data.prediction_date.eq(date)].copy()
    current['rank']=current.combined.rank(method='min',ascending=False).astype(int)
    current['signal']=np.select([current.combined.gt(threshold/100),current.combined.lt(-threshold/100)],['Buy candidate','Reduce if owned'],default='Hold / neutral')
    a,b,c,d=st.columns(4)
    a.metric('Companies ranked',len(current))
    b.metric('With usable news',int(current.news_eligible.sum()))
    c.metric('Price fallbacks',int((~current.news_eligible).sum()))
    d.metric('Neutral threshold',f'±{threshold:.2f} pp')
    st.caption('Each forecast is the expected stock return minus SPY over the next five sessions. Values below are percentage points (pp). Signals are candidates; actual trades also depend on holdings, cash, rank, and position limits.')
    ranking,detail,portfolio,validation=st.tabs(['Daily ranking','Company & news','Portfolio replay','Evaluation & report'])
    with ranking:
        view=current[['rank','ticker','price','news','combined','signal','news_eligible']].sort_values(['rank','ticker'])
        for col in ['price','news','combined']: view[col]*=100
        view=view.rename(columns={'ticker':'Company','price':'Price-only (pp)','news':'News-only (pp)','combined':'Combined (pp)','signal':'Signal','news_eligible':'News available'})
        st.dataframe(view,hide_index=True,width='stretch',column_config={c:st.column_config.NumberColumn(format='%.3f') for c in ['Price-only (pp)','News-only (pp)','Combined (pp)']})
        st.caption('Blank news forecasts mean unavailable news input. Equal predictions retain tied ranks.')
        saved=csv(f'combined_predictions_{stage}.csv')
        st.download_button('Download combined forecasts',saved.to_csv(index=False),'combined_predictions.csv','text/csv')
    with detail:
        selected=current.loc[current.ticker.eq(company)]
        if selected.empty: st.info('This company has no eligible example on this date.')
        else:
            row=selected.iloc[0];a,b,c,d=st.columns(4)
            a.metric('Price-only',f'{row.price*100:+.3f} pp')
            b.metric('News-only',f'{row.news*100:+.3f} pp' if pd.notna(row.news) else 'Unavailable')
            c.metric('Combined',f'{row.combined*100:+.3f} pp')
            d.metric('Later actual outcome',f'{row.target_excess_return*100:+.3f} pp')
            st.caption(f'Forecast after {date} close. Outcome: {row.entry_date} open through {row.exit_date} close, relative to SPY. The actual outcome is shown only for historical evaluation.')
            prices=daily_prices();window=prices.loc[prices.ticker.eq(company)&prices.date.le(date)].sort_values('date').tail(30)
            st.subheader('30 completed price sessions')
            series=window.set_index('date')[['close']]
            series.index=pd.to_datetime(series.index)
            st.line_chart(series,y_label='Adjusted closing price')
            st.subheader('Available company news')
            sample=OUT/'dashboard_articles.parquet'
            if sample.exists():
                @st.cache_data
                def articles(): return pd.read_parquet(sample)
                refs=articles();refs=refs.loc[refs.ticker.eq(company)&refs.prediction_date.eq(date)]
                if refs.empty: st.info('No usable headline in this company’s five-session window. The combined forecast uses price only.')
                else:
                    st.caption(f'{int(row.news_count)} distinct usable headlines in the input. Showing up to three most recent examples; this is not an attention or causality explanation.')
                    for record in refs.to_dict('records'):
                        st.markdown(f"**{record['headline']}**")
                        st.caption(f"Eligible session: {record['eligible_trading_date']} · {record['Publisher']}")
                        if str(record['Url']).startswith(('https://','http://')): st.link_button('Source article',record['Url'])
            else: st.info('Example article display has not been exported yet.')
            if 'gate_price_weight' in row and pd.notna(row.gate_price_weight):
                st.caption(f"Experimental gate price weight: {row.gate_price_weight:.1%}. Selected fusion method: {config.get('fusion_method','weighted average')}.")
    with portfolio:
        st.caption('Long-only replay: sell only owned units, trade at the next session’s open, rebalance every five sessions, include 10 basis points per side. Units use total-return-adjusted prices.')
        model=st.selectbox('Portfolio forecasts',['combined','price','trend','zero'])
        folder=OUT/'portfolio'/stage/model
        if not (folder/'daily.csv').exists(): st.info('Portfolio replay is not available yet.')
        else:
            history=pd.read_csv(folder/'daily.csv');bench=pd.read_csv(folder/'benchmarks.csv')
            metrics=json.loads((folder/'metrics.json').read_text())
            a,b,c=st.columns(3)
            a.metric('Portfolio return',f"{metrics['net_return']:.1%}")
            b.metric('Largest decline',f"{metrics['max_drawdown']:.1%}")
            c.metric('Trading costs',f"${metrics['total_costs']:,.0f}")
            chart=history[['date','equity']].merge(bench,on='date').set_index('date')
            chart.index=pd.to_datetime(chart.index)
            st.subheader('Full-period portfolio performance')
            st.line_chart(chart,y_label='Portfolio value ($)')
            st.caption('SPY and equal-weight curves are gross reference benchmarks; strategy curves include modeled costs. The equal-weight benchmark rebalances daily.')
            st.subheader('Holdings on selected date')
            holdings=pd.read_csv(folder/'holdings.csv');recent=history.loc[history.date.le(date)]
            if recent.empty: st.info('Replay has not started by the selected date.')
            else:
                asof=recent.date.iloc[-1];state=recent.iloc[-1]
                st.write(f"As of {asof}: cash ${state.cash:,.2f}; portfolio ${state.equity:,.2f}")
                st.dataframe(holdings.loc[holdings.date.eq(asof)],hide_index=True)
            st.subheader('Most recent trades by selected date')
            trades=pd.read_csv(folder/'trades.csv')
            st.dataframe(trades.loc[trades.trade_date.le(date)].tail(25),hide_index=True)
    with validation:
        st.subheader('Training and testing')
        st.markdown('Price validation fits: **2017–2020**. News validation fits: **2020**. Model and trading choices: **2021 validation**. Final price/news refits include **2021**; **2022–2023** is the fixed final test. Neural fusion and gating learn from purged 2020 out-of-fold forecasts.')
        scope=st.radio('Comparison population',['matched_news','full_universe'],horizontal=True)
        metric=csv(f'{stage}_metrics.csv');metric=metric.loc[metric.scope.eq(scope)&metric.period.eq('all')]
        columns=['model','rows','mean_daily_spearman','rank_ci_low','rank_ci_high','mae_percentage_points','sign_accuracy','median_companies_per_day']
        st.dataframe(metric[columns],hide_index=True,width='stretch')
        st.caption('Ranking correlation near zero means little ordering skill. Intervals resample ten-session date blocks. Matched-news compares identical usable-news company-days; full-universe uses the price fallback. A zero forecast cannot rank tied companies.')
        st.subheader('Development experiments')
        st.dataframe(csv('validation_experiments.csv'),hide_index=True)
        report=ROOT/'output/pdf/BullsEye_Final_Report.pdf'
        if report.exists(): st.download_button('Download final report',report.read_bytes(),report.name,'application/pdf')
        st.code(json.dumps(config,indent=2),language='json')


if __name__=='__main__': main()
