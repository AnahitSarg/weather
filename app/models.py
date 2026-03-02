from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class WeatherRequest(Base):
    __tablename__ = "weather_requests"

    id = Column(Integer, primary_key=True, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    city_name = Column(String(100))
    request_time = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(20), default="success")

    # Связь с таблицей ответов (один запрос -> много ответов, но у нас будет 1:1)
    responses = relationship("WeatherResponse", back_populates="request", uselist=False)


class WeatherResponse(Base):
    __tablename__ = "weather_responses"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("weather_requests.id"), nullable=False, unique=True)
    temperature = Column(Float)
    humidity = Column(Integer)
    wind_speed = Column(Float)
    wind_direction = Column(Integer)
    weather_code = Column(Integer)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    raw_response = Column(Text)  # для отладки

    # Связь с таблицей запросов
    request = relationship("WeatherRequest", back_populates="responses")