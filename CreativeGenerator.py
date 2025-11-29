class CreativeGenerator:
def __init__(self, config):
self.config = config


def generate(self, campaign_name, campaign_df):
# deterministic templated creative generator
curr_ctr = float(campaign_df['ctr'].mean()) if 'ctr' in campaign_df.columns else 0.0
recommendations = []
# headlines (3)
recommendations.extend([
{"type": "headline", "text": f"{campaign_name}: Comfort that lasts all day"},
{"type": "headline", "text": f"{campaign_name}: Try the new breathable fit"},
{"type": "headline", "text": f"{campaign_name}: Limited-time 20% off"}
])
# captions (2)
recommendations.extend([
{"type": "caption", "text": "Soft, breathable undergarments — designed for everyday comfort."},
{"type": "caption", "text": "Free shipping on orders above ₹999 — try the best sellers today."}
])
# ctas
recommendations.extend([
{"type": "cta", "text": "Shop Now"},
{"type": "cta", "text": "Explore Collection"}
])


return {
"campaign_name": campaign_name,
"current_ctr": curr_ctr,
"recommendations": recommendations
}