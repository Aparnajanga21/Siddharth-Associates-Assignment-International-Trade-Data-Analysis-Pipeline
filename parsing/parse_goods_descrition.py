"""Parsing utilities for 'Goods Description' column.

This file contains conservative regex-based extractors for:
- Model name and number
- Capacity/spec (e.g., 500ML, 1.5L, 10 INCH)
- Material types (simple keyword lookup)
- Embedded quantity like 'Pack of 50' or 'x50'
- Unit price in USD (patterns like 'USD 1.50', '$1.50/PC')

The functions are vectorized-ready for pandas .apply or .str.extract usage.
"""
import re
from typing import Optional, Dict

MATERIAL_KEYWORDS = [
    'GLASS','BOROSILICATE','OPAL','WOOD','WOODEN','STEEL','SS','PLASTIC','PVC','ALUMINIUM','BRASS'
]

def extract_unit_price_usd(text: str) -> Optional[float]:
    if not isinstance(text, str):
        return None
    t = text.upper()
    # Patterns like USD 1.50, USD1.5/PC, $1.50 PER PC
    patterns = [r'USD\s*([0-9]+(?:\.[0-9]+)?)', r'\$\s*([0-9]+(?:\.[0-9]+)?)', r'([0-9]+(?:\.[0-9]+)?)\s*USD']
    for p in patterns:
        m = re.search(p, t)
        if m:
            try:
                return float(m.group(1))
            except:
                return None
    return None

def extract_capacity(text: str) -> Optional[str]:
    if not isinstance(text, str):
        return None
    t = text.upper()
    # common capacity patterns
    m = re.search(r'([0-9]+(?:\.[0-9]+)?\s*(?:ML|L|LTR|LTRS|CC|CM3|G|GM|KG|INCH|MM|CM))', t)
    if m:
        return m.group(1).strip()
    return None

def extract_model_number(text: str) -> Optional[str]:
    if not isinstance(text, str):
        return None
    t = text.strip()
    # look for patterns like ABC-123, A1234, MODEL XYZ123
    m = re.search(r'(MODEL\s+)?([A-Z0-9][-A-Z0-9]{2,20})', t.upper())
    if m:
        return m.group(2)
    return None

def extract_embedded_quantity(text: str) -> Optional[int]:
    if not isinstance(text, str):
        return None
    t = text.upper()
    # patterns like 'PACK OF 50', 'PKT OF 50', 'X50', 'BOX OF 100'
    m = re.search(r'PACK\s+OF\s+(\d+)|PKT\s+OF\s+(\d+)|BOX\s+OF\s+(\d+)|X(\d{1,4})\b', t)
    if m:
        for g in m.groups():
            if g:
                try:
                    return int(g)
                except:
                    continue
    # fallback: look for 'PCS' with a number before
    m2 = re.search(r'(\d+)\s*(PCS|NOS|PIECES|PC)\b', t)
    if m2:
        try:
            return int(m2.group(1))
        except:
            return None
    return None

def extract_material(text: str) -> Optional[str]:
    if not isinstance(text, str):
        return None
    t = text.upper()
    for kw in MATERIAL_KEYWORDS:
        if kw in t:
            return kw.title()
    return None

def parse_goods_description(text: str) -> Dict[str, Optional[str]]:
    return {
        'model_number': extract_model_number(text),
        'capacity_spec': extract_capacity(text),
        'material_type': extract_material(text),
        'embedded_quantity': extract_embedded_quantity(text),
        'unit_price_usd': extract_unit_price_usd(text)
    }

if __name__ == '__main__':
    samples = [
        'MODEL ABC-123 500ML BOROSILICATE GLASS @ USD 1.5/PC',
        'WOODEN SPOON 10 INCH - PACK OF 50 - USD 0.2/PC',
        'PLASTIC CONTAINER 1.5 LTR $0.85 PER PC'
    ]
    for s in samples:
        print(s, '->', parse_goods_description(s))
