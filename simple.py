#!/usr/bin/env python3
"""
Run a simple, self-contained analysis for the assignment.
Saves:
- reports/insights.json
- reports/creatives.json
- reports/report.md
"""

import os, json
import pandas as pd
from pathlib import Path
from datetime import datetime

# CONFIG - update paths if needed
DATA_PATH = "data/synthetic_fb_ads_undergarments.csv"  # relative to where you run this
OUTPUT_DIR = "reports"
LOW_CTR_THRESHOLD = 0.01

# Helpers
def now_ts():
    return datetime.utcnow().strftime("%Y-%m-%dT%H-%M-%SZ")

def pct_change(old, new):
    try:
        old = float(old)
        new = float(new)
    except Exception:
        return None
    if old == 0:
        return None
    return (new - old) / old * 100.0

def safe_div(a, b):
    try:
        return a / b
    except Exception:
        return 0

# Load data
print("Loading CSV:", DATA_PATH)
df = pd.read_csv(DATA_PATH, parse_dates=["date"], dayfirst=False)
print("Rows loaded:", len(df))
# Ensure necessary columns exist
for c in ["campaign_name","impressions","clicks","spend","revenue"]:
    if c not in df.columns:
        print(f"Warning: column '{c}' missing in CSV. Script may not work as intended.")

# Compute ctr if missing
if "ctr" not in df.columns:
    df["ctr"] = df.apply(lambda r: safe_div(r.get("clicks",0), r.get("impressions",0)), axis=1)

# Basic cleaning: fill NaNs
df["impressions"] = df["impressions"].fillna(0)
df["clicks"] = df["clicks"].fillna(0)
df["spend"] = df["spend"].fillna(0)
df["revenue"] = df["revenue"].fillna(0)

# Aggregate by campaign
agg = df.groupby("campaign_name").agg(
    impressions=("impressions", "sum"),
    clicks=("clicks", "sum"),
    spend=("spend","sum"),
    revenue=("revenue","sum"),
    ctr_mean=("ctr","mean")
).reset_index()

insights = {"campaign_insights": []}
creatives = {"creatives": []}

for _, row in agg.iterrows():
    campaign = row["campaign_name"]
    campaign_df = df[df["campaign_name"] == campaign].copy()

    # Basic metrics
    impressions = int(row["impressions"])
    clicks = int(row["clicks"])
    spend = float(row["spend"])
    revenue = float(row["revenue"])
    avg_ctr = float(row["ctr_mean"]) if not pd.isna(row["ctr_mean"]) else 0.0
    roas = safe_div(revenue, spend) if spend else None

    # Quick trend: compare first day vs last day ctr (if date exists)
    ctr_change_pct = None
    if "date" in campaign_df.columns and len(campaign_df) >= 2:
        daily = campaign_df.copy()
        daily["date"] = pd.to_datetime(daily["date"]).dt.date
        daily_agg = daily.groupby("date").agg(impressions=("impressions","sum"), clicks=("clicks","sum")).reset_index()
        if len(daily_agg) >= 2:
            first = daily_agg.iloc[0]
            last = daily_agg.iloc[-1]
            ctr_first = safe_div(first["clicks"], first["impressions"])
            ctr_last = safe_div(last["clicks"], last["impressions"])
            ctr_change_pct = pct_change(ctr_first, ctr_last)

    # Hypotheses rules
    hypos = []
    if avg_ctr < LOW_CTR_THRESHOLD:
        hypos.append({
            "hypothesis": "Creative underperformance",
            "confidence": 0.65,
            "rationale": f"Average CTR {avg_ctr:.4f} below threshold {LOW_CTR_THRESHOLD}",
            "evidence": {"avg_ctr": avg_ctr, "impressions": impressions}
        })
    # Simple frequency heuristic if adset_name is present
    if "adset_name" in campaign_df.columns and campaign_df["adset_name"].nunique() > 0:
        est_freq = safe_div(campaign_df["impressions"].sum(), max(1, campaign_df["adset_name"].nunique()))
        if est_freq > 3:
            hypos.append({
                "hypothesis": "Audience fatigue",
                "confidence": 0.45,
                "rationale": f"Estimated frequency {est_freq:.2f} > 3",
                "evidence": {"estimated_frequency": est_freq}
            })
    # Add tone mismatch if creative_message exists
    if "creative_message" in campaign_df.columns and campaign_df["creative_message"].dropna().shape[0] > 0:
        texts = campaign_df["creative_message"].dropna().astype(str).tolist()
        words = {}
        for t in texts:
            for w in t.lower().split():
                if len(w) > 3:
                    words[w] = words.get(w, 0) + 1
        top_words = sorted(words.items(), key=lambda x: -x[1])[:5]
        if top_words:
            hypos.append({
                "hypothesis": "Creative tone mismatch",
                "confidence": 0.35,
                "rationale": f"Top creative words: {[w for w,_ in top_words]}",
                "evidence": {"top_words": top_words}
            })

    insights["campaign_insights"].append({
        "campaign_name": campaign,
        "metrics": {"impressions": impressions, "clicks": clicks, "spend": spend, "revenue": revenue, "avg_ctr": avg_ctr, "roas": roas},
        "hypotheses": hypos,
        "ctr_change_pct": ctr_change_pct
    })

    # Simple creative generator for low CTR
    if avg_ctr < LOW_CTR_THRESHOLD:
        recs = []
        recs.extend([{"type":"headline","text":f"{campaign}: Comfort that lasts all day"},
                     {"type":"headline","text":f"{campaign}: Try the new breathable fit"},
                     {"type":"headline","text":f"{campaign}: Limited-time offer - grab now"}])
        recs.extend([{"type":"caption","text":"Soft, breathable undergarments — everyday comfort."},
                     {"type":"caption","text":"Limited-time 20% off — shop our bestsellers."}])
        recs.extend([{"type":"cta","text":"Shop Now"},{"type":"cta","text":"Explore Collection"}])
        creatives["creatives"].append({
            "campaign_name": campaign,
            "current_ctr": avg_ctr,
            "recommendations": recs
        })

# Save outputs
Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
insights_path = os.path.join(OUTPUT_DIR, "insights.json")
creatives_path = os.path.join(OUTPUT_DIR, "creatives.json")
report_path = os.path.join(OUTPUT_DIR, "report.md")

with open(insights_path, "w") as f:
    json.dump(insights, f, indent=2)

with open(creatives_path, "w") as f:
    json.dump(creatives, f, indent=2)

# Write short markdown report
with open(report_path, "w") as f:
    f.write("# Analysis Report\\n\\n")
    f.write(f"Generated: {now_ts()}\\n\\n")
    f.write(f"Campaigns analyzed: {len(insights['campaign_insights'])}\\n\\n")
    f.write("## Top findings\\n")
    for item in insights["campaign_insights"][:10]:
        f.write(f"- {item['campaign_name']}: {len(item['hypotheses'])} hypotheses, avg_ctr={item['metrics']['avg_ctr']:.4f}\\n")

print("Done. Outputs written to:", OUTPUT_DIR)
print("insights:", insights_path)
print("creatives:", creatives_path)
print("report:", report_path)
