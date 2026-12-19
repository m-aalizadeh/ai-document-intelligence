# Dataset Specification — v1.0

## Scope

A synthetic bilingual dataset for an MVP document-intelligence workflow covering purchase invoices, sales invoices, and receipts. All entities and transactions are fictional; no real customer, supplier, or financial records are included.

## Inventory and composition

- 60 samples total: 20 per document type.
- Language: 30 Persian (`fa`) and 30 English (`en`); each document type has 10 of each.
- Format: 18 text PDFs, 18 scanned PDFs, and 24 PNG images.
- Split: 36 TRAIN, 12 VALIDATION, 12 TEST.
- Template families: five per document type, four samples per family. Template families are split-disjoint: families 01–03 TRAIN, 04 VALIDATION, 05 TEST.
- Variation: Jalali/Gregorian dates, Persian/Arabic/Latin/mixed digits, and clean/blurred/rotated/low-resolution/noisy image quality where applicable.

## Directory layout

- `dataset/metadata/sample_inventory.csv`: authoritative 60-row inventory.
- `dataset/source_documents/`: original synthetic PDF/PNG samples.
- `dataset/ground_truth/`: one paired JSON annotation per sample.
- `docs/`: dataset and Ground Truth specifications, evaluation protocol.
- `reports/`: automated validation, visual QA contact sheets, and QA notes.
- `generate_and_validate.py`: reproducible artifact generation and structural validation.

## Split leakage control

All samples from a template family remain in one split. No template family appears in more than one of TRAIN, VALIDATION, or TEST. The TEST split must remain untouched during prompt, OCR, rule, and model development.

## File-format semantics

- `TEXT_PDF`: selectable text PDF.
- `SCANNED_PDF`: PDF containing a rasterized page image and no selectable text layer.
- `IMAGE`: PNG source image.

## Quality labels

- `CLEAN`: no intentional degradation.
- `BLURRED`: mild Gaussian blur.
- `ROTATED`: small page rotation.
- `LOW_RESOLUTION`: downsampled and upscaled image.
- `NOISY`: mild image noise.

Quality labels are applied only where the inventory specifies them. The generator uses stable per-sample seeds so repeated generation is reproducible.

## Limitations

This is a synthetic prototype dataset, not a production-scale benchmark. The 12-sample TEST split is suitable for early prototype signals only and cannot establish broad generalization or production readiness. OCR CER/WER and extraction performance have not yet been benchmarked; those measurements belong to the implementation/model-evaluation phase.
