# Evaluation Plan — v1.0

## 1. OCR / Text Extraction

- Reference: page-level `ocrGroundTruth`, checked against the source document.
- Primary metric: Character Error Rate (CER).
- Secondary metric: Word Error Rate (WER).
- Report by language, file format, and image-quality group.
- Apply consistent Unicode normalization; preserve meaningful character and digit differences.
- Establish numeric acceptance thresholds only after running at least two OCR options on the same representative samples and reviewing their error profiles.

## 2. Document Classification

Compare predicted `documentType` with Ground Truth. Report accuracy, per-class precision/recall/F1, Macro F1, and confusion matrix, both combined and by language. Initial target: Macro F1 >= 0.90. This is a target, not a measured result or production guarantee.

## 3. Field Extraction

Evaluate each applicable field using Exact Match after field-specific normalization:

- Dates: canonical Gregorian `YYYY-MM-DD`.
- Amounts: decimal arithmetic; no silent rounding.
- Currency: normalized uppercase ISO 4217 codes.
- Payment method: approved enum values.
- Text: trim outer whitespace and apply conservative Unicode normalization.
- Missing expected values are correct only when the system returns `null`; fabricated values count as errors.

Report per-field Exact Match, macro average across fields, document-level all-fields-correct rate, and each field's denominator. Initial core-field target: >= 90% Exact Match.

## 4. Evidence Grounding and Deterministic Validation

- Evidence Grounding Rate: share of non-null extracted fields whose cited page and source text genuinely support the predicted value.
- Validate required fields, date format, ISO currency code, payment-method enum, and invoice arithmetic (`subtotal + tax = total`) where applicable.
- Track False Approvals: incorrect or unsupported values that pass validation or become ready without required human review.
- Initial target for applicable deterministic amount checks: 100%.
- Do not set a numeric Evidence Grounding threshold before baseline measurements and error review.

## 5. RAG Evaluation

At the RAG phase, use a separate question/answer set with supporting-page references. Initial targets: Recall@5 >= 0.85 and Valid Citation Rate >= 95%. These are not Task 02 dataset metrics.

## Test Protocol

1. Keep all 12 TEST samples untouched during OCR, prompt, rule, and model development.
2. Use the same fixed TEST set for comparable experiments.
3. Record experiment date, OCR/model version, configuration, and metrics.
4. Report raw counts alongside percentages.
5. Analyze errors by document type, language, file format, template family, and image quality.
6. Treat the 12-sample TEST split as a prototype signal only, not proof of production readiness.

## Dataset Acceptance Checklist

- [x] 60 synthetic documents exist: 20 per type; 10 Persian and 10 English per type.
- [x] Five template families per type, four samples per family.
- [x] File-format targets: 18 text PDFs, 18 scanned PDFs, 24 images.
- [x] Unique `sampleId` and complete inventory metadata for every sample.
- [x] Every source file is paired to one Ground Truth JSON record.
- [x] Each Ground Truth record contains the applicable field set, document label, page-level transcription, and field evidence.
- [x] Ground Truth evidence spans are present in the corresponding OCR reference text.
- [x] Missing values use `null` and empty evidence.
- [x] Train/Validation/Test split is 36/12/12 and template-family-disjoint.
- [x] Persian/English, date calendars, digit styles, and image-quality variations are represented.
- [x] All content is fictional and synthetic.
- [x] Persian RTL PDF rendering defect corrected; source artifacts regenerated and contact-sheet reviewed.
- [x] Structural, metadata, evidence, date-format, file-integrity, and invoice-arithmetic validation passes.

## Status

Task 02 deliverables are complete for the MVP dataset and evaluation-plan handoff. This does not claim that OCR/model quality has been benchmarked; performance evaluation is performed after the OCR and extraction pipeline exists.
