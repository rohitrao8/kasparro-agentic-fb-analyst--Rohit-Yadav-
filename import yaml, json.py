import yaml, json
from pathlib import Path
from datetime import datetime




def load_yaml(path):
with open(path) as f:
return yaml.safe_load(f)