import time
import logging
import schedule
from app.database import init_db, SessionLocal
from app.models import WeatherRequest, WeatherResponse
from app.weather_api import WeatherAPI
from app.config import Config

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/weather_service.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def fetch_and_save_weather():
    """Основная функция: запрос API и сохранение в БД"""
    logger.info("Начало цикла сбора погоды")

    db = SessionLocal()

    try:
        for city_name, coords in WeatherAPI.CITIES.items():
            # 1. Запрашиваем данные
            weather_data = WeatherAPI.fetch_weather(
                latitude=coords["lat"],
                longitude=coords["lon"],
                city_name=city_name
            )

            # 2. Создаем запись о запросе
            weather_request = WeatherRequest(
                latitude=coords["lat"],
                longitude=coords["lon"],
                city_name=city_name,
                status="success" if weather_data else "failed"
            )
            db.add(weather_request)
            db.flush()  # получаем id запроса

            # 3. Если данные есть - сохраняем ответ
            if weather_data:
                parsed_data = WeatherAPI.parse_weather_data(weather_data)

                weather_response = WeatherResponse(
                    request_id=weather_request.id,
                    temperature=parsed_data["temperature"],
                    humidity=parsed_data["humidity"],
                    wind_speed=parsed_data["wind_speed"],
                    wind_direction=parsed_data["wind_direction"],
                    weather_code=parsed_data["weather_code"],
                    raw_response=parsed_data["raw_response"]
                )
                db.add(weather_response)
                logger.info(f"Сохранены данные для {city_name}: {parsed_data['temperature']}°C")

            db.commit()

    except Exception as e:
        logger.error(f"Ошибка в цикле сбора: {e}")
        db.rollback()
    finally:
        db.close()

    logger.info("Цикл сбора завершен")


def main():
    """Точка входа"""
    logger.info("Запуск Weather Service")

    # Инициализация БД
    try:
        init_db()
        logger.info("База данных готова")
    except Exception as e:
        logger.error(f"Не удалось инициализировать БД: {e}")
        return

    # Первый запуск
    fetch_and_save_weather()

    # Планирование периодических запусков
    interval = Config.FETCH_INTERVAL
    schedule.every(interval).minutes.do(fetch_and_save_weather)
    logger.info(f"Запланирован сбор каждые {interval} минут")

    # Бесконечный цикл
    while True:
        try:
            schedule.run_pending()
            time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Сервис остановлен пользователем")
            break
        except Exception as e:
            logger.error(f"Ошибка в основном цикле: {e}")
            time.sleep(60)


if __name__ == "__main__":
    main()