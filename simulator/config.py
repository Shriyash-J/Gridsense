import os
from dotenv import load_dotenv

load_dotenv()

KAFKA_BOOTSTRAP  = os.getenv("KAFKA_BOOTSTRAP")
KAFKA_API_KEY    = os.getenv("KAFKA_API_KEY")
KAFKA_API_SECRET = os.getenv("KAFKA_API_SECRET")

TOPIC_METER        = "meter_reading"
TOPIC_CHARGER      = "charger_event"
TOPIC_COMMANDS = "charger_commands"

NUM_FEEDERS        = 20
NUM_TRANSFORMERS   = 200
NUM_METERS         = 20_000
METERS_PER_TX      = NUM_METERS // NUM_TRANSFORMERS   # 100

DEMO_TRANSFORMER_ID = "TX-KHARGHAR-07"

# Emission rate — start LOW in dev, raise for demo
METER_BATCH_PER_TICK   = 200     # events per 15s batch per loop
METER_TICK_SECONDS     = 15
CHARGER_BATCH_PER_TICK = 20