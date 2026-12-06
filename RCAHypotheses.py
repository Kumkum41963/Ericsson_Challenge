import pandas as pd
from sklearn.preprocessing import MinMaxScaler

# set display options so tables print cleanly in one line
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1400)
pd.set_option("display.max_colwidth", None)

# load the excel dataset
df = pd.read_excel("ericsson_chall_data.xlsx")

# standardize column names
df.columns = [
    "request_type",
    "weekly_volume",
    "incorrect_routing_pct",
    "avg_resolution_hours",
    "repeat_contact_pct",
    "privileged_action",
]

# encode privileged action onto a 0 to 1 numeric scale
priv_map = {"Yes": 1.0, "Depends": 0.5, "No": 0.0}
df["priv_numeric"] = df["privileged_action"].map(priv_map)

# normalize all 5 metrics across the entire dataset (0 to 1 scale)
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

# calculate total normalized pain score and equal weight score
df["total_score"] = df[norm_cols].sum(axis=1).round(4)
df["equal_weight_score"] = (df["total_score"] / 5.0).round(4)

# sort by total_score so top 1 (Other / unclear) and top 2 (VPN access) appear at the top
df = df.sort_values(by="total_score", ascending=False).reset_index(drop=True)

# ---------------------------------------------------------
# table 1: normalized values with total score
# ---------------------------------------------------------
table_1 = pd.DataFrame({
    "Request Type": df["request_type"],
    "Norm Volume": df["norm_weekly_volume"],
    "Norm Incorrect Routing": df["norm_incorrect_routing_pct"],
    "Norm Avg Hours": df["norm_avg_resolution_hours"],
    "Norm Repeat Contact": df["norm_repeat_contact_pct"],
    "Norm Privileged": df["norm_priv_numeric"],
    "Total Score": df["total_score"],
    "Equal Weight Score": df["equal_weight_score"],
})

print("=== TABLE 1: NORMALIZED VALUES WITH TOTAL SCORE (RANKED) ===")
print(table_1.to_string(index=False))
print("\n" + "=" * 95 + "\n")

# ---------------------------------------------------------
# table 2: actual percent of each normalized value against total score
# ---------------------------------------------------------
table_2 = pd.DataFrame({
    "Request Type": df["request_type"],
    "Total Score": df["total_score"],
    "Volume (%)": ((df["norm_weekly_volume"] / df["total_score"]) * 100).round(1),
    "Incorrect Routing (%)": ((df["norm_incorrect_routing_pct"] / df["total_score"]) * 100).round(1),
    "Avg Hours (%)": ((df["norm_avg_resolution_hours"] / df["total_score"]) * 100).round(1),
    "Repeat Contact (%)": ((df["norm_repeat_contact_pct"] / df["total_score"]) * 100).round(1),
    "Privileged Action (%)": ((df["norm_priv_numeric"] / df["total_score"]) * 100).round(1),
})

print("=== TABLE 2: INDIVIDUAL NORMALIZED PERCENTAGE CONTRIBUTION AGAINST TOTAL SCORE ===")
print(table_2.to_string(index=False))
print("\n" + "=" * 95 + "\n")

# ---------------------------------------------------------
# table 3: grouped rca percents + primary issue + secondary issue + recommendations (top 2)
# ---------------------------------------------------------
# combine incorrect routing and repeat contact into total routing & triage friction
routing_combined_pct = (
    ((df["norm_incorrect_routing_pct"] + df["norm_repeat_contact_pct"]) / df["total_score"]) * 100
).round(1)

table_3_base = pd.DataFrame({
    "Request Type": df["request_type"],
    "Total Score": df["total_score"],
    "Privileged Action (%)": table_2["Privileged Action (%)"],
    "Weekly Volume (%)": table_2["Volume (%)"],
    "Routing & Repeat (%)": routing_combined_pct,
    "Avg Hours (%)": table_2["Avg Hours (%)"],
})

# mapping exact action recommendations for each root-cause driver
action_map = {
    "Routing & Repeat": "",
    "Privileged Action": "",
    "Avg Hours": "",
    "Weekly Volume": "",
}

def analyze_issues_and_recs(row):
    drivers = {
        "Privileged Action": row["Privileged Action (%)"],
        "Weekly Volume": row["Weekly Volume (%)"],
        "Routing & Repeat": row["Routing & Repeat (%)"],
        "Avg Hours": row["Avg Hours (%)"],
    }
    # sort drivers from highest percentage to lowest
    ranked = sorted(drivers.items(), key=lambda x: x[1], reverse=True)
    
    primary_name, primary_val = ranked[0]
    secondary_name, secondary_val = ranked[1]
    
    primary_str = f"{primary_name} ({primary_val}%)"
    
    # include secondary issue if it contributes 20% or more to the pain score
    if secondary_val >= 20.0:
        secondary_str = f"{secondary_name} ({secondary_val}%)"
        # rec_str = f"1) {action_map[primary_name]} | 2) {action_map[secondary_name]}"
    else:
        secondary_str = "None (<20%)"
        # rec_str = f"1) {action_map[primary_name]}"
        
    return pd.Series([primary_str, secondary_str])

table_3_base[["Primary Issue", "Secondary Issue"]] = table_3_base.apply(
    analyze_issues_and_recs, axis=1
)

# filter specifically for Top 1 (Other / unclear) and Top 2 (VPN access)
top_2_final = table_3_base.head(2).copy()

print("=== TABLE 3: TOP 2 PRIORITY TICKETS — PERCENTS, PRIMARY/SECONDARY ISSUES & RECOMMENDATIONS ===")
print(top_2_final.to_string(index=False))