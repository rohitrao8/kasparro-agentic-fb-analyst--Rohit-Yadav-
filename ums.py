from collections import Counter


class InsightAgent:
def __init__(self, config):
self.config = config


def generate_hypotheses(self, campaign_df, global_summary=None):
# Simple rule-based hypotheses
hypotheses = []
if campaign_df is None or campaign_df.empty:
return hypotheses


avg_ctr = campaign_df['ctr'].mean() if 'ctr' in campaign_df.columns else 0
avg_freq = None
if 'impressions' in campaign_df.columns and 'clicks' in campaign_df.columns:
# frequency estimate heuristic: impressions / unique_adsets
try:
uniq = campaign_df['adset_name'].nunique()
avg_freq = campaign_df['impressions'].sum() / max(1, uniq)
except Exception:
avg_freq = None


# Hypothesis: low CTR -> creative underperformance
if avg_ctr and avg_ctr < self.config.get('low_ctr_threshold', 0.01):
hypotheses.append({
"hypothesis": "Creative underperformance",
"confidence": 0.6,
"rationale": f"Campaign average CTR {avg_ctr:.4f} is below threshold",
"evidence_needed": ["ctr_trend", "top_creatives_performance"]
})


# Hypothesis: audience fatigue
if avg_freq and avg_freq > 3:
hypotheses.append({
"hypothesis": "Audience fatigue",
"confidence": 0.5,
"rationale": f"Estimated frequency {avg_freq:.2f} may indicate repeated exposure",
"evidence_needed": ["frequency_trend", "ctr_trend"]
})


# Extract common words from creative_message (if present)
if 'creative_message' in campaign_df.columns:
texts = campaign_df['creative_message'].dropna().astype(str).tolist()
words = Counter()
for t in texts:
for w in t.lower().split():
if len(w) > 3:
words[w] += 1
top = [w for w, _ in words.most_common(5)]
if top:
hypotheses.append({
"hypothesis": "Creative tone mismatch",
"confidence": 0.4,
"rationale": f"Top words in creatives: {top}",
"evidence_needed": ["creative_text_comparison"]
})


return hypotheses