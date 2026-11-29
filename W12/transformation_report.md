# 轉換摘要

- 處理前總列數：219；處理後總列數：190
- 被排除／隔離：29 筆（ID 缺值 12；重複 ID 17），另存 `credit-quarantine.csv` 並附原因。
- 主要轉換：
  1. ID 缺值及重複 ID 隔離，保留 ID 字串型別。
  2. AGE 非法值轉缺值，再以合法觀測值中位數 40 補值。
  3. MARITAL_STATUS 只保留 single／married／divorced，其他設 NULL。
  4. PAY_0 的 late 等不可解析值設 NULL。
  5. BILL_AMT1 缺值以中位數 21122 補值。
  6. signup_at 明確時區日期轉 ISO-8601 UTC；無效或歧義值設 NULL。
  7. default 原樣保留；LEAK_FUTURE_DEFAULT 保留但不可作為模型特徵。
- missing_rate：13.09%
  - 暫定算法：清洗後全表缺值儲存格數 ÷ 總儲存格數 = 199 ÷ (190 × 8)。
  - 此口徑尚待 QA 確認；若門檻是逐欄 <20%，並非所有欄位都達標。

| 欄位 | 清洗後 missing_rate |
|---|---:|
| ID | 0.00% |
| AGE | 0.00% |
| MARITAL_STATUS | 42.11% |
| PAY_0 | 16.32% |
| BILL_AMT1 | 0.00% |
| default | 0.00% |
| signup_at | 46.32% |
| LEAK_FUTURE_DEFAULT | 0.00% |

- random seed：42
