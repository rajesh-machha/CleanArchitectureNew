from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/orders_db"
    JWT_SECRET: str = "your-secret-key"
    AWS_ACCESS_KEY: str = "your-access-key"
    AWS_SECRET_KEY: str = "your-secret-key"
    AWS_REGION: str = "us-east-1"
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    REDIS_URL: str = "redis://localhost:6379"

settings = Settings()
