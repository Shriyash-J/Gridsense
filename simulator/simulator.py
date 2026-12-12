import random, time, datetime
from config import (
    TOPIC_METER, TOPIC_CHARGER,
    METER_BATCH_PER_TICK, CHARGER_BATCH_PER_TICK, METER_TICK_SECONDS,
)
from command_consumer import start_command_consumer, throttle_factor, throttled_transformer_count
from reference_data import (
    generate_feeders, generate_transformers,
    generate_meters, generate_chargers,
)
from load_curve import load_multiplier
from producer import send, flush

feeders      = generate_feeders()
transformers = generate_transformers(feeders)
meters       = generate_meters(transformers)
chargers     = generate_chargers(transformers)
tx_by_id     = {t["transformer_id"]: t for t in transformers}

print(f"Loaded: {len(meters)} meters, {len(chargers)} chargers")

def now_iso():
    return datetime.datetime.utcnow().isoformat() + "Z"

def emit_meter_batch():
    hour = datetime.datetime.utcnow().hour
    for _ in range(METER_BATCH_PER_TICK):
        m  = random.choice(meters)
        tx = tx_by_id[m["transformer_id"]]
        lm = load_multiplier(tx["transformer_id"], hour)
        kwh = round(tx["rated_capacity_kwh"] * lm / 100 / 240, 4)
        kwh = round(kwh * random.uniform(0.7, 1.3), 4)
        send(TOPIC_METER, m["meter_id"], {
            "meter_id":       m["meter_id"],
            "feeder_id":      m["feeder_id"],
            "transformer_id": m["transformer_id"],
            "kwh":            kwh,
            "voltage_v":      round(random.uniform(220, 240), 1),
            "current_a":      round(random.uniform(1, 15), 2),
            "power_factor":   round(random.uniform(0.85, 0.99), 2),
            "timestamp":      now_iso(),
        })

def emit_charger_batch():
    hour   = datetime.datetime.utcnow().hour
    weight = 1.0 if 6 <= hour <= 22 else 0.2
    for _ in range(int(CHARGER_BATCH_PER_TICK * weight)):
        c = random.choice(chargers)
        factor = throttle_factor(c["transformer_id"])
        kw = round(random.uniform(3, c["max_kw"]) * factor, 2)   # ← throttled
        send(TOPIC_CHARGER, c["charger_id"], {
            "charger_id":     c["charger_id"],
            "station_id":     c["station_id"],
            "session_id":     f"S-{random.randint(100000, 999999)}",
            "event":          random.choices(
                                ["plug_in","start","stop","fault","unplug"],
                                weights=[30, 40, 25, 2, 3],
                              )[0],
            "kw":             kw,                                # ← USE IT
            "soc_pct":        round(random.uniform(20, 95), 1),
            "transformer_id": c["transformer_id"],
            "timestamp":      now_iso(),
        })

def run():
    start_command_consumer()
    print("Simulator running. Ctrl+C to stop.")
    try:
        while True:
            t0 = time.time()
            emit_meter_batch()
            emit_charger_batch()
            flush()
            print(f"[{now_iso()}] pushed ~{METER_BATCH_PER_TICK} meter + "
                f"~{CHARGER_BATCH_PER_TICK} charger events | "
                f"throttled transformers: {throttled_transformer_count()}")
            time.sleep(max(0, METER_TICK_SECONDS - (time.time() - t0)))
    except KeyboardInterrupt:
        print("\nFlushing and shutting down…")
        flush()

if __name__ == "__main__":
    run()