import sqlite3
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

# Make sure pandas prints all columns clearly without hiding any with '...'
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# 1. Load your dataset
df = pd.read_excel("ericsson_chall_data.xlsx")

print("=== STEP 1: ORIGINAL TABLE ===")
print(df.to_string(index=False))
print("\n" + "=" * 60 + "\n")

# Standardize column names so SQL and Python handle them cleanly
df.columns = [
    "request_type",
    "weekly_volume",
    "incorrect_routing_pct",
    "avg_resolution_hours",
    "repeat_contact_pct",
    "privileged_action",
]

# Optional: Uncomment the line below if you want to exclude the generic catch-all row before scaling
# df = df[df["request_type"] != "Other / unclear"].copy()

# 2. Encode the categorical column ('Privileged action?') onto a 0-1 numeric scale
priv_map = {"Yes": 1.0, "Depends": 0.5, "No": 0.0}
df["priv_numeric"] = df["privileged_action"].map(priv_map)

print("=== STEP 2: AFTER ENCODING 'PRIVILEGED ACTION' ===")
print(df.to_string(index=False))
print("\n" + "=" * 60 + "\n")

# 3. Normalize all feature columns using Scikit-learn's MinMaxScaler
features = [
    "weekly_volume",
    "incorrect_routing_pct",
    "avg_resolution_hours",
    "repeat_contact_pct",
    "priv_numeric",
]

scaler = MinMaxScaler()
norm_cols = [f"norm_{col}" for col in features]
df[norm_cols] = scaler.fit_transform(df[features]).round(4)

print("=== STEP 3: AFTER MIN-MAX NORMALIZATION (0 TO 1) ===")
print(df[["request_type"] + norm_cols].to_string(index=False))
print("\n" + "=" * 60 + "\n")

# 4. Push the normalized DataFrame into an in-memory SQLite database and run SQL
conn = sqlite3.connect(":memory:")
df.to_sql("normalized_requests", conn, index=False, if_exists="replace")

# Query 1: Full table with Equal Weight Scores sorted from highest to lowest
full_scored_query = """
SELECT 
    request_type,
    norm_weekly_volume,
    norm_incorrect_routing_pct,
    norm_avg_resolution_hours,
    norm_repeat_contact_pct,
    norm_priv_numeric,
    ROUND((
        norm_weekly_volume + 
        norm_incorrect_routing_pct + 
        norm_avg_resolution_hours + 
        norm_repeat_contact_pct + 
        norm_priv_numeric
    ) / 5.0, 4) AS equal_weight_score
FROM normalized_requests
ORDER BY equal_weight_score DESC;
"""

scored_df = pd.read_sql_query(full_scored_query, conn)
print("=== STEP 4: FULL TABLE WITH EQUAL WEIGHT SCORES (RANKED) ===")
print(scored_df.to_string(index=False))
print("\n" + "=" * 60 + "\n")

# Query 2: Only the Top 2 highest-scoring rows
top_2_query = """
SELECT 
    request_type,
    ROUND((
        norm_weekly_volume + 
        norm_incorrect_routing_pct + 
        norm_avg_resolution_hours + 
        norm_repeat_contact_pct + 
        norm_priv_numeric
    ) / 5.0, 4) AS equal_weight_score
FROM normalized_requests
ORDER BY equal_weight_score DESC
LIMIT 2;
"""

top_2_df = pd.read_sql_query(top_2_query, conn)
print("=== STEP 5: FINAL TOP 2 PRIORITY REQUEST TYPES ===")
print(top_2_df.to_string(index=False))

conn.close()