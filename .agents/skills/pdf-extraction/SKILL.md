---
name: pdf-extraction
description: 'Extract prescription tables from PDFs using PyMuPDF. Use when: implementing table extraction, debugging PDF parsing, handling format variability, working with extractor.py, normalizer.py, or transformer.py.'
---

# PDF Extraction

Extract structured data from pharmacy PDF attachments using PyMuPDF (`fitz`).

## When to Use
- Implementing or debugging table extraction
- Handling PDF format variability (fallback strategies)
- Normalizing extracted cell data
- Mapping cells to the 23-column schema

## Key Modules
- `pdf/extractor.py` — PyMuPDF `page.find_tables()`
- `pdf/normalizer.py` — Data cleaning (replaces 50+ df.replace hacks)
- `pdf/transformer.py` — Maps cells → schema

## Procedures

**Extract tables from PDF:**
1. Use `fitz.open()` to load PDF
2. Call `page.find_tables(strategy='lines_strict')`
3. If no tables: retry with `strategy='text'`
4. Return cell objects with coordinates

**Normalize extracted data:**
1. Handle whitespace, special chars, numeric conversions
2. Apply domain-specific replacements (brand names, abbreviations)
3. Validate against schema constraints

**Transform to schema:**
1. Map cell coordinates → 23 column names
2. Handle missing/extra columns gracefully
3. Output DataFrame ready for `db_writer.py`

## Risk Mitigation
- **High**: PDF format variability → implement strategy fallback
- Test against real prescription PDFs before Phase B completion
