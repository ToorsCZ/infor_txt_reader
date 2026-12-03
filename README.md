# infor-txt-reader

A standalone, dependency-free library for parsing Infor BOM text files.

## Install

```toml
# pyproject.toml (uv)
dependencies = ["infor-txt-reader"]

[tool.uv.sources]
infor-txt-reader = { git = "https://github.com/ToorsCZ/infor_txt_reader.git" }
```

## Usage

```python
from infor_txt_reader import read

for config in read("path/to/infor_bom.txt"):
    print(config["meta"]["reference_order"])
    width = config.get("Door leaf", {}).get("T06210134")
```

`InforReader().read(path)` still works and is the same call.
One configuration is returned per order/position. Child blocks of an FVE section
inherit its number (`3. FVE section` → `3. Glazing for FVE Radon A`).

## Output example

```json
[
  {
    "meta": {
      "reference_order": "TQ1000514",
      "reference_position": "010",
      "product_configuration_date": "10-06-26"
    },
    "Industrial door (T10 gen. 02)": {"T06090305": "500", "T06090309": "5"},
    "Door leaf": {"T06210134": "3050", "T06091430": "n"},
    "1. Panel section": {"T06800010": "n", "T06110165": "610"},
    "5. Glazing for FVE": {"T66211580": "637", "T66211581": "305"}
  }
]
```

## Test

```sh
uv run --with pytest pytest
```
