import json, threading, time
from confluent_kafka import Consumer
from config import (
    KAFKA_BOOTSTRAP, KAFKA_API_KEY, KAFKA_API_SECRET, TOPIC_COMMANDS,
)

_throttled     = {}          # {transformer_id: throttle_until_ts}
_throttled_lock = threading.Lock()
THROTTLE_TTL_SECONDS = 90

def _consume_loop(consumer):
    print("[consumer] listening for throttle commands…")
    while True:
        msg = consumer.poll(1.0)
        if msg is None or msg.error():
            continue
        try:
            data = json.loads(msg.value().decode("utf-8"))
        except Exception:
            continue
        tx_id  = data.get("transformer_id")
        action = data.get("action")
        if tx_id and action == "throttle":
            factor = float(data.get("throttle_factor", 0.5))
            with _throttled_lock:
                _throttled[tx_id] = {
                    "until":  time.time() + THROTTLE_TTL_SECONDS,
                    "factor": factor,
                }
            print(f"[consumer] THROTTLE {tx_id} → factor {factor}")

def start_command_consumer():
    consumer = Consumer({
        "bootstrap.servers": KAFKA_BOOTSTRAP,
        "security.protocol": "SASL_SSL",
        "sasl.mechanisms":   "PLAIN",
        "sasl.username":     KAFKA_API_KEY,
        "sasl.password":     KAFKA_API_SECRET,
        "group.id":          "simulator-throttle-consumer",
        "auto.offset.reset": "latest",
    })
    consumer.subscribe([TOPIC_COMMANDS])
    t = threading.Thread(target=_consume_loop, args=(consumer,), daemon=True)
    t.start()

def throttle_factor(transformer_id):
    """Returns 1.0 (no throttle) or the throttle factor for this transformer."""
    with _throttled_lock:
        entry = _throttled.get(transformer_id)
        if entry and time.time() < entry["until"]:
            return entry["factor"]
        # expired — clean up
        if entry:
            del _throttled[transformer_id]
    return 1.0

def throttled_transformer_count():
    now = time.time()
    with _throttled_lock:
        return sum(1 for e in _throttled.values() if now < e["until"])