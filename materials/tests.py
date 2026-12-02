from django.test import TestCase

from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from  materials.models import Course, Lesson, Subscription
from  users.models import User

# Create your tests here.

class MaterialsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create(email='testuser@mail.ru')
        self.course = Course.objects.create(name='Тестовый курс', owner=self.user)
        self.other_user = User.objects.create(email='testuser2@mail.ru')
        self.moder = User.objects.create(email='testadmin@mail.ru')
        moder_group = Group.objects.create(name='moders')
        self.moder.groups.add(moder_group)
        self.lesson = Lesson.objects.create(name='Тестовый урок', course=self.course, owner=self.user)
        self.client.force_authenticate(user=self.user)

    def test_create_lesson(self):
        """ Тестирование создания урока """
        url = reverse('materials:LessonCreate')
        data = {'name': 'Новый урок', 'course': self.course.pk, 'video': 'https://youtube.com'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_lesson_create_invalid_url(self):
        """ Тестирование валидатора ссылок """
        url = reverse('materials:LessonCreate')
        data = {'name': 'Урок со сторонней ссылкой', 'course': self.course.pk, 'video': 'https://rutube.ru'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_lesson_retrieve(self):
        """ Тест на просмотр урока """
        url = reverse('materials:LessonRetrieve', kwargs={'pk': self.lesson.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_lesson_update(self):
        """ Тест на изменение урока """
        url = reverse('materials:LessonUpdate', kwargs={'pk': self.lesson.pk})
        response = self.client.patch(url, {'name': 'Новое название'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_lesson_delete(self):
        """ Тест на удаление урока """
        url = reverse('materials:LessonDelete', kwargs={'pk': self.lesson.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_lesson_permissions(self):
        url = reverse('materials:LessonRetrieve', kwargs={'pk': self.lesson.pk})
        self.client.force_authenticate(user=self.other_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(user=self.moder)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_subscription(self):
        url = reverse('materials:Subscription')
        response = self.client.post(url, {'course_id': self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['message'], 'подписка добавлена')
        response = self.client.post(url, {'course_id': self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['message'], 'подписка удалена')