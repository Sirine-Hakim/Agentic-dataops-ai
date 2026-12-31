# Payment Ingestion Runbook

## Pipeline Overview

The payments ingestion pipeline imports payment records
and links them to customer orders using order identifiers.

## Common Failure Scenarios

- Batch ingestion timeout.
- Database connection failure.
- Missing payment records.
- Duplicate payment transactions.
- Payment amount inconsistencies.

## Investigation Procedure

1. Identify affected orders.
2. Compare orders with payment records.
3. Inspect ETL execution logs.
4. Identify failed pipeline runs.
5. Establish the root cause using verified evidence.

## Recovery Procedure

- Identify the failed batch.
- Verify source payment records.
- Replay the failed ingestion batch after approval.
- Validate missing payment counts after recovery.
- Document the incident.