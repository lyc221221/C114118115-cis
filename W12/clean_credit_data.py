import pandas as pd
import numpy as np

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

df = pd.read_csv("credit-dirty.csv")
before_rows = len(df)

for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype("string").str.strip().replace("", pd.NA)

id_num = pd.to_numeric(df["ID"], errors="coerce")
missing_id = id_num.isna()
duplicate_id = (~missing_id) & id_num.duplicated(keep="first")

quarantine = df.loc[missing_id | duplicate_id].copy()
quarantine["exclusion_reason"] = np.where(
    missing_id.loc[quarantine.index], "ID 缺值", "ID 重複，保留第一次出現"
)
work = df.loc[~(missing_id | duplicate_id)].copy()
work["ID"] = id_num.loc[work.index].astype("int64").astype("string")

age = pd.to_numeric(work["AGE"], errors="coerce")
age = age.where(age.between(18, 100))
age_median = age.median()
if pd.isna(age_median):
    raise ValueError("AGE 無合法觀測值，無法中位數補值")
work["AGE"] = age.fillna(age_median).round().astype("int64")

marital = work["MARITAL_STATUS"].str.lower()
work["MARITAL_STATUS"] = marital.where(
    marital.isin(["single", "married", "divorced"]), pd.NA
)

pay = pd.to_numeric(work["PAY_0"], errors="coerce")
pay = pay.where(pay.between(-2, 9) & (pay % 1 == 0))
work["PAY_0"] = pay.astype("Int64")

bill = pd.to_numeric(work["BILL_AMT1"], errors="coerce")
bill_median = bill.median()
if pd.isna(bill_median):
    raise ValueError("BILL_AMT1 無有效數值，無法中位數補值")
work["BILL_AMT1"] = bill.fillna(bill_median)

target = pd.to_numeric(work["default"], errors="coerce")
if target.isna().any() or not target.isin([0, 1]).all():
    raise ValueError("default 非法；目標欄不可自行補值")
work["default"] = target.astype("int64")

s = work["signup_at"].astype("string").str.strip()
parsed = pd.Series(pd.NaT, index=work.index, dtype="datetime64[ns, UTC]")
iso = s.str.match(r"^\d{4}-\d{2}-\d{2}T.*Z$", na=False)
parsed.loc[iso] = pd.to_datetime(s.loc[iso], utc=True, errors="coerce")
offset = s.str.match(
    r"^\d{4}/\d{2}/\d{2} \d{2}:\d{2}[+-]\d{2}:\d{2}$", na=False
)
parsed.loc[offset] = pd.to_datetime(s.loc[offset], utc=True, errors="coerce")
work["signup_at"] = parsed.dt.strftime("%Y-%m-%dT%H:%M:%SZ").astype("string")

leak = pd.to_numeric(work["LEAK_FUTURE_DEFAULT"], errors="coerce")
if leak.isna().any() or not leak.isin([0, 1]).all():
    raise ValueError("LEAK_FUTURE_DEFAULT 非法")
work["LEAK_FUTURE_DEFAULT"] = leak.astype("int64")

work.to_csv("credit-clean.csv", index=False)
quarantine.to_csv("credit-quarantine.csv", index=False)

missing = int(work.isna().sum().sum())
rate = missing / (work.shape[0] * work.shape[1])
print(f"處理前列數：{before_rows}")
print(f"處理後列數：{len(work)}")
print(f"隔離列數：{len(quarantine)}（ID 缺值 {int(missing_id.sum())}；重複 ID {int(duplicate_id.sum())}）")
print(f"清洗後缺值數：{missing}")
print(f"整體 missing_rate：{rate:.2%}")
print("逐欄 missing_rate（%）：")
print((work.isna().mean() * 100).round(2).to_string())
print(f"AGE 中位數：{age_median}；BILL_AMT1 中位數：{bill_median}")
print("LEAK_FUTURE_DEFAULT 必須排除於模型特徵。")
