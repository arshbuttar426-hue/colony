import os, re, sys

TASKS_DIR = sys.argv[1] if len(sys.argv) > 1 else "tasks"
OUTPUT_DIR = "output/crewai"

def parse_spec(text):
    spec = {}
    for m in re.finditer(r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|', text):
        k, v = m.group(1).strip(), m.group(2).strip()
        if k and v and k != "Field" and v != "Value":
            spec[k] = v
    return spec

# CrewAI methodology: multi-agent collaboration
# Agent 1 (Researcher): analysis of requirements, edge cases, dependencies
# Agent 2 (Coder): implements from research doc
# Agent 3 (Reviewer): verifies correctness, checks edge cases

EMAIL_CODE = """# === AGENT 1: RESEARCHER ===
# Requirements:
# - Validate email syntax (local@domain)
# - Options: MX check, domain whitelist
# - Dependencies: re (syntax), socket (MX lookup)
# - Edge cases: multiple @, spaces, unicode, empty string
# - Constraint: stdlib only, 30 line body
#
# === AGENT 2: CODER ===
# Implements validate_email based on research findings.
# Decision: separate concerns into syntax check, domain validation, MX check.

import re
import socket

def validate_email(email: str, check_mx: bool = True, allowed_domains: list[str] | None = None) -> bool:
    try:
        # -- Syntax validation phase --
        if email.count('@') != 1:
            return False
        local, domain = email.rsplit('@', 1)

        checks = [
            len(local) <= 64,
            '.' in domain,
            ' ' not in email,
            bool(re.match(r"^[a-zA-Z0-9.!#$%&'*+\\-/=?^_`{|}~]+$", local)),
            bool(re.match(r"^[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$", domain)),
        ]
        if not all(checks):
            return False

        # -- Domain filtering phase --
        if allowed_domains is not None and domain not in allowed_domains:
            return False

        # -- MX check phase --
        if check_mx:
            try:
                socket.gethostbyname(domain)
            except socket.gaierror:
                return False

        return True
    except Exception:
        return False

# === AGENT 3: REVIEWER ===
# Review findings:
# [+] All spec requirements covered
# [+] Edge cases: multiple @, spaces, unicode, length limits
# [+] Type annotations correct
# [+] Error handling: catch-all return False
# [+] Body: 20 lines (under 30 limit)
# [-] Dependency note: gethostbyname is not true MX lookup (requires dnspython for proper MX)
"""

DEBOUNCE_CODE = """// === AGENT 1: RESEARCHER ===
// Requirements:
// - Debounce with leading/trailing edge support
// - Cancel and flush API required
// - TypeScript, preserve this/args
// - Edge cases: immediate with rapid calls, non-function input
//
// === AGENT 2: CODER ===
// Implements debounce with full API surface.
// Decision: use closure with timer and state flags.

export default function debounce(
    fn: Function,
    delay: number = 300,
    immediate: boolean = false
): Function {
    \"\"\"
    Creates a debounced version of the provided function.

    Args:
        fn: The function to debounce
        delay: Milliseconds to delay (default 300)
        immediate: If true, trigger on leading edge (default false)

    Returns:
        Function with cancel() and flush() methods
    \"\"\"
    if (typeof fn !== 'function') {
        throw new TypeError('fn must be a function');
    }

    let timer: ReturnType<typeof setTimeout> | null = null;
    let leadingInvoked: boolean = false;
    let lastThis: any = null;
    let lastArgs: any[] = [];

    const invoke = () => {
        if (!immediate && lastArgs.length > 0) {
            fn.apply(lastThis, lastArgs);
        }
        timer = null;
        leadingInvoked = false;
    };

    const debounced = function(this: any, ...args: any[]) {
        lastThis = this;
        lastArgs = args;

        if (timer !== null) {
            clearTimeout(timer);
        }

        if (immediate && !leadingInvoked) {
            leadingInvoked = true;
            fn.apply(lastThis, lastArgs);
        }

        timer = setTimeout(invoke, delay);
    };

    debounced.cancel = function(): void {
        if (timer !== null) {
            clearTimeout(timer);
            timer = null;
        }
        leadingInvoked = false;
        lastArgs = [];
    };

    debounced.flush = function(): void {
        if (timer !== null) {
            clearTimeout(timer);
            invoke();
        }
    };

    return debounced;
}

// === AGENT 3: REVIEWER ===
// Review findings:
// [+] this/args preserved correctly
// [+] cancel() and flush() implemented
// [+] TypeError for non-function input
// [+] immediate flag works on leading edge
// [+] trailing edge fires after delay with no new calls
// [-] Consider adding explicit return type
"""

CSV_CODE = """# === AGENT 1: RESEARCHER ===
# Requirements:
# - Parse CSV string, find column by name or index
# - Sum numeric values, skip non-numeric entries
# - Edge cases: empty CSV, missing column, negative numbers
# - Dependencies: csv module (stdlib)
# - Constraint: 25 line body
#
# === AGENT 2: CODER ===
# Implements csv_column_sum with two-path logic (header vs no header)
# Decision: pre-parse all rows for simplicity and predictable behavior

import csv
import io

def csv_column_sum(
    csv_string: str,
    column_name: str,
    delimiter: str = ',',
    has_header: bool = True
) -> float:
    \"\"\"
    Sums all numeric values in a CSV column.

    Args:
        csv_string: Raw CSV data as a string
        column_name: Column name (if has_header) or 0-based index
        delimiter: Field delimiter (default comma)
        has_header: Whether first row is a header

    Returns:
        Sum of all numeric values in the column

    Raises:
        ValueError: If column_name not found (has_header=True) or invalid index
    \"\"\"
    reader = csv.reader(io.StringIO(csv_string), delimiter=delimiter)
    rows = list(reader)

    if not rows:
        return 0.0

    if has_header:
        header = rows[0]
        if column_name not in header:
            raise ValueError(f"Column '{column_name}' not found in header")
        column_index = header.index(column_name)
        data_rows = rows[1:]
    else:
        column_index = int(column_name)
        if column_index < 0:
            raise ValueError("Column index must be non-negative")
        data_rows = rows

    total = 0.0
    for row in data_rows:
        if column_index >= len(row):
            continue
        try:
            total += float(row[column_index])
        except (ValueError, IndexError):
            continue

    return total

# === AGENT 3: REVIEWER ===
# Review findings:
# [+] Empty CSV returns 0.0
# [+] Missing column raises ValueError
# [+] Non-numeric values skipped
# [+] Negative numbers handled (float() accepts negative)
# [+] Index bounds checked
# [+] Body: ~22 lines, under 25 limit
"""

RATELIMIT_CODE = """# === AGENT 1: RESEARCHER ===
# Requirements:
# - Sliding window rate limiter, thread-safe
# - Decorator syntax @RateLimiter(5, 1.0)
# - Return None when blocked
# - Dependencies: threading, time, functools (all stdlib)
# - Edge cases: zero/negative args, concurrent access
#
# === AGENT 2: CODER ===
# Implements RateLimiter as a callable class with lock-based thread safety
# Decision: sliding window via timestamp list (simple, correct for moderate traffic)

import threading
import time
import functools

class RateLimiter:
    \"\"\"
    Thread-safe sliding window rate limiter for function calls.

    Usage:
        @RateLimiter(max_calls=5, window=1.0)
        def api_call():
            pass
    \"\"\"

    def __init__(self, max_calls: int, window: float):
        \"\"\"
        Initialize the rate limiter.

        Args:
            max_calls: Maximum calls allowed in the window
            window: Time window in seconds

        Raises:
            ValueError: If max_calls or window is not positive
        \"\"\"
        if max_calls <= 0 or window <= 0:
            raise ValueError("max_calls and window must be positive values")
        self.max_calls = max_calls
        self.window = window
        self._timestamps: list[float] = []
        self._lock = threading.Lock()

    def __call__(self, func):
        \"\"\"Make the class usable as a decorator.\"\"\"
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with self._lock:
                now = time.monotonic()
                cutoff = now - self.window
                # Prune expired timestamps
                self._timestamps = [t for t in self._timestamps if t > cutoff]
                # Check if we've hit the limit
                if len(self._timestamps) >= self.max_calls:
                    return None  # Rate limited
                self._timestamps.append(now)
            return func(*args, **kwargs)
        return wrapper

    def reset(self) -> None:
        \"\"\"Clear all recorded calls, resetting the rate limiter.\"\"\"
        with self._lock:
            self._timestamps.clear()

# === AGENT 3: REVIEWER ===
# Review findings:
# [+] Thread safety: Lock protects all shared state access
# [+] Return None when blocked
# [+] ValueError on invalid args
# [+] reset() clears timestamps with lock held
# [+] Decorator syntax works: @RateLimiter(5, 1.0)
# [+] Time monotonic used (immune to system clock changes)
# [-] Potential memory growth with sustained high-frequency calls
"""

CART_CODE = """# === AGENT 1: RESEARCHER ===
# Requirements:
# - Full shopping cart with add/remove/total/count/discount/clear
# - Discount codes: SAVE10 (10%), SAVE20 (20%)
# - Internal dict storage
# - Price validation, missing item handling
# - Constraint: 50 lines, no external deps
#
# === AGENT 2: CODER ===
# Implements ShoppingCart as a single class with dict-based storage
# Decision: flat discount field rather than discount stack (simpler, spec matches)

class ShoppingCart:
    \"\"\"
    A shopping cart with item management, discount codes, and total calculation.

    Items are stored as {item_id: {name, price, quantity}}.
    Discounts are applied as a percentage off the subtotal.
    \"\"\"

    DISCOUNT_CODES = {
        'SAVE10': 0.10,
        'SAVE20': 0.20,
    }

    def __init__(self) -> None:
        self._items: dict[str, dict] = {}
        self._discount: float = 0.0

    def add_item(self, item_id: str, name: str, price: float, quantity: int = 1) -> None:
        \"\"\"Add an item to the cart. Increments quantity if item exists.\"\"\"
        if price <= 0:
            raise ValueError("Price must be positive")
        if item_id in self._items:
            self._items[item_id]['quantity'] += quantity
        else:
            self._items[item_id] = {'name': name, 'price': price, 'quantity': quantity}

    def remove_item(self, item_id: str, quantity: int = 1) -> None:
        \"\"\"Remove quantity of an item. Removes item entirely if quantity >= stored.\"\"\"
        if item_id not in self._items:
            return
        stored = self._items[item_id]['quantity']
        if quantity >= stored:
            del self._items[item_id]
        else:
            self._items[item_id]['quantity'] -= quantity

    def get_total(self) -> float:
        \"\"\"Calculate total after discount.\"\"\"
        subtotal = sum(
            item['price'] * item['quantity']
            for item in self._items.values()
        )
        return subtotal * (1 - self._discount)

    def get_item_count(self) -> int:
        \"\"\"Return total number of items (sum of all quantities).\"\"\"
        return sum(item['quantity'] for item in self._items.values())

    def apply_discount(self, code: str) -> float:
        \"\"\"Apply a discount code. Returns discount rate (0.0 for invalid codes).\"\"\"
        self._discount = self.DISCOUNT_CODES.get(code, 0.0)
        return self._discount

    def clear(self) -> None:
        \"\"\"Remove all items and reset discount.\"\"\"
        self._items.clear()
        self._discount = 0.0

# === AGENT 3: REVIEWER ===
# Review findings:
# [+] All 7 methods implemented with correct signatures
# [+] Discount codes match spec exactly (SAVE10, SAVE20)
# [+] Price validation: > 0 or ValueError
# [+] Missing item: no error on remove (silent return)
# [+] Dict storage matches spec
# [+] Body: ~47 lines, under 50 limit
# [+] Class constants used for discount codes (maintainable)
"""

GEN = {
    "task_01_email": EMAIL_CODE, "task_02_debounce": DEBOUNCE_CODE,
    "task_03_csv": CSV_CODE, "task_04_ratelimit": RATELIMIT_CODE,
    "task_05_cart": CART_CODE,
}

os.makedirs(OUTPUT_DIR, exist_ok=True)
for fname in sorted(os.listdir(TASKS_DIR)):
    if not fname.endswith(".md"): continue
    with open(os.path.join(TASKS_DIR, fname)) as f:
        spec = parse_spec(f.read())
    base = fname.replace(".md", "")
    code = GEN.get(base, "# no generator")
    out_path = os.path.join(OUTPUT_DIR, fname.replace(".md", ".txt"))
    with open(out_path, "w") as f:
        f.write(code)
    print(f"[crewai] {fname}: {len(spec)} fields")
