"""Maps raw extracted cells to the 23-column schema. Phase B."""
from __future__ import annotations


COLUMNS = (
    "RXNO", "PATIENTNAME", "DRUGNAME", "DAYS", "TOTALRXAMOUNT", "DRGTYPE",
    "BRAND", "DAW", "RXORGIN", "PRESNAME", "STATUS", "DATEF", "REFILLAUTH",
    "DATEO", "PATDOB", "PATSEX", "LOTNO", "PATTYPE", "CLASS", "PRESNPI",
    "PRESLIC", "IS340B", "QUANT",
)


def transform(raw_cells: list[list[str]]) -> list[dict]:
    raise NotImplementedError("Phase B")
