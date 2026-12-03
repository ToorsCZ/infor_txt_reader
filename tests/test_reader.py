from infor_txt_reader import InforReader, read

SAMPLE = """\
Date   : 08-07-26 [12:26, Eur]        Bill of Material        Page      :    1
Manufactured Item     : TQ1000554-010/T-DLF/INDY/111111     Manufactured
| Prod. Var. Options for Item :          T-DLF          Product Variant:     111111 |
|                               Door leaf               Option Set     :   2      |
| Product Feature  | Description                    |  Option           | Description |
| T06000020        | Width of opening [mm]          |             3800  |             |
| T06113050        | Type 15th section              |                n  |             |
| Prod. Var. Options for Item :          T-FVE          Product Variant:     111111 |
|                               3. FVE section          Option Set     :   5      |
| T06110165        | Height                         |              610  |             |
| Prod. Var. Options for Item :          T-GLR          Product Variant:     111111 |
|                               Glazing for FVE Radon A Option Set     :   6      |
| T66211580        | Width FVE                      |              637  |             |
Manufactured Item     : TQ1000554-020/T-TRC/INDY/222222     Manufactured
| Prod. Var. Options for Item :          T-TRC          Product Variant:     222222 |
|                               Track system            Option Set     :  15      |
| T06210134        | Track height                   |             3050  |             |
Manufactured Item     : TQ1000554T10-DOOR/111111            Manufactured
| Prod. Var. Options for Item :          T10-DPL        Product Variant:     111111 |
|                               Ignored block           Option Set     :   1      |
| T00000001        | Ignored                        |                x  |             |
Manufactured Item     : TQ1000554T10LN/111111               Manufactured
| T00000002        | Before any block: must not land in Track system    |  y  |  |
| Prod. Var. Options for Item :          T10G01         Product Variant:     111111 |
|                               Industrial door (T10 gen. 02)   Option Set  :  0  |
| T06090309        | Amount of sections             |                5  |             |
"""


def test_read(tmp_path):
    path = tmp_path / "bom.txt"
    path.write_text(SAMPLE)
    result = read(path)
    assert InforReader().read(path) == result  # backwards-compatible API

    date = {"product_configuration_date": "08-07-26"}
    assert result == [
        {
            "meta": {
                "reference_order": "TQ1000554",
                "reference_position": "010",
                **date,
            },
            "Door leaf": {"T06000020": "3800", "T06113050": "n"},
            "3. FVE section": {"T06110165": "610"},
            "3. Glazing for FVE Radon A": {"T66211580": "637"},
            "Industrial door (T10 gen. 02)": {"T06090309": "5"},
        },
        {
            "meta": {
                "reference_order": "TQ1000554",
                "reference_position": "020",
                **date,
            },
            "Track system": {"T06210134": "3050"},
        },
    ], result
