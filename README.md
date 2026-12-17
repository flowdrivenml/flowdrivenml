# On the diminishing returns of financial overengineering

**Pavlo Vanat** · Working paper № 01 · Lisbon time

*Building systems, mostly to avoid admitting the market was right.*

Currently investigating whether sufficient computational complexity can compensate for insufficient predictive power.

![Illustrative curves. Infrastructure and compute rise while predictive power fluctuates around zero.](assets/complexity.svg)

*Fig. 1. The Rust rewrite reduced the time required to reach the same conclusion.*

## Experimental observations

<!-- live:start -->
![Language distribution and weekly contribution candles](assets/observations.svg)

*Figs. 2–3. Public non-fork repositories, up to 100 most recently pushed. Each candle spans the weekly low and high daily contribution counts. The body connects the first and last day. Cyan indicates a flat or rising count.*

**550 contributions in 12 weeks.** The null hypothesis remains in excellent health.
<!-- live:end -->

## Research apparatus

| Instrument | Intended purpose |
| --- | --- |
| [Marketforge](https://github.com/flowdrivenml/marketforge) | Putting questionable market hypotheses into production. |
| [mini-fintickstreams](https://github.com/flowdrivenml/mini-fintickstreams) | Receiving bad news in real time. |
| [PyRust-Data-Lab](https://github.com/flowdrivenml/PyRust-Data-Lab) | Controlling every variable except the market. |

![Illustrative effect estimate with a confidence interval crossing zero](assets/interval.svg)

*Fig. 4. We increased the sample size. Zero declined to leave.*

**Funding disclosure** — Self-funded, unfortunately.
