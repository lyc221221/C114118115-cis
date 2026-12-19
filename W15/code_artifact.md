## 缺陷分類 － 對應評分：defect_taxonomy
（把找到的問題歸成類別，不是只逐條列出；每一類都要說明為什麼該退件。）

| 你發現的問題 | 屬於哪一類 | 出現在哪裡（檔案／行為） | 為什麼這一類問題該讓專案被退件 |
|---|---|---|---|
| 寫死本機絕對路徑 `C:/Users/pm/Desktop/credit-dirty_v2.csv` | 環境與路徑相依性 | `credit_pipeline_v2.py`（`DATA_PATH`、`pd.read_csv`） | 綁定單一機器路徑會使其他成員或 CI 環境無法直接重現執行。 |
| `train_test_split` 與 `RandomForestClassifier` 未設 `random_state` | 實驗可重現性 | `credit_pipeline_v2.py`（資料切分與模型建立） | 缺少隨機種子會讓多次執行結果無法一致重現，無法可靠比對實驗。 |
| `drop_duplicates()` 與 `df["ID"] != ""` 後只印 `資料清理完成` | 資料治理與可稽核性 | `credit_pipeline_v2.py`（資料清理段） | 未記錄或顯示受影響筆數，清理過程無法追查是否誤刪資料。 |
| 將 `LEAK_FUTURE_DEFAULT` 納入 `feature_cols` | 資料洩漏 | `credit_pipeline_v2.py`（特徵選取段） | 預測當下無法取得或與結果相關的欄位會讓評估失真，需先核實用途與時間。 |
| 先 `scaler.fit_transform(X)` 再 `train_test_split` | 前處理順序違規 | `credit_pipeline_v2.py`（標準化與切分段） | 在切分前用全體資料計算標準化參數，會讓測試集資訊提前參與前處理。 |


（逐一寫下你自己在缺陷範本裡實際找到的問題，不是背一份通用檢查清單； 找到幾項就寫幾列。）
