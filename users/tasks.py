from celery import shared_task
from django.utils import timezone
from users.models import User
from datetime import timedelta

@shared_task
def block_inactive_users():
    time = timezone.now() - timedelta(days=30)
    inactive_users = User.objects.filter(last_login__lt = time, is_active = True)
    inactive_users.update(is_active = False)