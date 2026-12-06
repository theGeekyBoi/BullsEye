# Concrete review examples

These are data and execution checks, not additional independent model tests. No model settings were changed.

## Ordinary

- **ticker**: AAPL
- **prediction_date**: 2021-06-15
- **Date**: 2021-06-14T10:43:38-04:00
- **eligible_trading_date**: 2021-06-14
- **headline**: Analyzing Apple's Unusual Options Activity
- **Url**: https://www.benzinga.com/markets/options/21/06/21550736/analyzing-apples-unusual-options-activity
- **check**: Known article ID in an accepted company link and eligible five-session window.

## After Close

- **ticker**: ABBV
- **prediction_date**: 2020-02-13
- **Date**: 2020-02-07 00:00:00 UTC
- **eligible_trading_date**: 2020-02-10
- **headline**: AbbVie Reports Estimate-Beating Fourth-Quarter Earnings Results
- **Url**: https://www.nasdaq.com/articles/abbvie-reports-estimate-beating-fourth-quarter-earnings-results-2020-02-07
- **check**: Recorded after-close publication is eligible on a later trading session.

## Midnight Timestamp

- **ticker**: ABBV
- **prediction_date**: 2020-02-13
- **Date**: 2020-02-07 00:00:00 UTC
- **eligible_trading_date**: 2020-02-10
- **headline**: AbbVie Reports Estimate-Beating Fourth-Quarter Earnings Results
- **Url**: https://www.nasdaq.com/articles/abbvie-reports-estimate-beating-fourth-quarter-earnings-results-2020-02-07
- **check**: Source date-only midnight record uses the prepared conservative eligibility rule; not treated as an exact intraday publication time.

## Holiday Boundary

- **ticker**: AAPL
- **prediction_date**: 2021-07-06
- **Date**: 2021-07-06T13:12:45-04:00
- **eligible_trading_date**: 2021-07-06
- **headline**: 10 Information Technology Stocks With Unusual Options Alerts In Today's Session
- **Url**: https://www.benzinga.com/markets/options/21/07/21860822/10-information-technology-stocks-with-unusual-options-alerts-in-todays-session
- **check**: Eligibility uses the July 6 session after the July 5 market holiday; the model uses trading-session ages.

## No News

- **ticker**: META
- **prediction_date**: 2021-01-04
- **price**: 0.00139519898221
- **combined**: 0.00139519898221
- **check**: Exact price fallback; no news-only forecast.

## Split Target

- **ticker**: AAPL
- **prediction_date**: 2020-08-27
- **entry_date**: 2020-08-28
- **exit_date**: 2020-09-03
- **saved_target_decimal**: -0.0291399506306
- **recomputed_target_decimal**: -0.029139816127935037
- **difference_pp**: 1.345026649640646e-05
- **check**: Adjusted entry/exit prices reproduce the outcome; split is embedded in the adjustment basis.

## Ordinary Target

- **ticker**: AAPL
- **prediction_date**: 2021-06-15
- **entry_date**: 2021-06-16
- **exit_date**: 2021-06-22
- **saved_target_decimal**: 0.0280106540635
- **recomputed_target_decimal**: 0.028010179589188833
- **difference_pp**: 4.744743111670391e-05
- **check**: Adjusted entry/exit prices reproduce the outcome; split is embedded in the adjustment basis.

## Training Boundary

- **ticker**: AAPL
- **prediction_date**: 2020-12-31
- **exit_date**: 2021-01-08
- **check**: Excluded from the fit ending in 2020 because the outcome reaches 2021.

## Duplicate Headline

- **ticker**: ABBV
- **prediction_date**: 2020-02-13
- **headline**: AbbVie Q4 19 Earnings Conference Call At 9:00 AM ET
- **check**: Same normalized headline occurs under multiple IDs in this raw window; final preparation deduplicates on row and normalized headline.
