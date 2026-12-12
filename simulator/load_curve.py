import math
from config import DEMO_TRANSFORMER_ID

def residential(hour):
    return (
        0.30
        + 0.55 * math.exp(-((hour - 19) ** 2) / 8)
        + 0.15 * math.exp(-((hour -  8) ** 2) / 4)
    )

def ev_boost(transformer_id, hour):
    base = 0.05 * math.exp(-((hour - 19.5) ** 2) / 1.5)
    if transformer_id == DEMO_TRANSFORMER_ID:
        base += 0.55 * math.exp(-((hour - 19) ** 2) / 1.0)
    return base

def load_multiplier(transformer_id, hour):
    return residential(hour) + ev_boost(transformer_id, hour)