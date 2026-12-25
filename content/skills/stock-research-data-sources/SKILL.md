---
name: stock-research-data-sources
description: Choose and verify sources for Indian and US stock research, Indian mutual funds, portfolio holdings, prices, valuation, flows, insider trades, and investor commentary.
---

# Stock research data sources

Use this skill to choose the right evidence for each claim. Use Data-backed stock analysis alongside it when the task calls for a business thesis, earnings analysis, or valuation judgment.

Download the ZIP and choose one installation option.

- **Option 1 — Terminal.** For Codex, extract the ZIP into `.agents/skills/` for one project or `~/.agents/skills/` for all projects. For Claude Code, use `.claude/skills/` or `~/.claude/skills/`. Open the project in your assistant and ask it to use the stock research data sources skill.
- **Option 2 — App upload.** In Claude, go to **Plugins → Add → Upload plugin** and select the skill ZIP. In ChatGPT, go to **Plugins → Skills → Add → Upload from your computer** for this skill ZIP. ChatGPT’s plugin ZIP upload is for exported plugin archives.

See the [installation guide and full source list](/blog/ai-stock-research-data-sources/#install-the-skills).

Web access is needed to look up online sources. A broker connection is useful when the question requires your holdings or account prices. Add the separate [Data-backed stock analysis skill](/finance/skills/data-backed-stock-analysis/) for a business and valuation review.

## Identify what needs verification

- Confirm the issuer, listing, currency, fiscal period, and cutoff date. For a live quote, report the exchange, timestamp, time zone and whether the price was live, delayed, or the latest completed close.
- Separate reported results, management guidance, third-party estimates, your calculations, and investor opinion. Give a source link for every material number. For calculated figures, cite the inputs and show the arithmetic or formula.
- For financial comparisons, reconcile standalone versus consolidated statements, original versus restated figures, and reported versus adjusted earnings. Keep trailing and forward valuation multiples separate. Flag missing sources or differences you cannot reconcile.

## Use primary evidence for company results and guidance

- **India:** Search the company’s investor relations page and the [NSE](https://www.nseindia.com/companies-listing/corporate-filings-announcements) or [BSE](https://www.bseindia.com/corporates/ann.html) exchange filings for results, annual reports, investor presentations, exchange disclosures and call transcripts. Use [Screener.in](https://www.screener.in/) to pull together historical financials, cash flow, ROCE and shareholding. Verify material figures against the filed statements. Attribute guidance to the dated call or presentation.
- **United States:** Use [SEC EDGAR](https://www.sec.gov/search-filings) and company investor relations pages. Use 10-K, 10-Q and 8-K filings as applicable. [Seeking Alpha](https://seekingalpha.com/earnings/earnings-call-transcripts) can help locate transcripts and competing theses when the source is accessible. Use [TrendForce](https://www.trendforce.com/) for memory and display pricing or industry capacity, with the product and period stated. Use [Koyfin](https://www.koyfin.com/help/charts-and-graphs/) and [Stock Analysis](https://stockanalysis.com/) for valuation history. Check the denominator and date before comparing multiples.
- **Indian mutual funds:** Use [AMFI](https://www.amfiindia.com/research-information) for NAV, AUM and industry flows. Verify scheme, plan, option and dates before comparing NAVs or returns. Use the AMC’s factsheet or disclosures when you need portfolio holdings or the scheme benchmark.

## Choose a price or portfolio source

- Use the authorised broker connection for holdings, quantity, average cost and available prices. Supported examples include [Kite MCP](https://zerodha.com/products/mcp/), [Groww MCP](https://groww.in/updates/groww-mcp) and [INDmoney MCP](https://www.indmoney.com/mcp). Use Kite CLI where an existing Kite session is available. Restrict portfolio access to the data needed for the request and perform read-only research.
- If a broker quote is unavailable, use [TradingView](https://www.tradingview.com/mcp/docs/), [NSE MCP](https://www.nseindia.in/nse-mcp), or the community project [TradingMCP](https://github.com/atilaahmettaner/tradingmcp) for applicable public market data. Check the feed’s coverage, delay and entitlements. State if the latest quote or cost basis is unavailable. Use consistent adjustment, currency and dates when comparing price history and benchmarks.

## Treat secondary sources as context

- Use [TipSheet](https://tipsheet.markets/stocks/valuation/) for Indian market valuation context. Report third-party fair-value estimates only with their date, assumptions and source. A historic range does not by itself establish fair value.
- Use [NSE institutional activity](https://www.nseindia.com/reports/fii-dii) for aggregate FII/DII flows. Use [NSE insider disclosures](https://www.nseindia.com/companies-listing/corporate-filings-insider-trading), [bulk and block deals](https://www.nseindia.com/report-detail/display-bulk-and-block-deals) or [SEC Form 4](https://www.sec.gov/edgar/search/#/forms=4) for individual disclosures. Check transaction type, transaction date, report date and context before interpreting a trade.
- Use [X](https://x.com/) for investor and analyst discussion, [Reddit](https://www.reddit.com/) for retail discussion, and [Stocktwits](https://stocktwits.com/) for ticker discussion and sentiment. Treat these as opinion and market context. For an investor thesis on Seeking Alpha, Substack or elsewhere, link the piece and the author’s profile, state the experience the profile supports, and label an unverified track record. Verify factual claims against the source appropriate to the claim.

## Apply the source order

1. Start with company filings and earnings calls for results and management statements.
2. Use Screener.in to assemble historical figures for Indian stocks, then check material figures against filings.
3. Use an authorised broker connection for holdings and prices. If unavailable, check the available market-data alternatives and label their delay.
4. Use industry research, valuation platforms and analyst or investor articles for context. Attribute estimates and check their dates and assumptions.
5. Link material numbers and their original sources. If a number cannot be verified, say so and leave it out of calculations that depend on it.
