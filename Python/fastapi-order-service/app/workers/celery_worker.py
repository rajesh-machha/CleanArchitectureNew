from celery import Celery
from app.config import settings

celery_app = Celery(
    'tasks',
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

@celery_app.task
def process_order(order_id: int):
    # Placeholder for order processing logic.
    print(f"Processing order {order_id}")
