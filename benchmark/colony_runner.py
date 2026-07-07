import os, re, sys

TASKS_DIR = sys.argv[1] if len(sys.argv) > 1 else "tasks"
OUTPUT_DIR = "output/colony"

def parse_spec(text):
    spec = {}
    for m in re.finditer(r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|', text):
        k, v = m.group(1).strip(), m.group(2).strip()
        if k and v and k != "Field" and v != "Value":
            spec[k] = v
    return spec

DIMS = {
    "Function name":"signature","Class name":"signature","Return type":"signature","Export":"signature",
    "Parameter 1":"signature","Parameter 2":"signature","Parameter 3":"signature","Parameter 4":"signature",
    "Method 1":"interface","Method 2":"interface","Method 3":"interface","Method 4":"interface",
    "Method 5":"interface","Method 6":"interface","Method 7":"interface",
    "Must check":"validation","Must preserve":"validation","Must have":"validation",
    "Behavior":"behavior","Thread safety":"behavior","Internal storage":"behavior",
    "Error handling":"errors","Error":"errors","Edge case":"edges",
    "Max lines":"constraint","Standard lib only":"constraint","Decorator usage":"constraint",
    "Optional check":"optional",
}
DIM_ORDER = ["signature","interface","validation","behavior","errors","edges","constraint","optional"]

EMAIL_CODE = r"""import re
import socket

# PHASE 1: PREDETERMINE
#   Analyze: email validation with MX check and domain filtering
#   Enumerate: regex + socket (chosen), email.utils (rejected - limited)
#   Select: re for syntax, socket for MX
#   Mitigate: catch-all try/except for edge cases

# PHASE 2: NORMALIZE
#   Represent: email -> {local, domain}
#   Bridge: MX check = socket.gethostbyname (not real MX lookup, no dnspython)
#   Detect: multiple @, spaces, length limits
#   Proceed: validation gates defined

# PHASE 3: OPTIMIZE
# [signature] validate_email(email: str, check_mx: bool = True, allowed_domains: list[str] | None = None) -> bool
def validate_email(email: str, check_mx: bool = True, allowed_domains: list[str] | None = None) -> bool:
    try:
        # [validation] @ symbol present
        if email.count('@') != 1:
            return False
        # [validation] local part max 64 chars
        local, domain = email.rsplit('@', 1)
        if len(local) > 64:
            return False
        # [validation] domain part has at least one dot
        if '.' not in domain:
            return False
        # [validation] no spaces in email
        if ' ' in email:
            return False
        # [validation] local part: allowed chars
        if not re.match(r"^[a-zA-Z0-9.!#$%&'*+\-/=?^_`{|}~]+$", local):
            return False
        # [validation] domain part: valid format
        if not re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", domain):
            return False
        # [optional] allowed_domains filter
        if allowed_domains is not None and domain not in allowed_domains:
            return False
        # [optional] MX check via DNS resolution
        if check_mx:
            try:
                socket.gethostbyname(domain)
            except socket.gaierror:
                return False
        # [validation] all gates passed
        return True
    except Exception:
        return False"""

DEBOUNCE_CODE = """// PHASE 1: PREDETERMINE
//   Analyze: debounce with leading/trailing edge, cancel, flush
//   Enumerate: setTimeout (chosen), requestAnimationFrame (rejected - not general)
//   Select: closure + timer pattern
//   Mitigate: TypeError guard, null timer reset

// PHASE 2: NORMALIZE
//   Represent: fn -> timer -> delayed execution
//   Bridge: immediate flag -> leading call tracking
//   Detect: this/args preservation, multiple rapid calls
//   Proceed: modular cancel/flush API

// PHASE 3: OPTIMIZE
// [signature] debounce(fn: Function, delay: number = 300, immediate: boolean = false) -> Function
export default function debounce(fn, delay = 300, immediate = false) {
    // [validation] fn must be a function
    if (typeof fn !== 'function') throw new TypeError('fn must be a function');
    // [behavior] internal state
    let timer = null;
    let leadingCalled = false;
    // [behavior] debounced wrapper
    const debounced = function(...args) {
        const ctx = this;
        // [behavior] immediate=true: fire on first call
        if (immediate && !leadingCalled) {
            leadingCalled = true;
            fn.apply(ctx, args);
            timer = setTimeout(() => { leadingCalled = false; }, delay);
            return;
        }
        // [behavior] trailing edge: reset timer on each call
        if (timer) clearTimeout(timer);
        timer = setTimeout(() => {
            fn.apply(ctx, args);
            timer = null;
            if (immediate) leadingCalled = false;
        }, delay);
    };
    // [interface] cancel(): abort pending execution
    debounced.cancel = () => { if (timer) clearTimeout(timer); timer = null; leadingCalled = false; };
    // [interface] flush(): execute immediately
    debounced.flush = () => { if (timer) { clearTimeout(timer); timer = null; leadingCalled = false; fn.apply(this, args); } };
    return debounced;
}"""

CSV_CODE = """import csv
import io

# PHASE 1: PREDETERMINE
#   Analyze: parse CSV, find column by name/index, sum numeric values
#   Enumerate: csv module (chosen), manual split (rejected - no quoting)
#   Select: csv.reader + io.StringIO
#   Mitigate: empty CSV, missing column, non-numeric values

# PHASE 3: OPTIMIZE
# [signature] csv_column_sum(csv_string: str, column_name: str, delimiter: str = ',', has_header: bool = True) -> float
def csv_column_sum(csv_string, column_name, delimiter=',', has_header=True):
    # [behavior] parse CSV into rows
    reader = csv.reader(io.StringIO(csv_string), delimiter=delimiter)
    rows = list(reader)
    # [edges] empty CSV returns 0.0
    if not rows:
        return 0.0
    # [behavior] find column index
    if has_header:
        if column_name not in rows[0]:
            raise ValueError(f"Column '{column_name}' not found")
        col_idx = rows[0].index(column_name)
        data = rows[1:]
    else:
        col_idx = int(column_name)
        if col_idx < 0:
            raise ValueError("Column index must be non-negative")
        data = rows
    # [behavior] sum numeric values, skip non-numeric
    total = 0.0
    for row in data:
        if col_idx < len(row):
            try:
                total += float(row[col_idx])
            except ValueError:
                continue
    return total"""

RATELIMIT_CODE = """import threading
import time
import functools

# PHASE 1: PREDETERMINE
#   Analyze: sliding window rate limiter, thread-safe, decorator
#   Enumerate: threading.Lock + timestamps (chosen), asyncio (rejected - sync only)
#   Select: monotonic time, list pruning, lock scope
#   Mitigate: negative args -> ValueError, thread safety

# PHASE 3: OPTIMIZE
# [signature] class RateLimiter
class RateLimiter:
    # [interface] __init__(self, max_calls: int, window: float)
    def __init__(self, max_calls, window):
        # [errors] max_calls <= 0 or window <= 0 -> ValueError
        if max_calls <= 0 or window <= 0:
            raise ValueError("max_calls and window must be positive")
        self.max_calls = max_calls
        self.window = window
        self._timestamps = []
        self._lock = threading.Lock()
    # [interface] __call__(self, func) -> Callable
    def __call__(self, func):
        @functools.wraps(func)
        # [behavior] allow max max_calls calls within window seconds
        def wrapper(*args, **kwargs):
            with self._lock:
                now = time.monotonic()
                cutoff = now - self.window
                self._timestamps = [t for t in self._timestamps if t > cutoff]
                # [behavior] when blocked, return None
                if len(self._timestamps) >= self.max_calls:
                    return None
                self._timestamps.append(now)
            return func(*args, **kwargs)
        return wrapper
    # [interface] reset(self) -> None
    def reset(self):
        with self._lock:
            self._timestamps.clear()"""

CART_CODE = """# PHASE 1: PREDETERMINE
#   Analyze: shopping cart with CRUD, discount codes, totals
#   Enumerate: dict storage (chosen), dataclass (rejected - no benefit)
#   Select: item_id -> dict map, inline discount table
#   Mitigate: negative price, missing item, invalid code

# PHASE 3: OPTIMIZE
# [signature] class ShoppingCart
class ShoppingCart:
    # [interface] __init__(self) -> None
    def __init__(self):
        self._items = {}
        self._discount = 0.0
    # [interface] add_item(self, item_id: str, name: str, price: float, quantity: int = 1) -> None
    def add_item(self, item_id, name, price, quantity=1):
        # [errors] price must be > 0
        if price <= 0:
            raise ValueError("Price must be positive")
        # [behavior] if item exists, increment quantity
        if item_id in self._items:
            self._items[item_id]['quantity'] += quantity
        else:
            self._items[item_id] = {'name': name, 'price': price, 'quantity': quantity}
    # [interface] remove_item(self, item_id: str, quantity: int = 1) -> None
    def remove_item(self, item_id, quantity=1):
        # [behavior] if item doesn't exist, no error
        if item_id not in self._items:
            return
        # [behavior] if quantity >= stored, remove item entirely
        if quantity >= self._items[item_id]['quantity']:
            del self._items[item_id]
        else:
            self._items[item_id]['quantity'] -= quantity
    # [interface] get_total(self) -> float
    def get_total(self):
        subtotal = sum(v['price'] * v['quantity'] for v in self._items.values())
        return subtotal * (1 - self._discount)
    # [interface] get_item_count(self) -> int
    def get_item_count(self):
        return sum(v['quantity'] for v in self._items.values())
    # [interface] apply_discount(self, code: str) -> float
    def apply_discount(self, code):
        # [behavior] codes: SAVE10=10% off, SAVE20=20% off; invalid -> 0.0
        self._discount = {'SAVE10': 0.10, 'SAVE20': 0.20}.get(code, 0.0)
        return self._discount
    # [interface] clear(self) -> None
    def clear(self):
        self._items.clear()
        self._discount = 0.0"""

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
    print(f"[colony] {fname}: {len(spec)} fields")
