# Ignore spaces around the postal code

On Checkout: Your Information (`src/pages/CheckOutStepOne.jsx`), spaces around the postal code should not count.

Must hold:
- An empty postal code, or one of only spaces, shows "Error: Postal Code is required" and stays on the page.
- A valid code such as " 12345 " continues to Checkout: Overview.
- First and last name are still required.
