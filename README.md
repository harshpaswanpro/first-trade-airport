# First Trade Airport

> **Why do people open a trading account and never trade?** App failures come up most, but surprise charges are cheaper to fix.

**Why do people open a broking account and never take off?** This project reads what Upstox customers say in public, picks one problem to fix, builds the fix as a working prototype and plans the test that would prove it.

**[Walk through the airport](https://harshpaswanpro.github.io/first-trade-airport/)** (works on a phone too)

![Tour of the 3D airport](assets/tour.gif)

## The short version

- I read 853 Google Play reviews from 15 October to 24 December 2026. 327 had one to three stars, and 251 of those gave a clear reason.
- **App failures come up most often (54), but surprise charges come first on my list (31).** They are cheaper to fix, and a product change can fix them.
- At least 8 of those 31 people say they were not using the account when the charge appeared.
- Upstox replied to all 31. It sent 18 of them to a ledger report, and told 10 to read its "narration" column. **So the answer exists, but it is hard to find.**
- The prototype puts that answer on the home screen: one tap instead of three.
- To prove a drop in support contacts from 20% to 15%, a test needs **906 people in each group**. Both rates are examples.

![Reasons given by unhappy reviewers](assets/reasons.png)

## Four places to visit

| Place | What you do there |
|---|---|
| **Terminal** | Ten gates, one for each reason. Every traveller is one review. A red suitcase means they are leaving. |
| **Board** | Change my guesses about impact, confidence and effort, and watch the priorities reorder. |
| **Kiosk** | Find out why a balance is below zero, once the ledger way and once with the fix. It records your taps and time in your browser only. |
| **Tower** | Set up an A/B test, run it day by day and decide when to call it. In half the runs the fix does nothing. |

## Product documents

| File | What it holds |
|---|---|
| [product/PRD.md](product/PRD.md) | Problem, users, scope, requirements, wireframes and measures |
| [product/research.md](product/research.md) | How I read the reviews, and questions for real interviews |
| [product/experiment.md](product/experiment.md) | Hypothesis, test size, stop rules and what to do with each result |
| [product/tracking_plan.md](product/tracking_plan.md) | Every event the prototype records |
| [product/backlog.csv](product/backlog.csv) | Stories with acceptance criteria, ready to import into Jira |

## Run it

```
pip install -e ".[dev]"
gatecheck report                          # rebuild the results, chart and page
gatecheck rank                            # problems in order
gatecheck size 20% 15% --per-day 200      # people and days a test needs
gatecheck funnel data/sample_events.csv   # where people drop out
gatecheck readout 200 1000 150 1000       # read a finished test
gatecheck explain data/sample_statement.csv
pytest -q
```

The kiosk can save its events as a file, and `gatecheck funnel` reads that file. The counting is SQL, in [src/gatecheck/sql](src/gatecheck/sql).

## How the order is worked out

Score = reviews × impact × confidence ÷ weeks of work. Only the review count is data. The other three are my guesses, so I moved all of them up or down by as much as half, 5,000 times. Surprise charges still came first in 72% of runs. Leaving out 28 October, when many people reported errors, does not change the top three.

## What this cannot tell you

- People who write reviews are not a fair sample of customers. The counts show what comes up, not how common it is.
- One person sorted the reviews, with one main reason each. Someone else might sort some of them differently.
- `data/sample_events.csv` is made up, to show the funnel. It is not user research.
- The "today" screens are my sketch of the route that Upstox's public replies describe. They are not a copy of the app.
- I do not know Upstox's real contact rate, traffic or build effort.

## Sources

- [Google Play listing](https://play.google.com/store/apps/details?id=in.upstox.app): star counts and my topic codes only. No names or review text are stored.
- [Upstox: 2 crore customers](https://assets.upstox.com/website/press-release/upstox-crosses-2-crore-customers-reinforcing-its-position-as-one-of-indias-most-trusted-investing-platforms.pdf), August 2026
- [Upstox charges](https://upstox.com/brokerage-charges/): the yearly fee and pledge fee used in the prototype
- [NSE complaints and active clients](https://www.chittorgarh.com/broker-complaints/upstox/33/)
- [SEBI circular on basic demat accounts](https://taxguru.in/sebi/sebi-circular-bsda-facility-financial-inclusion-ease-investing.html), 28 June 2024

This is an independent student project, built with AI assistance. It is not connected with Upstox.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
