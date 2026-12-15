
# LexGuard AI — Synthetic Contract Dataset

## Purpose

This dataset is designed for testing the LexGuard AI Contract Redline & Risk Auditor.

It contains synthetic employment contracts with intentionally planted issues.

## Dataset Contents

- 1 baseline clean contract.
- 6 flawed employment contracts.
- 6 expected findings JSON files.
- 1 reusable employment contract template.
- 1 dataset manifest.

## Contract Scenarios

| ID | Scenario |
|---|---|
| C-001 | Baseline employment contract |
| F-001 | Excessive working hours and missing breaks |
| F-002 | Probation period exceeding the stated limit |
| F-003 | Annual leave waiver |
| F-004 | Unilateral termination clause |
| F-005 | Unspecified wage and payment terms |
| F-006 | Missing employment particulars |

## Data Classification

All names, companies, addresses, dates, and salary amounts are fictional.

All contracts are synthetic test data and are not intended for real employment or signature.

## Expected Findings

The expected_findings directory contains the target issues for each flawed contract.

These files should be used for evaluation only.

They must not be inserted into the legal knowledge base or exposed to the retrieval system during contract auditing tests.

## Legal References

Article references are based on the English translation of Egyptian Labor Law No. 14 of 2025 supplied for this project.

The translation and references must be verified against the official Arabic legislation and applicable regulations before any production or real-world legal use.

The system should distinguish between:

- A potential legal risk.
- Missing information.
- Ambiguous contractual language.
- A clause requiring additional legal review.

The system must not invent legal articles or claim that a clause is unlawful without sufficient supporting evidence.
