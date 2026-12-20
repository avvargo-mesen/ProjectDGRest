from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from materials.models import Course, Subscription


@shared_task
def send_course_update_email(course_id):
    course = Course.objects.get(id=course_id)
    subscriptions = Subscription.objects.filter(course=course)
    emails = []
    for subscription in subscriptions:
        emails.append(subscription.user.email)
    if emails:
        send_mail(f'Обновление курса "{course.name}"', f'Материалы курса "{course.name}" были обновлены.',
                  settings.DEFAULT_FROM_EMAIL, emails)
