# Inventory Reorder Advisor – Test Log

## Test Cases

| Test No. | Test Case | Expected Result | Actual Result | Status |
|:---:|---|---|---|:---:|
| 1 | Upload valid inventory CSV | File uploads successfully | Successful | PASS |
| 2 | Upload 70+ inventory records | Records displayed correctly | 70+ records displayed | PASS |
| 3 | Check reorder calculation | Correct reorder quantity | Correct | PASS |
| 4 | Check days of stock left | Correct calculation | Correct | PASS |
| 5 | Identify reorder products | Products below lead time flagged | Correct | PASS |
| 6 | Supplier-wise grouping | Products grouped by supplier | Correct | PASS |
| 7 | AI priority summary | Summary generated | Successful | PASS |
| 8 | AI supplier email | Email drafts generated | Successful | PASS |
| 9 | Zero average daily sales | No unnecessary reorder | Correct | PASS |
| 10 | Negative stock | Invalid data rejected | Correct error displayed | PASS |

## Test Summary

- **Total tests:** 10
- **Passed:** 10
- **Failed:** 0

**Note:** Tests were performed using synthetic inventory data.

## AI Prompt Improvement and Retest

**Original Prompt:**
Generated a general inventory priority summary.

**Improved Prompt:**
Instructed AI to rank the 3 most urgent products, explain urgency using stock days and supplier lead time, and provide a manager recommendation.

**Retest Result:**
Improved prompt generated a structured priority summary with product rankings and a recommendation.

**Result:** PASS

**Note:** The improved prompt was tested successfully. The improvement is in response structure and clarity.