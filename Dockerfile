FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .


# # Используем официальный образ Nginx
# FROM nginx:latest
#
# # Копируем файл конфигурации Nginx в контейнер
# COPY nginx.conf /etc/nginx/nginx.conf
#
# # Копируем статические файлы веб-сайта в директорию для обслуживания
# COPY html/ /usr/share/nginx/html/
#
# # Открываем порт 80 для HTTP-трафика
# EXPOSE 80

CMD ["sh", "-c", "python manage.py collectstatic --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:8000"]