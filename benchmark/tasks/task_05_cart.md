# Task 05: Shopping Cart

Write a Python class called `ShoppingCart` for an e-commerce shopping cart.

## Specification

| Field | Value |
|---|---|
| Class name | ShoppingCart |
| Method 1 | __init__(self) -> None (initializes empty items dict) |
| Method 2 | add_item(self, item_id: str, name: str, price: float, quantity: int = 1) -> None |
| Method 3 | remove_item(self, item_id: str, quantity: int = 1) -> None |
| Method 4 | get_total(self) -> float |
| Method 5 | get_item_count(self) -> int (total items, sum of quantities) |
| Method 6 | apply_discount(self, code: str) -> float |
| Method 7 | clear(self) -> None |
| Internal storage | dict[str, dict] with keys: name, price, quantity |
| add_item | if item exists, increment quantity; price must be > 0 or raise ValueError |
| remove_item | if quantity >= stored quantity, remove item entirely; if item doesn't exist, no error |
| get_total | sum of price * quantity for all items, after discount |
| apply_discount | codes: SAVE10=10% off, SAVE20=20% off; invalid code returns 0.0 discount |
| get_item_count | sum of all quantities |
| clear | removes all items |
| Max lines | 50 lines |
| Standard lib only | yes (no external deps) |
