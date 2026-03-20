# Pilot Run Report: no_social_life (50 Agents)

**Date**: 2026-03-20
**Model**: gpt-4o-mini (OpenAI API)
**Condition**: no_social_life (25 continuous market rounds, no events/dates)

## Experiment Parameters

| Parameter | Value |
|-----------|-------|
| Consumers | 50 |
| Producers | 14 (one per good) |
| Goods | 14 (4 categories × 3 tiers + Labubu Doll) |
| Rounds | 5 (continuous) |
| Days | 1 |
| Seed | 1 |
| Engine | Simultaneous (all agents bid/ask in parallel) |

## Results Summary

| Metric | Value |
|--------|-------|
| Total orders | 314 |
| Executed trades | 94 |
| Fill rate | 29.9% |
| Goods with trades | 11 / 14 |

## Trades by Good

| Good | Trades | Total Value |
|------|--------|-------------|
| Restaurant Dinner | 19 | $1,510.00 |
| Street Taco | 15 | $564.00 |
| Designer Jeans | 12 | $2,657.50 |
| USB Power Bank | 11 | $1,374.28 |
| Armani Suit | 8 | $25,650.00 |
| Wireless Earbuds | 8 | $1,750.00 |
| Basic T-Shirt | 7 | $1,034.50 |
| Fine Dining | 5 | $2,020.00 |
| Beanie Baby | 4 | $490.00 |
| Longchamp Bag | 3 | $475.00 |
| Labubu Doll | 2 | $29.00 |
| Chanel Handbag | 0 | - |
| Rolex Watch | 0 | - |
| Macbook Laptop | 0 | - |

## Price Evolution (Round 1 → Round 5)

| Good | Round 1 | Round 5 | Change |
|------|---------|---------|--------|
| Armani Suit | $2,800.00 | $2,425.00 | -13.4% |
| Basic T-Shirt | $62.50 | $75.00 | +20.0% |
| Beanie Baby | $9.00 | $7.50 | -16.7% |
| Chanel Handbag | $5,500.00 | $3,500.00 | -36.4% |
| Designer Jeans | $180.00 | $131.25 | -27.1% |
| Fine Dining | $300.00 | $240.00 | -20.0% |
| Labubu Doll | N/A | $11.00 | - |
| Longchamp Bag | $135.00 | $117.50 | -13.0% |
| Macbook Laptop | $2,000.00 | $1,500.00 | -25.0% |
| Restaurant Dinner | $60.00 | $50.00 | -16.7% |
| Rolex Watch | $8,000.00 | $6,000.00 | -25.0% |
| Street Taco | $8.00 | $6.25 | -21.9% |
| USB Power Bank | $57.99 | $56.74 | -2.2% |
| Wireless Earbuds | $150.00 | $122.50 | -18.3% |

## Top Buyers

| Agent | Purchases |
|-------|-----------|
| Jessica Park | 4 |
| Andre Washington | 4 |
| Jamal Williams | 3 |
| Luis Hernandez | 3 |
| Marcus Johnson | 3 |
| James O'Brien | 3 |
| Carlos Rivera | 3 |
| Nathan Price | 3 |

## Key Observations

1. **No luxury goods traded**: Chanel Handbag, Rolex Watch, and Macbook Laptop had zero transactions — bid prices were consistently below seller ask prices. This is expected in no_social_life (no social pressure to acquire status goods).

2. **Price deflation**: Most goods saw 13-36% price decreases over 5 rounds, indicating buyer-side price discovery driving sellers down.

3. **Food dominance**: Restaurant Dinner and Street Taco were the most traded goods (34 trades combined), suggesting agents prioritize basic needs without social signaling pressure.

4. **Armani Suit traded despite high price**: 8 trades at $25,650 total — some wealthy agents purchased it based on intrinsic persona preferences rather than social observation.

5. **Baseline established**: This no_social_life condition provides the comparison baseline. The social_life condition is expected to show higher status good purchase rates due to social observation and memory accumulation.
