import requests
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class WeatherAPI:
    """Класс для работы с Open-Meteo API"""

    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    # Координаты городов России
    CITIES = {
        "Moscow": {"lat": 55.7558, "lon": 37.6176},
        "Saint Petersburg": {"lat": 59.9343, "lon": 30.3351},
        "Novosibirsk": {"lat": 55.0084, "lon": 82.9357}
    }

    @classmethod
    def fetch_weather(cls, latitude: float, longitude: float, city_name: str = "Unknown") -> Optional[Dict[str, Any]]:
        """
        Получение данных о погоде
        """
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": True,
            "hourly": "temperature_2m,relativehumidity_2m,windspeed_10m",
            "timezone": "auto"
        }

        try:
            logger.info(f"Запрос погоды для {city_name} ({latitude}, {longitude})")

            response = requests.get(
                cls.BASE_URL,
                params=params,
                timeout=10  # таймаут 10 секунд
            )
            response.raise_for_status()

            data = response.json()
            logger.info(f"Данные получены для {city_name}")

            return {
                "city": city_name,
                "latitude": latitude,
                "longitude": longitude,
                "current_weather": data.get("current_weather", {}),
                "hourly": data.get("hourly", {}),
                "raw_response": str(data)[:500]
            }

        except requests.exceptions.Timeout:
            logger.error(f"Таймаут при запросе для {city_name}")
            return None
        except requests.exceptions.ConnectionError:
            logger.error(f"Ошибка подключения для {city_name}")
            return None
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP ошибка {e.response.status_code} для {city_name}")
            return None
        except Exception as e:
            logger.error(f"Неожиданная ошибка для {city_name}: {e}")
            return None

    @classmethod
    def parse_weather_data(cls, weather_data: Dict[str, Any]) -> Dict[str, Any]:
        """Преобразование данных для сохранения в БД"""
        current = weather_data.get("current_weather", {})
        hourly = weather_data.get("hourly", {})

        return {
            "temperature": current.get("temperature"),
            "humidity": hourly.get("relativehumidity_2m", [None])[0] if hourly.get("relativehumidity_2m") else None,
            "wind_speed": current.get("windspeed"),
            "wind_direction": current.get("winddirection"),
            "weather_code": current.get("weathercode"),
            "raw_response": weather_data.get("raw_response")
        }