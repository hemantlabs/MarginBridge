# MarginBridge

**Explain why operating profit missed plan.** Split the variance into volume, price, discount, unit cost and overhead, in a browser or as a Python and Excel report.

**[Explore the interactive example](https://hemantlabs.github.io/MarginBridge/)** · [Excel report](https://hemantlabs.github.io/MarginBridge/sample.xlsx) · [Sample CSV](sample.csv) · [Python analysis](marginbridge.py)

[![Checks](https://github.com/hemantlabs/MarginBridge/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/hemantlabs/MarginBridge/actions/workflows/check.yml)

[![MarginBridge showing a ₹1,00,000 profit shortfall split into five drivers](preview.png)](https://hemantlabs.github.io/MarginBridge/)

## Sales rose ₹2.2 lakh. Why did profit fall?

Net sales beat plan by ₹2,20,000. Operating profit missed by ₹1,00,000. The bridge splits the miss into five drivers with no unexplained difference.

| Operating profit bridge | INR |
| --- | ---: |
| Plan | 4,00,000 |
| More units at planned contribution | +1,20,000 |
| Higher list price | +60,000 |
| Larger discounts | −1,20,000 |
| Higher unit cost | −1,20,000 |
| Higher fixed cost | −40,000 |
| Actual | 3,00,000 |

**Try it** · Change the actual discount from ₹200 to ₹100. At the same volume, operating profit rises to ₹4,20,000. Consider whether that volume would hold if customers paid more.

## How much volume can a price change cost?

[Open the pricing experiment](https://hemantlabs.github.io/MarginBridge/#trade). Recover half the ₹200 discount in the sample. At ₹550 contribution per unit, 1,164 units earn ₹4,00,200. One fewer earns ₹3,99,650. That gives a 36-unit cushion against the ₹4 lakh plan.

The slider changes the experiment only. **Download all 101 pricing scenarios** exports one row per percentage point. Filter `selected` to `yes` for the current slider. A positive `gap_to_plan_inr` is a shortfall and a negative value is a surplus. The sample at 50% earns ₹4,20,000 at 1,200 units, ₹20,000 above plan.

The minimum and maximum columns give the inclusive range that meets plan within 0–10,00,000 units. Blank bounds mean no feasible volume. With a negative contribution, selling more can reduce profit. **Export Python input CSV** still keeps your base scenario. The model holds costs fixed and calculates a threshold, not a demand forecast. Run `node --test pricing.test.cjs` to check the boundaries, including loss-making units.

## Run the Python report

Use Python 3.10+ from the project directory.

```sh
python -m pip install -r requirements.txt
python marginbridge.py sample.csv review.xlsx
python -m unittest -v
```

Use a new output filename for each run. The Excel report is a static snapshot with three sheets. Profit review shows the running profit and reconciliation residual, By product shows each driver, and Input snapshot preserves the underlying figures. Rerun after changing the CSV.

## Model and limits

- Use the sample header, one distinct product per row, up to 100 rows and the same reporting period. Enter zero units for new or discontinued products in the absent period.
- Use whole rupees excluding taxes. Enter price, discount and variable cost per unit. Enter fixed costs as a total for the period and allocate shared expenses once. Maximum 1,000,000 units or rupees per unit and ₹999,999,999 fixed costs per row.
- Operating profit = units × (list price − discount − unit cost) − fixed costs. Volume uses planned contribution per unit. List price, discount and unit cost changes use actual units. Product mix is included in product-level volume effects.
- The browser models one product and exports a Python-ready CSV. Add rows for a portfolio report. Inputs remain local. No sign-in or bank connection required.

[All tools and cases](https://hemantlabs.github.io/hemantlabs/) · [GitHub profile](https://github.com/hemantlabs)

Built by Hemant Raut with OpenAI Codex assistance. MIT license.
