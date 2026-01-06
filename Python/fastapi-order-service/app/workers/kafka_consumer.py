from kafka import KafkaConsumer
from app.config import settings
import json

consumer = KafkaConsumer(
    'order_events',
    bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
    auto_offset_reset='earliest',
    enable_auto_commit=True,
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

def consume_order_events():
    for message in consumer:
        print(f"Received event: {message.value}")

# You'd typically run this in a separate thread or process.
# consume_order_events()
