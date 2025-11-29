import pandas as pd


class DataAgent:
def __init__(self, path):
self.path = path
self.df = None


def load(self, nrows=None):
self.df = pd.read_csv(self.path, nrows=nrows, parse_dates=["date"]) if nrows else pd.read_csv(self.path, parse_dates=["date"])
# Basic sanitization
if 'ctr' not in self.df.columns:
self.df['ctr'] = self.df.apply(lambda r: (r['clicks'] / r['impressions']) if r.get('impressions', 0) else 0, axis=1)
return self.df


def summary(self):
df = self.df.copy()
summary = {
"n_rows": int(len(df)),
"n_campaigns": int(df['campaign_name'].nunique()) if 'campaign_name' in df.columns else 0,
"date_range": [str(df['date'].min().date()), str(df['date'].max().date())] if 'date' in df.columns else None,
"total_spend": float(df['spend'].sum()) if 'spend' in df.columns else 0.0,
"total_revenue": float(df['revenue'].sum()) if 'revenue' in df.columns else 0.0,
}
return summary


def agg_by_campaign(self):
cols = ['spend', 'impressions', 'clicks', 'purchases', 'revenue']
present = [c for c in cols if c in self.df.columns]
return self.df.groupby('campaign_name')[present].sum().reset_index()


def slice_campaign(self, campaign_name):
return self.df[self.df['campaign_name'] == campaign_name].copy()