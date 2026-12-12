# Breakwater · Where Solana trades happen

**One PENGU pool held 0.32% of sampled reserves and recorded 46.56% of sampled 24-hour volume.** The [ZeroFi / USDC pool](https://www.geckoterminal.com/solana/pools/D4J77RpC5k8Nkh6h8bUw2CJBJrykSRqMuNz49f2Fbx3a) reported $13,283.43 in reserves and $212,005.85 in volume. Those figures come from the same 20 pools at 09:52:04 UTC on December 12, 2026. A current API response will differ.

Breakwater helps journalists and analysts check which exchanges and paired assets matter most for reserves, trading dollars and trade counts. For each measure, it finds the exchange and paired mint whose combined pools contain the most of that measure. A pool at the intersection counts once.

![PENGU activity comparison](screenshots/activity.png)

## Run it in 10 seconds

Open **index.html** in a modern browser. Both samples and the daily check are embedded. No install, key or wallet is required. Alternatively run `python -m http.server 8000 --bind 127.0.0.1` here and open [the local page](http://127.0.0.1:8000/).

1. Start on **Activity**. Switch among **Reserves**, **24h volume** and **24h trades**. Each selection highlights a different PENGU scenario. The table below the bars links every pool to its source.
2. Click **Use mapped pairs only**. The volume gap moves from 59.69 to 59.91 percentage points. **Restore all pools** before exploring the original comparison. Use **Save card** to export a PNG.
3. Select **View exclusions in matrix** to trace the chosen pair through the reserve matrix. On **Stress test**, select **Return to original study** to replay the earlier reserve-only scan.

## Three measures, three answers

Each percentage describes the share of the same sample outside the selected exchange and paired mint. The total sample contained $4,152,351.96 in reserves, $455,290.24 in reported 24-hour volume and 10,660 buys plus sells.

| Largest exclusion by | Pair | Reserves outside | Volume outside | Trades outside |
|---|---|---:|---:|---:|
| Reserves | Meteora + SOL | 7.01% | 68.12% | 47.77% |
| Volume | Orca + USDC | 19.83% | 8.43% | 41.57% |
| Trade count | ZeroFi + SOL | 38.44% | 21.90% | 18.64% |

**Volume gap** measures the volume share outside the reserve-maximizing exclusion minus the share outside the volume-maximizing exclusion. Compare the two rows using unrounded shares. The gap stayed at least 10 points in 18 of 20 single-pool omissions. The omitted pool changes both the denominator and the winning pairs.

Across the follow-up, JUP, PENGU, SPX and USDT reached 10 points. After filtering, JUP, PENGU, SPX and PUMP reached it. USDT fell from 91.12 to 3.82. These comparisons are exploratory. This volume gap differs from the reserve shortcut gap in the original Token index.

**Seven-day check.** We held the December 12 pool list and reserve ranking fixed and substituted daily USD volume. The gap measured 72.14 points on Dec 5, 65.48 on Dec 6 and 60.86 on Dec 11. Dec 7–10 each had just 19 of 20 candles and were left unscored. This retrospective check conditions on pools selected later. It does not establish historical reserves, persistence throughout the week, execution quality or actual outage behavior. Routed trades can appear in more than one pool.

**How to verify.** Run `python activity_check.py` offline. The browser filters the records directly. Python separately adds row and column totals and subtracts the intersection. Ties use the smallest remaining reserve, then volume, then trade count. When all three tie, the displayed pair follows the deterministic matrix order. In top-ten mode all three measures use the same ten pools selected by reserves after any mapping filter. If a measure has any missing values or a zero total, the dashboard withholds that comparison. For a fresh historical fetch run `python daily.py` in a copy with the dated follow-up and rerun `python assemble.py`. This calls GeckoTerminal's pool OHLCV daily endpoint once per pool plus retries. Daily data in daily.json include response dates, request URLs and hashes.

## Original reserve study

The original observation at 09:16:02 UTC has no trade or volume fields. The **Token index** uses this first sample. **Activity** uses the follow-up or a fresh scan.

1. In the original PENGU stress test, select **Largest groups**. The model removes Orca and SOL, leaving about $1.60 million.
2. In the pool matrix select the **Meteora × SOL** intersection. The removed groups overlap much less. Now about $292,000 remains. The model imagines loss of the pools tagged with either dependency, with every other pool unchanged.
3. Scroll to **What the totals hide**. Switch between Lowest, Observed and Highest. Compare row and column totals. Even the best possible map with those totals can retain only 28.27% in its worst case. The two alternate maps are mathematical constructions.
4. Try the missing-pools slider, switch to individual DEX IDs, or open the pool audit. The **Token index** sorts by gap, reserve, remaining share or market cap. Select a token and save a shareable PNG from the stress test.

5. Under **Scan history**, select the later timestamp. Compare the two intraday observations. Open **Audit** for 24-hour volume and trade counts in the second sample. Switch to USDT, compare all pools with mapped pairs only, and look at the unmapped reserve share.
6. Select **Scan live** for the displayed token, or paste a Solana mint. This requests the first page from GeckoTerminal and checks CoinGecko's mint registry. The static site works without a backend where browser network policy and provider limits permit. **Refresh every 5 min** checks the displayed mint while the current analysis tab remains visible. A failed scan keeps the displayed observation. Live scans leave the original index and research results unchanged.

![PENGU stress test](screenshots/stress.png)

![Cross-token comparison](screenshots/index.png)

![USDT pool activity and mapping checks](screenshots/audit.png)

## How Coingecko API is used

[Data provided by Coingecko](https://www.coingecko.com/en/api). [On-chain data provided by GeckoTerminal](https://www.geckoterminal.com/).

- [CoinGecko coins/list](https://api.coingecko.com/api/v3/coins/list?include_platform=true) maps the IDs in universe.txt to **Solana mint addresses** and supplies labels for paired mints. A ticker string never selects a pool. The mapping determines the entire pool sample.
- [CoinGecko coins/markets](https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=solana-ecosystem) supplies global market cap and its timestamp for the index. Global market cap is separate from pool reserves. If a coin falls off that first page its cap shows a dash.
- [GeckoTerminal public on-chain API](https://api.geckoterminal.com/docs/index.html) provides the first page at `/api/v2/networks/solana/tokens/{mint}/pools`. The derived sample includes pool address, DEX ID, other mint, label and reported reserve in cents. snapshot.json records URLs, HTTP dates and SHA-256 hashes of responses for provenance. A later fetch will usually differ. No raw feed or key is required for replay.

- **The CoinGecko mapping changes the calculation.** In the original sample we infer coverage from the saved address fallback labels. The follow-up matches CoinGecko's Solana list directly. The live scanner caches this list for an hour. If the request fails, it uses CoinGecko IDs included with pool metadata and discloses the fallback. Wrapped SOL is always recognized. A match never guarantees that a reserve is reliable.
- **Optional direct CoinGecko Onchain access.** Set COINGECKO_PRO_API_KEY or COINGECKO_DEMO_API_KEY in the process environment with a plan that supports the endpoint, then run `python server.py` and open http://127.0.0.1:8000/. The local server requests `/api/v3/onchain/networks/solana/tokens/{mint}/pools?include=base_token,quote_token,dex` with a plan-specific header. With neither variable it uses the public GeckoTerminal route. The two bundled observations use public requests. This loopback helper is for local research. Deploy the standalone index.html for key-free hosting.
- **History.** The browser stores up to 12 live observations per mint in local storage where available. Clear site data to remove them. Live lookups reuse results for five minutes. Browser-direct timestamps are retrieval times. The local helper and bundled samples use provider HTTP dates where available. Upstream responses may be cached. A cached observation can be replayed by selecting its timestamp. For a custom mint, paste the same address again to recall its scans.

## How Solana is used

Each row is a Solana liquidity pool. We resolve the target on either side of the pair, use the other SPL mint as a column, and assign the pool's exchange family to a row. Pool links in the audit open GeckoTerminal. Wrapped SOL appears as SOL. Unrecognized mints have abbreviated address labels. Family mode groups Raydium, Meteora and Saros variants by brand and groups Pump.fun with PumpSwap. Other DEX IDs stay separate. These are analytical scenarios. A common brand may operate several independent systems.

## Reproduce and refresh

Use Python 3.10 or newer, with normal assertions enabled, from this folder. On Windows substitute `py` for `python` if needed. These four commands are offline and use the standard library.

```sh
python audit.py
python margins.py
python verify.py
python assemble.py
```

The first two regenerate audit.json and bounds.json. The third checks the two samples with and without unmapped pairs. The last embeds the dated observations, daily data, pools.js, scanner.js and activity.js into template.html. The output index.html is self-contained. For optional browser checks, install Playwright in a virtual environment, run `python -m playwright install chromium` and then run `python ui_test.py`, `python activity_test.py` and `python scan_test.py`. Add `--online` to the latter to exercise live PENGU scans through the static page and local helper. An existing Chromium executable can be specified via CHROME_BIN. No environment file is loaded automatically.

Keep daily.json with its dated sample. For a new study, omit daily.json from the working copy so the historical panel is hidden. To refresh **only the follow-up**, run `node collect.cjs` with Node.js 20+ in a working copy, then `python verify.py` and `python assemble.py`. This fetches the CoinGecko platform list and one page per mint. The collector checks every target identity and writes followup.json after all requests succeed. For offline normalization it also accepts a path to a directory containing each response as `<id>.raw` and its HTTP date as `<id>.date`, including coins.raw and coins.date. The published package includes derived observations and response hashes. Raw feeds are excluded.

To replace **the original study** with new public data, work in a copy so the original experiment stays intact.

```sh
python refresh.py
node collect.cjs
python audit.py
python margins.py
python verify.py
python assemble.py
```

The fetcher uses 26 public API requests for this cohort, plus any retries. It waits four seconds between pool requests and backs off on transient failures. If a full fetch fails, it keeps the prior snapshot. The two CoinGecko endpoints may require a plan in some environments. The included record was collected using public requests and the same normalization logic with local response files, retrying rate-limited requests. A separate network smoke test of refresh.py returned 20 PENGU pools. The second 24-token sample was collected separately with pool metadata and normalized through collect.cjs. Do not put credentials into the browser app. For a different cohort edit universe.txt in a separate copy using valid CoinGecko IDs with Solana mints. Keep the pre-analysis record and dated results separate from new experiments.

## Results from 12 December 2026

The 24 purposively selected tokens returned 480 pool observations. Two reserves were missing, one for USDG and one for PYUSD. The remaining 478 observations represent 458 distinct pool addresses. Shared pools can appear under both assets. **Do not sum reserves across tokens.** Response timestamps span 09:13:26–09:18:39 UTC. These are sequential, potentially cached observations.

| Grouping | Scenario pairs | Any independent-choice error | Error ≥10 percentage points | Greedy misses |
|---|---:|---:|---:|---:|
| DEX family | 1,069 | 16/24 | 5/24 | 0 |
| DEX ID | 1,444 | 16/24 | 7/24 | 0 |
| Ten largest sampled pools, families | 446 | 15/24 | 5/24 | 0 |

The five family-mode gaps over ten points were PENGU 31.21, BONK 27.09, MSOL 25.53, USDT 15.52 and JUPSOL 14.39. The stronger greedy rule tied the exact calculation on all 24 tokens. Of five pairs matched within 10% on observed reserve, none reached the preselected 20-point spread. The maximum was BONK versus JTO at 11.36 points. The exploratory fixed-totals interval was at least ten points wide for 14 of 24.

See [the question record](protocol.md), [proofs and controls](math.md) and the Research notes tab. The site computes results from the embedded sample. The figures in this README refer to the dated sample only.

## Which findings survived another look?

The second collection used the same 24 mints and 478 retained pool observations. Pool responses span 09:50:11–09:54:38 UTC on 12 December 2026. These two observations are minutes apart and cannot establish a long-term trend. The following checks were added after the original study.

| DEX family gap, percentage points | Original | Original mapped | Follow-up | Follow-up mapped |
|---|---:|---:|---:|---:|
| PENGU | 31.21 | 32.12 | 31.17 | 32.08 |
| USDT | 15.52 | 0.00 | 17.20 | 0.00 |
| Tokens with gap ≥ 10 points | 5/24 | 4/24 | 5/24 | 4/24 |

**Why flag USDT?** Nine unmapped counterassets account for 99.69% of its original reported reserves. Excluding those pairs changes the sampled amount from $6.20 billion to $19.53 million. In the follow-up, [one Orca pool](https://www.geckoterminal.com/solana/pools/D2wPjZvu6pMa4zww8E8VaAKh9XrxTS5CddPrzbpLPLLs) reported $1.84 billion in reserves, $6,292.72 in daily volume and six buys plus sells combined. Treat USDT as a sensitivity example. The provider’s reported reserve values have not been reconciled against on-chain vault balances.

The activity flag marks 24-hour volume below 0.1% of reserves. The threshold is exploratory and flags do not exclude a pool. A mapping warning appears when at least 10% of reserves lack a match. The mapped-only filter runs before selecting the largest ten pools. The app computes volume and reserve amounts to cents. Trades are reported buys plus sells.

## Limits and credits

Reserves include both sides and may be stale, concentrated outside the active price range, inflated or otherwise unreliable. The first page need not contain the largest pools by reserve. We do not infer execution capacity, trader losses, price impact, outage likelihood, time to sell or prospective returns. A mint outage is a hypothetical exclusion of pairs containing that mint as counterasset. No routing, substitution, price feedback or market recovery is modeled.

[Birdeye](https://birdeye.so/data-api/skills/skill-lp-analysis) and [MadeOnSol](https://madeonsol.com/api-docs) already provide pool-level and concentration measures. The row/column optimization has prior art in [AtCoder Rook Score](https://atcoder.jp/contests/abc298/tasks/abc298_f?lang=en). The fixed-margin argument uses classical [Fréchet bounds](https://pmc.ncbi.nlm.nih.gov/articles/PMC17264/) and transportation tables. The contribution here is a reproducible scenario tool with explicit constructions and a matched comparison. No priority claim is made for the mathematics. New project created on 12 December 2026 with OpenAI Codex assistance.
