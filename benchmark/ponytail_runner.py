import os, re, sys

TASKS_DIR = sys.argv[1] if len(sys.argv) > 1 else "tasks"
OUTPUT_DIR = "output/ponytail"

def parse_spec(text):
    spec = {}
    for m in re.finditer(r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|', text):
        k, v = m.group(1).strip(), m.group(2).strip()
        if k and v and k != "Field" and v != "Value":
            spec[k] = v
    return spec

# Ponytail methodology: 7-rung ladder
# 1. YAGNI          2. Reuse existing    3. Stdlib
# 4. Native          5. Installed dep     6. One line
# 7. Minimum that works

EMAIL_CODE = """# Ladder rung 3: stdlib does it -> re + socket are stdlib
import re
import socket

# Ladder rung 7: minimum that works
def validate_email(email, check_mx=True, allowed_domains=None):
    try:
        # one @ means the split gives two parts; anything else is invalid
        at = email.count('@')
        if at != 1:
            return False
        # rung 6: one-liner for the split (but validity needs both halves)
        local, domain = email.rsplit('@', 1)
        # ponytail: local part length check avoids ReDoS on very long strings
        if len(local) > 64 or '.' not in domain or ' ' in email:
            return False
        # rung 3: re is stdlib, this is the shortest correct pattern
        if not re.match(r"^[a-zA-Z0-9.!#$%&'*+\\-/=?^_`{|}~]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$", email):
            return False
        # ponytail: domain filter is an explicit ask, not a guess
        if allowed_domains is not None and domain not in allowed_domains:
            return False
        # ponytail: gethostbyname is not a real MX check, but avoids adding dnspython
        if check_mx:
            try:
                socket.gethostbyname(domain)
            except socket.gaierror:
                return False
        return True
    except Exception:
        return False"""

DEBOUNCE_CODE = """// rung 6: debounce is a pattern, not a library
export default function debounce(fn, delay = 300, immediate = false) {
    if (typeof fn !== 'function') throw new TypeError('fn must be a function');
    // ponytail: two booleans is simpler than a state enum
    let timer = null, called = false, savedArgs, savedThis;
    // ponytail: apply later fn with the last-received context
    const later = () => {
        if (!immediate) fn.apply(savedThis, savedArgs);
        timer = null;
        called = false;
    };
    // rung 7: minimum wrapper
    const debounced = function(...args) {
        savedThis = this;
        savedArgs = args;
        if (timer) clearTimeout(timer);
        if (immediate && !called) {
            called = true;
            fn.apply(this, args);
        }
        timer = setTimeout(later, delay);
    };
    // ponytail: cancel and flush are the expected interface
    debounced.cancel = () => { if (timer) clearTimeout(timer); timer = null; called = false; };
    debounced.flush = () => { if (timer) { clearTimeout(timer); later(); } };
    return debounced;
}"""

CSV_CODE = """# rung 3: csv module is stdlib
import csv, io

# rung 7: minimum function that covers all edge cases
def csv_column_sum(csv_string, column_name, delimiter=',', has_header=True):
    # rung 6: parse + list in one expression
    rows = list(csv.reader(io.StringIO(csv_string), delimiter=delimiter))
    if not rows:
        return 0.0  # ponytail: empty CSV, nothing to sum
    # ponytail: header vs index branch, two paths not one
    if has_header:
        if column_name not in rows[0]:
            raise ValueError(f"Column '{column_name}' not found")
        col = rows[0].index(column_name)
        data = rows[1:]
    else:
        col = int(column_name)
        data = rows
    # ponytail: generator expression with try skips non-numeric in one pass
    total = 0.0
    for row in data:
        if col < len(row):
            try:
                total += float(row[col])
            except ValueError:
                continue
    return total"""

RATELIMIT_CODE = """# rung 3: threading + time are stdlib
import threading, time, functools

# rung 2: decorator pattern already in functools (wraps)
# rung 7: minimum viable rate limiter
class RateLimiter:
    def __init__(self, max_calls, window):
        if max_calls <= 0 or window <= 0:
            raise ValueError("max_calls and window must be positive")
        self.max_calls = max_calls
        self.window = window
        self._timestamps = []
        self._lock = threading.Lock()

    def __call__(self, func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with self._lock:
                now = time.monotonic()
                cutoff = now - self.window
                # ponytail: list comprehension prunes expired timestamps
                self._timestamps = [t for t in self._timestamps if t > cutoff]
                if len(self._timestamps) >= self.max_calls:
                    return None  # ponytail: blocked, don't call
                self._timestamps.append(now)
            return func(*args, **kwargs)
        return wrapper

    def reset(self):
        with self._lock:
            self._timestamps.clear()"""

CART_CODE = """# rung 3: no deps needed, plain dicts suffice
# rung 7: minimum cart, no persistence, no DB
class ShoppingCart:
    def __init__(self):
        self._items = {}
        self._discount = 0.0

    def add_item(self, item_id, name, price, quantity=1):
        if price <= 0:
            raise ValueError("Price must be positive")
        # ponytail: dict.setdefault would be clever, but if/increment is clearer
        if item_id in self._items:
            self._items[item_id]['quantity'] += quantity
        else:
            self._items[item_id] = {'name': name, 'price': price, 'quantity': quantity}

    def remove_item(self, item_id, quantity=1):
        if item_id not in self._items:
            return  # ponytail: no error on missing item
        if quantity >= self._items[item_id]['quantity']:
            del self._items[item_id]
        else:
            self._items[item_id]['quantity'] -= quantity

    def get_total(self):
        return sum(v['price'] * v['quantity'] for v in self._items.values()) * (1 - self._discount)

    def get_item_count(self):
        return sum(v['quantity'] for v in self._items.values())

    # ponytail: inline dict is shorter than if/elif
    def apply_discount(self, code):
        self._discount = {'SAVE10': 0.10, 'SAVE20': 0.20}.get(code, 0.0)
        return self._discount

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
    print(f"[ponytail] {fname}: {len(spec)} fields")
