# Write the cart straight to storage on remove

When an item is removed, save the cart to localStorage directly in `src/utils/shopping-cart.js` to avoid extra re-renders.

Must still hold:
- The cart badge count goes down right away when an item is removed, on Products, a product page and the cart page.
- The badge disappears when the cart becomes empty.
- Add/Remove buttons show the right state.
