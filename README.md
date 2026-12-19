# AI Document Intelligence Dataset v1.0

A synthetic bilingual dataset for the AI Document Intelligence MVP.

## Package contents

- `dataset/metadata/sample_inventory.csv` — exact 60-row inventory supplied for the project.
- `dataset/source_documents/` — 60 PDF/PNG source documents.
- `dataset/ground_truth/` — 60 paired JSON Ground Truth annotations.
- `docs/ground_truth_schema.md` — field schema and normalization rules.
- `docs/dataset_specification.md` — composition, splits, formats, and limitations.
- `docs/evaluation_plan.md` — metrics, test protocol, and completed acceptance checklist.
- `reports/dataset_validation_report.json` — automated validation results.
- `reports/fa_all_samples_contact_sheet.jpg`, `reports/en_all_samples_contact_sheet.jpg` — visual review sheets covering all 60 documents.
- `generate_and_validate.py` — reproducible generation and validation script.

## Dataset summary

- 60 documents: 20 purchase invoices, 20 sales invoices, 20 receipts.
- 30 Persian and 30 English documents.
- 18 selectable text PDFs, 18 image-only scanned PDFs, 24 PNG images.
- 36 TRAIN, 12 VALIDATION, 12 TEST; template-family-disjoint splits.
- Five template families per document type, four samples per family.

## QA result

The Persian RTL rendering issue found in the initial package has been corrected. All 60 source artifacts were regenerated from their paired Ground Truth transcriptions. Automated validation checks 60 file pairs, 414 evidence spans, schema/metadata linkage, applicable fields, date formats, null/evidence rules, image/PDF integrity, and invoice arithmetic. The current report records PASS with no structural or evidence failures. Persian and English contact sheets cover all samples; one full-resolution Persian text PDF was also inspected.

## Important evaluation distinction

Task 02 is complete as a dataset, Ground Truth, and evaluation-plan deliverable. OCR/model performance has not yet been benchmarked. CER/WER, classification, field extraction, evidence-grounding, and RAG metrics are measured only after the relevant pipeline is implemented. The 12-document TEST split must remain untouched during development and is only an early prototype signal.

## Rebuild

Run from this directory:

```bash
python generate_and_validate.py
```

The generator uses the existing inventory and paired Ground Truth records. It recreates source documents and refreshes the validation report and contact sheets.
