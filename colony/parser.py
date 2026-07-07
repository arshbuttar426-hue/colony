import re


def parse_spec(text: str) -> dict:
    spec = {}
    for m in re.finditer(r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|', text):
        k, v = m.group(1).strip(), m.group(2).strip()
        if k and v and k != "Field" and v != "Value":
            spec[k] = v
    return spec


def read_spec(path: str) -> dict:
    with open(path) as f:
        return parse_spec(f.read())
