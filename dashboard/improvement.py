"""Improvement study: seen-period development and separately frozen confirmation."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/improvement'
st.set_page_config(page_title='BullsEye | Improvement study',page_icon='🎯',layout='wide')


@st.cache_data
def parquet(name): return pd.read_parquet(OUT/name)


@st.cache_data
def csv(name): return pd.read_csv(OUT/name)


def main():
    st.title('BullsEye · Improvement study')
    st.caption('Expanded company news, stronger price comparisons, conservative fusion, and a frozen later confirmation.')
    if not (OUT/'dashboard_predictions.parquet').exists(): st.info('Research exports are not ready.');return
    data=parquet('dashboard_predictions.parquet');config=json.loads((OUT/'frozen_shortlist.json').read_text())
    role=st.sidebar.selectbox('Frozen candidate',['seen_period_champion','robust_primary'],format_func=lambda x:'Historical champion' if x=='seen_period_champion' else 'More consistent across years')
    period=st.sidebar.selectbox('Evaluation period',['seen_2022_2023','later_confirmation'],format_func=lambda x:{'seen_2022_2023':'2022–2023 · seen development','later_confirmation':'May–Sep 2024 · later confirmation'}[x])
    subset=data.loc[data.role.eq(role)&data.period.eq(period)]
    dates=sorted(subset.prediction_date.unique())
    selected=st.sidebar.selectbox('Prediction date',dates,index=len(dates)-1,format_func=lambda x:pd.Timestamp(x).strftime('%Y-%m-%d'))
    ticker=st.sidebar.selectbox('Company',sorted(subset.ticker.unique()))
    current=subset.loc[subset.prediction_date.eq(selected)].copy()
    current['rank']=current.score.rank(ascending=False,method='min').astype(int)
    item=next(x for x in config['selected'] if x['role']==role)
    st.info('The new system ranks the next 21 trading sessions and uses fully invested rank-based allocations. Scores are not predicted percentage returns. The original five-day study remains available separately.')
    if period=='later_confirmation': st.caption('Both candidates were fixed before this later period was evaluated. Neither was reselected afterward.')
    else: st.caption('These dates have been used for development. Improvements here are exploratory, not an untouched test.')
    a,b,c=st.columns(3);a.metric('Companies ranked',len(current));b.metric('With company news',int(current.news_available.sum()));c.metric('Forecast horizon','21 sessions')
    rankings,portfolio,experiments,report=st.tabs(['Rankings & news','Portfolio comparison','Every attempt','Report & method'])
    with rankings:
        st.dataframe(current[['rank','ticker','score','price_component','news_component','news_available']].sort_values(['rank','ticker']).rename(columns={'score':'Ranking score','price_component':'Price rank signal','news_component':'Change from price signal'}),hide_index=True,width='stretch')
        row=current.loc[current.ticker.eq(ticker)].iloc[0]
        st.subheader(ticker)
        prices=parquet('dashboard_prices.parquet');window=prices.loc[prices.ticker.eq(ticker)&prices.date.le(selected)].sort_values('date').tail(126)
        st.line_chart(window.set_index('date')[['close']],y_label='Adjusted close')
        st.write('Later observed return relative to SPY: '+(f'{row.y21*100:+.2f} percentage points' if pd.notna(row.y21) else 'outside the evaluated outcome window'))
        stories=parquet('dashboard_articles.parquet');stories=stories.loc[stories.ticker.eq(ticker)&stories.prediction_date.eq(selected)]
        st.caption(f'{int(row.news_count)} distinct eligible inputs. Showing up to two recent source headlines, not a causal explanation.')
        if stories.empty: st.write('No usable company-context story. The strategy falls back to the price signal.')
        for story in stories.to_dict('records'):
            st.markdown('**'+story['headline']+'**');st.caption('Eligible session: '+str(story['eligible']))
            if str(story['url']).startswith(('http://','https://')): st.link_button('Original story',story['url'])
        st.download_button('Download selected ranking signals',(OUT/'selected_ranking_predictions.csv').read_bytes(),'bullseye_ranking_predictions.csv','text/csv')
    with portfolio:
        if period=='later_confirmation':
            metrics=csv('confirmation_portfolio_metrics.csv');curve=parquet(f'confirmation/{role}.parquet')
            compare=['equal_monthly_net','equal_buyhold_net','spy_gross'];directory='confirmation'
            row=metrics.loc[metrics.role.eq(role)].iloc[0]
            st.caption('104 replay sessions, May–September 2024. Candidate strategies and equal-weight references include costs; SPY is gross.')
        else:
            selected_results=csv('selected_development_results.csv');row=selected_results.loc[selected_results.role.eq(role)].iloc[0]
            curve=parquet(f'curves/fusion/{row.trial}_seen_2022_2023.parquet')
            compare=['target_equal_monthly_net','target_original_equal_daily_gross','target_spy_gross'];directory='benchmarks'
            st.caption('This chart shows the full 2022–2023 seen-development replay. It is not a fresh validation result.')
        a,b,c=st.columns(3)
        if period=='later_confirmation':
            a.metric('Net return',f'{row.net_return:.1%}');b.metric('Largest decline',f'{row.max_drawdown:.1%}');c.metric('Costs',f'${row.total_costs:,.0f}')
        else:
            a.metric('Net return',f'{row.seen_2022_2023_net_return:.1%}');b.metric('Largest decline',f'{row.seen_2022_2023_max_drawdown:.1%}');c.metric('Costs',f'${row.seen_2022_2023_total_costs:,.0f}')
        combined=curve[['date','equity']].rename(columns={'equity':role})
        for name in compare: combined=combined.merge(parquet(f'{directory}/{name}.parquet')[['date','equity']].rename(columns={'equity':name}),on='date')
        st.line_chart(combined.set_index('date'),y_label='Portfolio value ($)')
        st.subheader('How much did news add?')
        st.dataframe(csv('news_incremental_contribution.csv'),hide_index=True)
        st.caption('Price ablations use the exact same allocation and cost settings. Positive portfolio growth does not establish reliable ranking skill.')
    with experiments:
        st.image(str(OUT/'figures/attempt_progression.png'))
        st.caption('Best-so-far is an optimistic development statistic. It is separate from the later frozen confirmation.')
        st.dataframe(csv('all_portfolio_attempts.csv'),hide_index=True,width='stretch')
        st.subheader('Price and news ranking comparisons')
        st.dataframe(csv('price_experiments.csv'),hide_index=True)
        st.dataframe(csv('news_experiments.csv'),hide_index=True)
    with report:
        st.image(str(OUT/'figures/architecture.png'))
        st.write('Primary confirmation: May 1–September 30, 2024, chosen from news coverage before outcomes. Final base models use completed pre-2024 outcomes. Development includes 2020–2023; those years are no longer an untouched test.')
        st.write('Original five-day strategy: http://localhost:8501. This study uses a different prediction horizon and allocation policy, with separate benchmark and ablation controls.')
        st.code(json.dumps(item,indent=2),language='json')
        path=ROOT/'output/pdf/BullsEye_Improvement_Report.pdf'
        if path.exists(): st.download_button('Download improvement report',path.read_bytes(),path.name,'application/pdf')


if __name__=='__main__': main()
