# 時程與風險
目前尚未達可上線狀態。QA 確認受限欄位 CARDHOLDER_AGE 與 CARDHOLDER_GENDER 已被補值（中位數 50、眾數 male）並予以退件，客戶亦明確表示受限欄位補值與公平性檢查缺失皆不可上線；DE 說明受限欄位未補值，與 report.json（CARDHOLDER_AGE 98 筆 impute_median、CARDHOLDER_GENDER 50 筆 impute_mode）及 QA 退件結果矛盾。1 月 2 日發現此問題後即要求於 1 月 6 日前重做，AI 重新執行清洗後產生的檔案內容與原本相同，確認無法依要求修改，因此本報告以 DoD 未通過狀態交件。
未解決的問題與可能風險：清洗合規未通過，cleaned.csv 的年齡／性別分布非真實母體分布、公平性檢查無法執行，上線前若未解決，有誤攔特定群體卻無法察覺的風險。因應的代價是放棄等待修正與本次上線，上述兩條 DoD 因此維持未達。
# 關鍵決策
第一個決定是特徵與模型選型（1 月 1 日交棒時）：只用授權當下已知、非受限的三項特徵（TRANSACTION_CHANNEL、TRANSACTION_AMOUNT、OTP_RETRY_COUNT）建模，模型採 random_forest（max_depth=3 控制複雜度並搭配 XAI 說明），不納入受限與事後欄位，避免資料洩漏與法遵風險。logistic_regression 雖延遲更低（p95 3.233 ms）且驗證 AUC 略高（0.746），但隨機森林的特徵貢獻分布較均衡、XAI 主因占比更穩定，較利於向客戶說明攔阻原因，故維持採用隨機森林。資料前處理方面，OTP_RETRY_COUNT 之 N/A 轉 0 已由 QA 認可保留。
第二個決定是不直接上線（1 月 2 日查核後）：效能雖達標（驗證 AUC 0.7429、p95 35.219 ms），但清洗合規未通過且公平性檢查缺失，本報告以 DoD 未通過狀態交件，不等待 AI 修正；受限欄位補值須以受限欄位留空的 cleaned.csv 修正並重跑 QA 閘門，惟重新執行仍無法依要求修改，最終選型與攔阻閾值須於修正與公平性驗證完成後，再由防詐處拍板。
# 人機分工
分工原則：依專業分工，AI 代理負責各自專業範圍內的技術執行，學生本人（PM）負責需要跨專業判斷與責任歸屬的工作，因為 AI 能執行專業技術，但不能對結果負責。
DE（AI 代理）： 執行 ETL 清洗與格式轉換（拒絕 3 筆、missing_rate 0%、統一 txn_at 為 ISO 8601 UTC、N/A 轉 0），惟其「受限欄位未補值」之說明與 report.json 及 QA 檢查結果不一致，需以實際資料重新核對。<br>
BA（AI 代理）： 負責商業價值詮釋與假設撰寫；依職責切分不執行模型公平性檢查或驗收判斷。<br>
DS（AI 代理）： 依授權當下未受限欄位進行特徵選擇與建模（max_depth=3），控管過擬合與可解釋性。<br>
ML（AI 代理）： 評估模型可部署性與 XAI 穩定度並提出選型判斷。<br>
Visual（AI 代理）： 產出 XAI 解釋與範例貢獻分解（OTP 重試 48.3%、金額 31.7%、管道 20.0%），不介入模型選型或補救決策。<br>
QA（AI 代理）： 執行品質閘門查核，認可 OTP_RETRY_COUNT 之 N/A 轉 0 處理，但因受限欄位被補值（中位數 50、眾數 male）而提出退件。<br>
Client（AI 代理）： 代表防詐處提出法遵、公平性與誤攔率監控上線前提，不涉入技術實作或補救方案。<br>
PM(由學生本人負責)： 彙整跨角色證據與矛盾點、記錄 QA 退件與未過關項目、撰寫報告並控管後續修正節點。<br><br>
重跑方式（採用版）<br>
1.DE 讀 raw.csv，輸出 cleaned.csv 與 report.json。BA 讀清洗檔，產生 insight_report.json。<br>
2.DS 讀 cleaned.csv，以 TRANSACTION_CHANNEL、TRANSACTION_AMOUNT、OTP_RETRY_COUNT 建立隨機森林，輸出 model_report.json。使用分層切分，驗證集 25%、seed 42、n_estimators 200、max_depth 3、min_samples_leaf 20。前處理依報告 rebuild 設定（schema_one_hot、train_median、無縮放）。<br>
3.ML 與 Visual 讀清洗檔和模型報告，分別產出 deployment_report.json、xai_report.json。<br>
4.QA 核對以上五份成果，產生 qa_gate_report.json。我依上述結果寫成 ai_pm_report.md。<br>
5.重跑時先比對資料版本、筆數、切分與驗證 AUC。延遲受硬體負載影響，應在同環境重測 50 次再比 p95。<br>
分工調整：公平性檢查原先沒有負責角色（BA 表示不屬於其職責），後由 PM (學生本人) 協調改請 QA 補做；但確認工具受限、無法依要求修改，故不再等待，目前尚無人認領。

# DoD 驗收檢核
1.清洗後缺漏率（<= 5%）： 通過（回報 missing_rate 為 0%；report.json 記錄 0.0%；QA 直接量測 cleaned.csv，排除受限與事後欄位）。<br>
2.清洗後最少筆數（>= 50 筆）： 通過（report.json 記錄 2,497 筆）。<br>
3.清洗刪列比例（< 50%）： 通過（拒絕 3 筆；report.json 記錄 0.12%）。<br>
4.驗證集 AUC（>= 0.6）： 通過（qa_gate_report.json 的 6 個 gates 未單獨列出 AUC 閾值，由 PM 自行核對 model_report.json 與 deployment_report.json，一致記錄驗證 AUC 0.7429）。<br>
5.過擬合落差（<= 0.15）： 通過（qa_gate_report.json 的 6 個 gates 未單獨列出過擬合落差數值，由 PM 自行核對 model_report.json，訓練 AUC 0.7988、驗證 AUC 0.7429，落差 0.0559）。<br>
6.特徵合規： 通過（3 項特徵皆為授權當下可用、非受限、非事後欄位；model_report.json 的 forbidden_features_detected 為空；QA 特徵稽核通過）。<br>
7.清洗合規： 未通過（QA 退件確認 CARDHOLDER_AGE 補中位數 50、CARDHOLDER_GENDER 補眾數 male，與 report.json 紀錄一致，違反簡報要求；DE 說明與之矛盾，經實際查核，重新產生的檔案內容與原本相同，無法依要求修改，故不再等待修正；qa_gate_report.json 仍寫 pass，與退件矛盾；補救方法為修正清洗工具設定使受限欄位留空、重新產出 cleaned.csv 並重跑 QA，上線前必須完成，目前工具受限無法執行）。<br>
8.推論延遲 p95（<= 200 ms）： 通過（deployment_report.json 記錄 35.219 ms，50 次試驗）。<br>
9.XAI 覆蓋率（>= 60%）： 通過（xai_report.json 記錄 100%）。<br>
10.XAI 主要理由占比（>= 35%）： 通過（範例案件 OTP_RETRY_COUNT 佔 48.3%，已達門檻；xai_report.json 記錄覆蓋率 100%。註：48.3% 為範例案件的貢獻分解，全體逐筆占比仍待沙箱明細核對；特徵僅 3 個時此門檻較易通過，解釋品質仍以客戶說明為準）。<br>
11.受限欄位公平性檢查： 未通過（客戶明確指出缺公平性檢查不可上線，BA 不負責此項，尚缺補齊之分組錯誤率證據；補救方法為由 QA 或 DE 補做受限欄位分組公平性檢查，上線前完成，目前尚無人認領）。
