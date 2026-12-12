import json
from confluent_kafka import Producer
from config import KAFKA_BOOTSTRAP, KAFKA_API_KEY, KAFKA_API_SECRET

_producer = None

def get_producer():
    global _producer
    if _producer is None:
        _producer = Producer({
            "bootstrap.servers":  "pkc-619z3.us-east1.gcp.confluent.cloud:9092",
            "security.protocol":  "SASL_SSL",
            "sasl.mechanisms":    "PLAIN",
            "sasl.username":      "TWGQZR3YJZMZATSP",
            "sasl.password":      "cfltF6at72WXn0hMReEqH+bSf8fTNwIXgiIcEAx4n5g9GA5scDu3KsqZE1ozDmZg",
            "linger.ms":          20,
            "compression.type":   "snappy",
            "enable.idempotence": True,
        })
    return _producer

def send(topic, key, event):
    get_producer().produce(
        topic,
        key=key.encode("utf-8"),
        value=json.dumps(event).encode("utf-8"),
    )

def flush():
    get_producer().flush(timeout=10)