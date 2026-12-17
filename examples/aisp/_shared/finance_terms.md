# Finance terms for shared-resource examples

A catalog may share this glossary between skills. Stock Analysis ships its own copy for standalone use.

| Term | Plain definition |
|------|------------------|
| Moving average | The mean closing price over the sampled window; smooths short-term noise. |
| Volatility | The population standard deviation of sampled closing prices over the window; not annualized return volatility. |
| Trend | The direction from the first to the last close in the window: up / down / flat. |
| Signal | A notable pattern in the indicators worth highlighting; descriptive, never a trade instruction. |

> These definitions are informational. Any skill that uses them must state that its
> output is **not financial advice** (a `non_negotiable` red line in
> `stock_analysis_aisp`, enforced by `report.step2:sys.assert`).
