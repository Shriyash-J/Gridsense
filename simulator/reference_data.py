import random
from faker import Faker
from config import (
    NUM_FEEDERS, NUM_TRANSFORMERS, NUM_METERS,
    METERS_PER_TX, DEMO_TRANSFORMER_ID,
)

fake = Faker("en_IN")
random.seed(42)

def generate_feeders():
    return [
        {"feeder_id": f"FDR-{i:03d}", "name": f"Feeder {i}"}
        for i in range(1, NUM_FEEDERS + 1)
    ]

def generate_transformers(feeders):
    txs = []
    for i in range(1, NUM_TRANSFORMERS + 1):
        feeder = feeders[i % len(feeders)]
        txs.append({
            "transformer_id":     f"TX-{i:04d}",
            "feeder_id":          feeder["feeder_id"],
            "rated_capacity_kwh": random.choice([100, 150, 200]),
        })
    txs[6]["transformer_id"]     = DEMO_TRANSFORMER_ID
    txs[6]["rated_capacity_kwh"] = 150
    return txs

def generate_meters(transformers):
    meters = []
    for i in range(NUM_METERS):
        tx = transformers[i // METERS_PER_TX]
        meters.append({
            "meter_id":       f"MTR-{i:05d}",
            "transformer_id": tx["transformer_id"],
            "feeder_id":      tx["feeder_id"],
        })
    return meters

def generate_chargers(transformers):
    chargers, cid = [], 0
    for tx in transformers:
        for _ in range(random.randint(3, 8)):
            cid += 1
            chargers.append({
                "charger_id":     f"CHG-{cid:05d}",
                "station_id":     f"STN-{tx['transformer_id']}",
                "transformer_id": tx["transformer_id"],
                "max_kw":         random.choice([7.4, 11, 22]),
            })
    return chargers