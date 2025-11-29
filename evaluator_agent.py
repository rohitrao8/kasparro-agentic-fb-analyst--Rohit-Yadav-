from src.utils import pct_change


class EvaluatorAgent:
def __init__(self, config):
self.config = config


def validate(self, campaign_df):
# Validate simple trends week-over-week if possible
out = []
if campaign_df is None or campaign_df.empty:
return out


# compute daily aggregates
if 'date' in campaign_df.columns:
df = campaign_df.copy()
df['date'] = df['date'].dt.date
daily = df.groupby('date').agg({'impressions':'sum','clicks':'sum','spend':'sum','revenue':'sum'}).reset_index()
if len(daily) >= 2 and 'clicks' in daily.columns:
first = daily.iloc[0]
last = daily.iloc[-1]
ctr_first = (first['clicks'] / first['impressions']) if first['impressions'] else 0
ctr_last = (last['clicks'] / last['impressions']) if last['impressions'] else 0
ctr_change = pct_change(ctr_first, ctr_last)
else:
ctr_change = None
else:
ctr_change = None


# Basic evidence
out.append({
"metric": "ctr_change_pct",
"value": ctr_change
})
return out