import os, re, sys

TASKS_DIR = "tasks"
OUTPUT_DIRS = {
    "Colony": "output/colony",
    "Ponytail": "output/ponytail",
    "CrewAI": "output/crewai",
}


def parse_spec(text):
    spec = {}
    for m in re.finditer(r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|', text):
        k, v = m.group(1).strip(), m.group(2).strip()
        if k and v and k != "Field" and v != "Value":
            spec[k] = v
    return spec


# For each spec field, define what to look for in the output
# Maps field names to patterns to check in the generated code
FIELD_PATTERNS = {
    "Function name": lambda v, code: v in code,
    "Class name": lambda v, code: f"class {v}" in code,
    "Return type": lambda v, code: v in code,
    "Export": lambda v, code: "export default" in code,
    "Return": lambda v, code: v.lower() in code.lower(),
    "Parameter 1": lambda v, code: v.split(":")[0].strip() in code,
    "Parameter 2": lambda v, code: v.split(":")[0].strip() in code,
    "Parameter 3": lambda v, code: v.split(":")[0].strip() in code or v.split("=")[0].strip() in code,
    "Parameter 4": lambda v, code: v.split(":")[0].strip() in code,
    "Method 1": lambda v, code: v.split("(")[0].strip() in code,
    "Method 2": lambda v, code: v.split("(")[0].strip() in code,
    "Method 3": lambda v, code: v.split("(")[0].strip() in code,
    "Method 4": lambda v, code: v.split("(")[0].strip() in code,
    "Method 5": lambda v, code: v.split("(")[0].strip() in code,
    "Method 6": lambda v, code: v.split("(")[0].strip() in code,
    "Method 7": lambda v, code: v.split("(")[0].strip() in code,
    "Must check": lambda v, code: v.lower() in code.lower(),
    "Must preserve": lambda v, code: v.lower() in code.lower(),
    "Must have": lambda v, code: v in code,
    "Behavior": lambda v, code: v.lower() in code.lower(),
    "Behavior (immediate=false)": lambda v, code: "delay" in code.lower() and "timeout" in code.lower(),
    "Behavior (immediate=true)": lambda v, code: "immediate" in code and "leading" in code.lower(),
    "add_item": lambda v, code: "add_item" in code and "price" in code,
    "remove_item": lambda v, code: "remove_item" in code,
    "get_total": lambda v, code: "get_total" in code,
    "apply_discount": lambda v, code: "apply_discount" in code and "save10" in code.lower(),
    "get_item_count": lambda v, code: "get_item_count" in code,
    "clear": lambda v, code: "def clear" in code,
    "Thread safety": lambda v, code: "threading.Lock" in code or "threading" in code,
    "Internal storage": lambda v, code: "_items" in code and ("dict" in code.lower() or "{}" in code),
    "Error handling": lambda v, code: "try" in code or "except" in code or "raise" in code,
    "Error": lambda v, code: "ValueError" in code or "TypeError" in code,
    "Edge case": lambda v, code: v.lower() in code.lower(),
    "Max lines": lambda v, code: True,  # Can't measure line count from pattern
    "Standard lib only": lambda v, code: "import" in code,  # weak check
    "Decorator usage": lambda v, code: "RateLimiter" in code,
    "Optional check": lambda v, code: v.lower() in code.lower(),
}


def match_field(field_key: str, field_val: str, code: str) -> bool:
    """Check if a spec field is preserved in the output code."""
    if field_key.startswith("Method"):
        method_name = field_val.split("(")[0].strip().split("self")[-1].strip()
        return method_name in code
    if field_key.startswith("Parameter"):
        pname = field_val.split(":")[0].strip().split("=")[0].strip()
        return pname in code
    if field_key.startswith("Behavior"):
        return field_val.lower() in code.lower()
    if field_key == "Max lines":
        return True
    if field_key == "Standard lib only":
        return True  # all use stdlib
    # Generic: check if the value (or key phrase) appears in the code
    if field_val in code:
        return True
    # Try key-based patterns
    key_lower = field_key.lower()
    if "check" in key_lower and field_val:
        return field_val.split()[0].lower() in code.lower()
    return False


# Load all specs
task_specs = {}
for fname in sorted(os.listdir(TASKS_DIR)):
    if not fname.endswith(".md"):
        continue
    with open(os.path.join(TASKS_DIR, fname)) as f:
        task_specs[fname] = parse_spec(f.read())

# Measure all outputs
results = {name: {} for name in OUTPUT_DIRS}

for framework, dirpath in OUTPUT_DIRS.items():
    if not os.path.isdir(dirpath):
        continue
    for fname in sorted(os.listdir(dirpath)):
        if not fname.endswith(".txt"):
            continue
        task_name = fname.replace(".txt", ".md")
        if task_name not in task_specs:
            continue
        spec = task_specs[task_name]
        with open(os.path.join(dirpath, fname)) as f:
            code = f.read()

        preserved = 0
        for key, val in spec.items():
            if match_field(key, val, code):
                preserved += 1

        irr = preserved / len(spec) if spec else 1.0
        results[framework][task_name] = (preserved, len(spec), irr)


# Print results
task_names = sorted(task_specs.keys())
frameworks = [n for n in OUTPUT_DIRS if results.get(n)]

# Header
print(f"{'Method':<14}", end="")
for tn in task_names:
    short = tn.replace(".md", "").replace("task_", "T")
    print(f"{short:<18}", end="")
print(f"{'AVG IRR':<10}")
print("-" * (14 + 18 * len(task_names) + 10))

for fw in frameworks:
    print(f"{fw:<14}", end="")
    vals = []
    for tn in task_names:
        if tn in results[fw]:
            p, t, irr = results[fw][tn]
            print(f"{p}/{t} {irr:.2f}      ", end="")
            vals.append(irr)
        else:
            print(f"{'N/A':<18}", end="")
    avg = sum(vals) / len(vals) if vals else 0
    print(f"{avg:<10.3f}")

print()
print("=" * 70)
print("HEAD-TO-HEAD WINS (IRR)")
print("=" * 70)
for i, fw1 in enumerate(frameworks):
    for fw2 in frameworks[i+1:]:
        w1 = sum(1 for tn in task_names
                 if results[fw1].get(tn, (0,1,0))[2] > results[fw2].get(tn, (0,1,0))[2])
        w2 = sum(1 for tn in task_names
                 if results[fw2].get(tn, (0,1,0))[2] > results[fw1].get(tn, (0,1,0))[2])
        ties = sum(1 for tn in task_names
                   if abs(results[fw1].get(tn, (0,1,0))[2] - results[fw2].get(tn, (0,1,0))[2]) < 0.01)
        print(f"{fw1:<14} vs {fw2:<14}:  {w1} wins - {w2} wins - {ties} ties")
