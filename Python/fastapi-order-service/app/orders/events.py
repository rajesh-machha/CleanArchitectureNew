from kafka import KafkaProducer
from app.config import settings
import json

producer = KafkaProducer(
    bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

def publish_order_event(event_type: str, order_data: dict):
    producer.send('order_events', value={"event_type": event_type, "order_data": order_data})
    producer.flush()
