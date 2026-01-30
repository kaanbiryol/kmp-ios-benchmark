# Size Sweep (Incremental Scenarios)

Each row is the median wall time for the scenario at that file count.

## Single Module (Internal Change)

| Files per module | iOS (Swift) | KMM | Slowdown |
|:--|--:|--:|--:|
| 100 | 2.84s | 6.92s | 2.44× |
| 200 | 3.19s | 9.32s | 2.92× |
| 400 | 4.90s | 15.68s | 3.20× |

## Single Module (Public API Change)

| Files per module | iOS (Swift) | KMM | Slowdown |
|:--|--:|--:|--:|
| 100 | 2.79s | 6.96s | 2.49× |
| 200 | 3.21s | 9.47s | 2.95× |
| 400 | 4.72s | 15.37s | 3.25× |

## 3-Module Cascade

| Files per module | iOS (Swift) | KMM | Slowdown |
|:--|--:|--:|--:|
| 100 | 5.68s | 11.76s | 2.07× |
| 200 | 8.00s | 18.43s | 2.30× |
| 400 | 15.69s | 35.10s | 2.24× |

## Scaling Summary (Slope)

Slope is the linear fit in **seconds per 100 files** across the sweep.

| Scenario | Swift slope | KMM slope | KMM/Swift |
|:--|--:|--:|--:|
| Single Module (Internal Change) | 0.71s | 2.96s | 4.17× |
| Single Module (Public API Change) | 0.66s | 2.82s | 4.29× |
| 3-Module Cascade | 3.41s | 7.86s | 2.30× |
