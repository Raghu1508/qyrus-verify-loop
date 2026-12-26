# Tidy the checkout item total

Refactor the item total loop in `src/utils/orderCalculations.js`. No behaviour change.

Must still hold on Checkout: Overview:
- Item total is the sum of every item in the cart.
- Tax is 8% of the item total, to 2 decimals.
- Total is item total plus tax.
