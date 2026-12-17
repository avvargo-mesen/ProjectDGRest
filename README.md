Платформа онлайн-обучения

Бэкенд-приложение для платформы онлайн-обучения на базе Django REST Framework с поддержкой авторизации, 
оплаты курсов, документации Swagger / Redoc, а также фоновых и периодических задач 
(Celery + Celery Beat + Redis).

Стек технологий
- Python 3.12, Django, Django REST Framework
- PostgreSQL 16 — основная база данных
- Redis 8 — брокер сообщений для Celery
- Celery & Celery Beat — отправка уведомлений об обновлении курсов и блокировка неактивных пользователей
- Docker & Docker Compose — контейнеризация и оркестрация всех сервисов

Запуск проекта через Docker Compose
1. Подготовка окружения (установлены Docker и Docker Compose).
2. Настройка переменных окружения (на основе шаблона .env.sample)
3. Сборка и запуск контейнеров(bash docker compose up --build)
