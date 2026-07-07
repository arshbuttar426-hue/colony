# Task 03: CSV Column Sum

Write a Python function called `csv_column_sum` that sums a column in a CSV string.

## Specification

| Field | Value |
|---|---|
| Function name | csv_column_sum |
| Return type | float |
| Parameter 1 | csv_string: str |
| Parameter 2 | column_name: str |
| Parameter 3 | delimiter: str = ',' |
| Parameter 4 | has_header: bool = True |
| Behavior | parses CSV string, finds column by name (or index if no header), sums numeric values |
| Behavior | if has_header=False, column_name is integer index (0-based) |
| Edge case | empty CSV returns 0.0 |
| Edge case | missing column raises ValueError |
| Edge case | non-numeric values in column are skipped (not counted in sum) |
| Edge case | negative numbers must be handled |
| Max lines | 25 lines |
| Standard lib only | yes (csv module) |
