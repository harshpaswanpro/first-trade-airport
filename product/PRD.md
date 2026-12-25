# Charges you can see coming

**Status:** proposal by a student, for discussion. Numbers marked (example) need Upstox's own data.

## Problem

Some customers open the app and find their balance below zero. They did not expect it and cannot see why. In 251 reviews with a reason, 31 were about this. The public reply often sends them to a ledger report, where the reason is a short code in the "narration" column.

## Who it is for

1. **The first-time investor who stopped.** Opened an account, never traded, and finds two yearly fees.
2. **The active customer who tapped yes.** Switched on a feature from a pop-up and did not see its cost.

## Goal

A customer can say why the balance is negative within 30 seconds, without contacting support.

## Not in scope

Changing any fee, refunds, tax reports, and the outage problems. App failures need their own project.

## Requirements

| # | Requirement | Must or could |
|---|---|---|
| 1 | When charges take the balance below zero, the home screen says so in one line | Must |
| 2 | One tap opens the reason in plain words: what, when, how many times, GST included | Must |
| 3 | A message 30, 7 and 1 days before the yearly fee, with the amount | Must |
| 4 | The total cost, GST included, before the customer confirms a pledge | Must |
| 5 | If it may be their only demat account, with up to Rs 4 lakh in it, offer to check for SEBI's basic account, which has no yearly fee | Must |
| 6 | A clear way to close an unused account from the same screen | Could |

Requirement 5 may lower fee income, so finance and compliance must agree first. SEBI already asks brokers to review eligible accounts every billing cycle, so the screen should show the result of that review and not decide it.

## Wireframes

```
 TODAY (my sketch)                          PROPOSED
 Home > Funds > Ledger > Entry              Home > Why
 +-----------------+                        +----------------------------+
 | Balance  -708   |                        | Balance  -708              |
 | Watchlist       |                        | 2 charges took you below 0 |
 | Orders          |                        | [ See what they were ]     |
 | Funds         > |                        +----------------------------+
 +-----------------+                        +----------------------------+
 | Narration:      |                        | The yearly account fee was |
 | DP AMC 2025-26  |                        | charged twice: 12 Jun 2025 |
 +-----------------+                        | and 12 Jun 2026, Rs 354    |
                                            | each with GST.             |
                                            +----------------------------+
```

The working version is the [Kiosk](https://harshpaswanpro.github.io/first-trade-airport/).

## Measures

- **Main:** share of customers with a surprise negative balance who contact support within 7 days
- **Also watch:** time to find the reason, share who add money, share who place an order within 30 days
- **Must not get worse:** account closures, complaints to NSE, app crashes

## Risks

| Risk | What to do |
|---|---|
| Showing fees clearly makes more people leave | Track closures, and compare them with people who saw no message |
| The reason shown is wrong | Build it from the same ledger entry and link to it |
| Too many alerts | Three at most for each yearly fee |

## Open questions for Upstox

1. How many accounts are negative only because of fees, and how many of those ever pay?
2. What share of support contacts are about a charge?
3. How are "lifetime free" accounts marked in the system?