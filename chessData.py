import pandas as pd
import numpy as np

df = pd.read_csv('C:/Andmeteadus/archive/games.csv')

df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(r"[^a-z0-9]+", "_", regex=True)
    .str.strip("_")
)

df = df.drop_duplicates(subset=["id"]).copy()

if df["rated"].dtype == object:
  df["rated"] = (
      df["rated"]
      .astype(str)
      .str.strip()
      .str.lower()
      .map({"true": True, "false": False})
  )
else:
  df["rated"] = df["rated"].astype(bool)

numeric_cols = [
    "turns",
    "white_rating",
    "black_rating",
    "opening_ply",
    "created_at",
    "last_move_at",
]
for col in numeric_cols:
  if col in df.columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["created_dt"] = pd.to_datetime(df["created_at"], unit="ms", utc=True)
df["last_move_dt"] = pd.to_datetime(df["last_move_at"], unit="ms", utc=True)
df["duration_sec"] = (
    df["last_move_at"] - df["created_at"]
) / 1000.0

invalid_time_mask = (df["duration_sec"] < 0) | (df["created_dt"].dt.year < 2000)
print(f"Suspicious timestamp rows: {invalid_time_mask.sum()}")

df["victory_status"] = df["victory_status"].astype(str).str.strip().str.lower()
df["winner"] = df["winner"].astype(str).str.strip().str.lower()

df.loc[df["victory_status"] == "draw", "winner"] = "draw"

df["actual_moves_count"] = (
    df["moves"]
    .fillna("")
    .astype(str)
    .str.strip()
    .apply(lambda s: len(s.split()) if s else 0)
)
df["rating_diff_white"] = df["white_rating"] - df["black_rating"]

inc_parts = (
    df["increment_code"]
    .astype(str)
    .str.strip()
    .str.extract(r"^\s*(\d+)\s*\+\s*(\d+)\s*$")
)
df["base_min"] = pd.to_numeric(inc_parts[0], errors="coerce")
df["inc_sec"] = pd.to_numeric(inc_parts[1], errors="coerce")


def classify_time_control(row):
  if pd.isna(row["base_min"]) or pd.isna(row["inc_sec"]):
    return "unknown"
  est_minutes = row["base_min"] + (40 * row["inc_sec"]) / 60.0
  if est_minutes < 3:
    return "bullet"
  elif est_minutes < 8:
    return "blitz"
  elif est_minutes < 25:
    return "rapid"
  else:
    return "classical"


df["time_format"] = df.apply(classify_time_control, axis=1)

for col in ["opening_eco", "opening_name"]:
  if col in df.columns:
    df[col] = df[col].astype("string").str.strip()
    df.loc[df[col] == "", col] = pd.NA

print(df.info())
print(
    df[[
        "id",
        "rated",
        "created_dt",
        "duration_sec",
        "victory_status",
        "winner",
        "time_format",
        "opening_eco",
    ]].head()
)

cutoff_row = 9270

df["duration_valid"] = df.index >= cutoff_row
df.loc[~df["duration_valid"], "duration_sec"] = np.nan

print(df.loc[df["duration_valid"], "duration_sec"].describe())

cols_to_drop = [
    "actual_moves_count",
    "created_at",
    "last_move_at",
    "last_move",
    "white_id",
    "black_id",
    "inc_sec",
    "base_min",
    "moves",
    "opening_eco"
]

df = df.drop(columns=cols_to_drop, errors="ignore")

df.to_csv("C:/games_cleaned.csv", index=False)