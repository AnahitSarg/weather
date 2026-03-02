Weather


Сервис для автоматического сбора данных о погоде с Open-Meteo API.

# Функциональность
- Периодический опрос API (каждые N минут)
- Сбор данных для Москвы, Санкт-Петербурга и Новосибирска
- Сохранение в PostgreSQL (две связанные таблицы)
- Логирование ошибок и таймаутов
- Docker-контейнеризация

# Описание

Сервис каждые N минут запрашивает погоду с публичного API Open-Meteo для трёх городов России:
- Москва
- Санкт-Петербург
- Новосибирск
Данные сохраняются в PostgreSQL в две связанные таблицы:
- weather_requests - информация о запросах
- weather_responses - полученные данные о погоде

Логирование ошибок и таймаутов сохраняется в файл logs/weather_service.log.


# Быстрый старт

# Требования
- Docker и Docker Compose
- Git

# Запуск

# 1. Клонировать репозиторий
git clone <url>
cd weather

# 2. Создать .env файл
cp .env.example .env

# 3. Запустить сервисы
docker-compose up -d --build

# 4. Посмотреть логи
docker-compose logs -f


# Пример .env файла
DB_HOST=postgres
DB_PORT=5432
DB_NAME=weather_db
DB_USER=weather_user
DB_PASSWORD=your_password_here

FETCH_INTERVAL_MINUTES=5
LOG_LEVEL=INFO


# Пояснение переменных:

DB_HOST - хост PostgreSQL (в docker-compose имя сервиса)
DB_PORT - порт PostgreSQL
DB_NAME - имя базы данных
DB_USER - пользователь БД
DB_PASSWORD - пароль пользователя
FETCH_INTERVAL_MINUTES - интервал опроса API в минутах
LOG_LEVEL - уровень логирования (INFO, DEBUG, ERROR)


# Подключиться к БД
docker exec -it weather_db psql -U weather_user -d weather_db


# SQL запрос с JOIN
-- Выгрузка истории запросов погоды с JOIN двух таблиц
SELECT 
    wr.id AS "ID запроса",
    wr.city_name AS "Город",
    TO_CHAR(wr.request_time, 'DD.MM.YYYY HH24:MI:SS') AS "Время запроса",
    wr.status AS "Статус",
    wresp.temperature AS "Температура (°C)",
    wresp.humidity AS "Влажность (%)",
    wresp.wind_speed AS "Скорость ветра (км/ч)",
    wresp.weather_code AS "Код погоды",
    TO_CHAR(wresp.timestamp, 'HH24:MI:SS') AS "Время ответа"
FROM 
    weather_requests wr
LEFT JOIN 
    weather_responses wresp ON wr.id = wresp.request_id
WHERE 
    wr.request_time >= NOW() - INTERVAL '1 day'  -- последние 24 часа
ORDER BY 
    wr.request_time DESC
LIMIT 20;