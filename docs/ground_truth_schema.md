# Ground Truth Schema — v1.0

Each sample has one UTF-8 JSON file named `<sampleId>.json`.

## Top-level structure

- `datasetVersion`: dataset schema version (`1.0`).
- `sampleId`: stable identifier matching the inventory row and source filename.
- `metadata`: exact document metadata copied from the inventory.
- `ocrGroundTruth`: page-level reference transcription. Each item contains `pageNumber` (1-based) and `text` (human-readable logical reading order, not a visual screenshot transcription).
- `groundTruth`: `documentType` and `fields`.

## Field record

Each applicable field is represented as:

```json
{
  "value": "normalized value or null",
  "evidence": [
    {
      "pageNumber": 1,
      "text": "exact source span from the page transcription"
    }
  ]
}
```

Ground Truth is the reference annotation, so it intentionally does not contain model-generated `confidence` or workflow `reviewStatus`. Those belong to runtime predictions.

## Applicable fields

- `PURCHASE_INVOICE`: `documentNumber`, `supplierName`, `issueDate`, `currency`, `subtotal`, `taxAmount`, `totalAmount`, `dueDate`.
- `SALES_INVOICE`: `documentNumber`, `customerName`, `issueDate`, `currency`, `subtotal`, `taxAmount`, `totalAmount`, `dueDate`.
- `RECEIPT`: `documentNumber`, `receiptDate`, `currency`, `totalAmount`, `paymentMethod`.

## Normalization rules

- Dates are normalized to Gregorian ISO `YYYY-MM-DD`; original Persian/Jalali or Gregorian text remains in `ocrGroundTruth` and evidence.
- Amounts are decimal strings, without binary floating-point conversion.
- Currency uses uppercase ISO 4217 codes; no exchange-rate conversion is performed.
- Payment method uses the approved enum: `CASH`, `BANK_TRANSFER`, `CARD`, `CHEQUE`, `DIGITAL_WALLET`, `OTHER`, `UNKNOWN`.
- Missing or unreadable applicable values are `null` with an empty `evidence` array.
- Evidence is page-specific and must be an exact substring of that page's `ocrGroundTruth.text`.
- No line-item fields are included in MVP Ground Truth.
