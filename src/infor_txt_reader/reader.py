import re

DATE_RE = re.compile(r"Date\s*:\s*([^\[]+)")
# TQ1000554-010/T-DLF/INDY/213408 -> order, position, variant
ITEM_RE = re.compile(r"Manufactured Item\s*:\s*([A-Z0-9]+)-(\d+)(?:.*/(\d+))?")
# TQ1000554T10LN/213408 -> prefix, variant (position comes from an earlier item)
VARIANT_ITEM_RE = re.compile(r"Manufactured Item\s*:\s*([A-Z0-9]+)/(\d+)")
BLOCK_START_RE = re.compile(r"\|\s*Prod\. Var\. Options for Item", re.IGNORECASE)
NAME_LINE_RE = re.compile(r"\|\s*(.*?)\s+Option Set", re.IGNORECASE)
SECTION_NAME_RE = re.compile(r"^\d+\..*section", re.IGNORECASE)
# | Code | Description | Value | ...
FEATURE_RE = re.compile(r"\|\s*([A-Z0-9]+)\s*\|[^|]+\|\s*([^|]+)\|")


def read(file_path: str) -> list[dict]:
    """
    Parses an Infor BOM text file into one configuration per order/position.

    Each configuration is a dictionary with a 'meta' key and multiple
    section keys containing characteristic codes and values.
    """
    # (order, position) -> config, in order of appearance
    configs: dict[tuple[str, str], dict] = {}
    variant_to_pos: dict[str, str] = {}
    config: dict | None = None
    header = parent = None
    expecting_name = False
    date = None

    with open(file_path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            if "Date" in line and "Page" in line and (m := DATE_RE.search(line)):
                date = m.group(1).strip()
                if config:
                    config["meta"]["product_configuration_date"] = date

            if "Manufactured Item" in line:
                key = None
                if m := ITEM_RE.search(line):
                    order, pos, variant = m.groups()
                    if variant:
                        variant_to_pos[variant] = pos
                    key = (order, pos)
                elif (m := VARIANT_ITEM_RE.search(line)) and m[2] in variant_to_pos:
                    # ponytail: order number assumed to be the first 9 chars of the prefix
                    key = (m[1][:9], variant_to_pos[m[2]])

                config = None
                if key:
                    config = configs.setdefault(key, {"meta": {}})
                    meta = config["meta"]
                    meta["reference_order"], meta["reference_position"] = key
                    if date:
                        meta.setdefault("product_configuration_date", date)
                header = parent = None
                expecting_name = False

            if not config:
                continue

            if BLOCK_START_RE.search(line):
                expecting_name = True
                continue

            if expecting_name:
                expecting_name = False
                if m := NAME_LINE_RE.search(line):
                    name = m[1].strip()
                    # Parent ("3. FVE section"); FVE children inherit its number
                    if SECTION_NAME_RE.search(name):
                        parent = header = name
                    elif parent and "FVE" in parent:
                        header = f"{parent.split('.')[0]}. {name}"
                    else:
                        header = name
                    config.setdefault(header, {})
                continue

            if header and line.startswith("|") and (m := FEATURE_RE.search(line)):
                config[header][m[1]] = m[2].strip()

    return list(configs.values())


class InforReader:
    """Backwards-compatible wrapper: InforReader().read(path) == read(path)."""

    read = staticmethod(read)
