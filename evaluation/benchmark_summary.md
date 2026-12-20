# LexGuard AI - Benchmark Report

## Test Results

| Metric | Result |
|---|---|
| Intent Accuracy | 7/7 (100%) |
| Retrieval Hit Rate | 5/5 (100%) |
| Expected Article Recall | 7/8 (87.5%) |
| Positive-case Risk Detection | 2/2 (100%) |
| Fully Supported Outputs | 3/5 (60%) |
| Partially Supported Outputs | 2/5 (40%) |
| Average Latency | 5.30 seconds |
| Total Retries | 0 |

## Faithfulness Review

- Probation Question: Fully supported.
- Annual Leave Question: Fully supported.
- Working Hours Question: Partially supported.
- Risky Probation Clause: Fully supported.
- Risky Annual Leave Clause: Partially supported.

## Observed Limitations

- Article 118 was missing from working-hours retrieval.
- Some legal conclusions exceeded the cited evidence.
- The benchmark contains only seven test cases.
- Risk detection was tested on two positive cases only.
- Initial model loading affects latency.
- Faithfulness was assessed through an AI-assisted
  case-level review of retrieved evidence.
- Results do not constitute professional legal validation.
- Audit latency excludes human approval waiting time.

## Conclusion

LexGuard successfully executed all seven benchmark cases.
Further evaluation with larger datasets, negative examples,
and professional legal review is recommended.
