# -*- coding: utf-8 -*-
"""
toon_encoder.py — Python TOON (Token-Oriented Object Notation) Encoder
Ported from the TypeScript reference implementation at toon-format/toon.

TOON achieves ~40% fewer tokens than JSON while maintaining the same
accuracy for LLM comprehension (76.4% vs 75.0% on benchmarks).

Usage:
    from toon_encoder import toon_encode
    data = {"name": "Alice", "scores": [95, 87, 92]}
    print(toon_encode(data))
    # name: Alice
    # scores[3]: 95,87,92
"""
import re

# Characters that require quoting in values
_NEEDS_QUOTE_RE = re.compile(r'[,\n\r\t"\\:\[\]\{\}]')
# Valid unquoted key pattern (identifier-like)
_VALID_KEY_RE = re.compile(r'^[a-zA-Z_$][a-zA-Z0-9_$.\-]*$')

INDENT_SIZE = 2


def _is_primitive(value):
    """Check if a value is a JSON primitive (str, int, float, bool, None)."""
    return value is None or isinstance(value, (str, int, float, bool))


def _encode_primitive(value, delimiter=","):
    """Encode a single primitive value to TOON string representation."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    # String — check if safe unquoted
    s = str(value)
    if s == "":
        return '""'
    if _needs_quoting(s, delimiter):
        return f'"{_escape_string(s)}"'
    return s


def _needs_quoting(s, delimiter=","):
    """Check if a string value needs quoting."""
    if s == "":
        return True
    if s in ("true", "false", "null"):
        return True  # Ambiguous with literals
    if delimiter in s:
        return True
    if _NEEDS_QUOTE_RE.search(s):
        return True
    # Check if it looks like a number
    try:
        float(s)
        return True  # Numeric strings need quoting
    except ValueError:
        pass
    return False


def _escape_string(s):
    """Escape special characters in a string."""
    s = s.replace("\\", "\\\\")
    s = s.replace('"', '\\"')
    s = s.replace("\n", "\\n")
    s = s.replace("\r", "\\r")
    s = s.replace("\t", "\\t")
    return s


def _encode_key(key):
    """Encode an object key, quoting if necessary."""
    if _VALID_KEY_RE.match(key) and key not in ("true", "false", "null"):
        return key
    return f'"{_escape_string(key)}"'


def _indent(depth):
    """Return indentation string for a given depth."""
    return " " * (INDENT_SIZE * depth)


def _is_array_of_primitives(arr):
    """Check if all elements of an array are primitives."""
    return all(_is_primitive(item) for item in arr)


def _is_array_of_objects(arr):
    """Check if all elements are dicts (objects)."""
    return all(isinstance(item, dict) for item in arr)


def _extract_tabular_header(rows):
    """
    Check if an array of objects is 'tabular' (uniform keys, all primitive values).
    Returns the list of field names if tabular, None otherwise.
    """
    if not rows:
        return None
    first_keys = list(rows[0].keys())
    if not first_keys:
        return None
    for row in rows:
        row_keys = list(row.keys())
        if len(row_keys) != len(first_keys):
            return None
        for k in first_keys:
            if k not in row:
                return None
            if not _is_primitive(row[k]):
                return None
    return first_keys


# ── Main encoder ──────────────────────────────────────────────────────────────

def toon_encode(data, delimiter=","):
    """
    Encode a Python object (dict, list, or primitive) to TOON format.
    
    Args:
        data: The Python object to encode (dict, list, str, int, float, bool, None)
        delimiter: Field delimiter for tabular rows (default: comma)
    
    Returns:
        A string in TOON format.
    """
    lines = list(_encode_value(data, depth=0, delimiter=delimiter))
    return "\n".join(lines)


def _encode_value(value, depth, delimiter=",", key=None):
    """Generate TOON lines for any JSON-compatible value."""
    if _is_primitive(value):
        encoded = _encode_primitive(value, delimiter)
        if key is not None:
            yield f"{_indent(depth)}{_encode_key(key)}: {encoded}"
        else:
            yield f"{_indent(depth)}{encoded}"
        return

    if isinstance(value, list):
        yield from _encode_array(value, depth, delimiter, key)
        return

    if isinstance(value, dict):
        if key is not None:
            if not value:  # Empty object
                yield f"{_indent(depth)}{_encode_key(key)}:"
            else:
                yield f"{_indent(depth)}{_encode_key(key)}:"
                yield from _encode_object(value, depth + 1, delimiter)
        else:
            yield from _encode_object(value, depth, delimiter)
        return


def _encode_object(obj, depth, delimiter=","):
    """Generate TOON lines for a dict/object."""
    for k, v in obj.items():
        yield from _encode_value(v, depth, delimiter, key=k)


def _encode_array(arr, depth, delimiter=",", key=None):
    """Generate TOON lines for a list/array."""
    prefix = _encode_key(key) if key else ""

    # Empty array
    if len(arr) == 0:
        line = f"{prefix}: []" if key else "[]"
        yield f"{_indent(depth)}{line}"
        return

    # Array of primitives → inline
    if _is_array_of_primitives(arr):
        joined = delimiter.join(_encode_primitive(v, delimiter) for v in arr)
        header = f"{prefix}[{len(arr)}]: {joined}" if key else f"[{len(arr)}]: {joined}"
        yield f"{_indent(depth)}{header}"
        return

    # Array of objects → try tabular
    if _is_array_of_objects(arr):
        fields = _extract_tabular_header(arr)
        if fields:
            # Tabular format: header with field names, then rows
            fields_str = delimiter.join(_encode_key(f) for f in fields)
            header = f"{prefix}[{len(arr)}]{{{fields_str}}}:" if key else f"[{len(arr)}]{{{fields_str}}}:"
            yield f"{_indent(depth)}{header}"
            for row in arr:
                values = [_encode_primitive(row[f], delimiter) for f in fields]
                yield f"{_indent(depth + 1)}{delimiter.join(values)}"
            return

    # Mixed array or array of non-uniform objects → expanded list format
    header = f"{prefix}[{len(arr)}]:" if key else f"[{len(arr)}]:"
    yield f"{_indent(depth)}{header}"
    for item in arr:
        if _is_primitive(item):
            yield f"{_indent(depth + 1)}- {_encode_primitive(item, delimiter)}"
        elif isinstance(item, dict):
            # First key-value on the `- ` line, rest indented
            entries = list(item.items())
            if entries:
                first_k, first_v = entries[0]
                if _is_primitive(first_v):
                    yield f"{_indent(depth + 1)}- {_encode_key(first_k)}: {_encode_primitive(first_v, delimiter)}"
                else:
                    yield f"{_indent(depth + 1)}- {_encode_key(first_k)}:"
                    yield from _encode_value(first_v, depth + 3, delimiter)
                for k, v in entries[1:]:
                    yield from _encode_value(v, depth + 2, delimiter, key=k)
            else:
                yield f"{_indent(depth + 1)}-"
        elif isinstance(item, list):
            yield from _encode_array(item, depth + 1, delimiter)


# ── Convenience: encode structured data for LLM prompts ──────────────────────

def toon_encode_for_prompt(data, label=None):
    """
    Encode data in TOON format wrapped in a ```toon code block for LLM prompts.
    
    Args:
        data: Python object to encode
        label: Optional label/description above the block
    
    Returns:
        A string with the TOON-encoded data in a code block.
    """
    encoded = toon_encode(data)
    parts = []
    if label:
        parts.append(f"{label}:")
    parts.append(f"```toon\n{encoded}\n```")
    return "\n".join(parts)
