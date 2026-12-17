from django.shortcuts import render
from rest_framework import generics, viewsets
from materials.serializers import CourseSerializer, LessonSerializer
from materials.models import Course, Lesson, Subscription
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsModer, IsOwner
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from materials.paginators import MaterialsPaginator
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from materials.tasks import send_course_update_email
from django.utils import timezone
from datetime import timedelta

# Create your views here.

class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer
    queryset = Course.objects.all()
    pagination_class = MaterialsPaginator

    def get_permissions(self):
         if self.action in ['create']:
             self.permission_classes = [IsAuthenticated, ~IsModer]
         elif self.action in ['destroy']:
             self.permission_classes = [IsAuthenticated, IsOwner]
         elif self.action in ['retrieve', 'update', 'partial_update']:
            self.permission_classes = [IsAuthenticated,  IsModer | IsOwner]
         elif self.action in ['list']:
            self.permission_classes = [IsAuthenticated]
         return [permission() for permission in self.permission_classes]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        course = self.get_object()
        last_updated = course.updated_at
        course = serializer.save()
        if timezone.now() - last_updated > timedelta(hours=4):
            send_course_update_email.delay(course.id)

    def get_queryset(self):
        if self.request.user.groups.filter(name='moders').exists():
            return Course.objects.all()
        else:
            return Course.objects.filter(owner = self.request.user)


class LessonCreateAPIView(generics.CreateAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, ~IsModer]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class LessonListAPIView(generics.ListAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = MaterialsPaginator

    def get_queryset(self):
        if self.request.user.groups.filter(name='moders').exists():
            return Lesson.objects.all()
        else:
            return Lesson.objects.filter(owner = self.request.user)

class LessonRetrieveAPIView(generics.RetrieveAPIView):
    serializer_class = LessonSerializer
    queryset = Lesson.objects.all()
    permission_classes = [IsAuthenticated,  IsModer | IsOwner]

class LessonUpdateAPIView(generics.UpdateAPIView):
    serializer_class = LessonSerializer
    queryset = Lesson.objects.all()
    permission_classes = [IsAuthenticated,  IsModer | IsOwner]

class LessonDestroyAPIView(generics.DestroyAPIView):
    queryset = Lesson.objects.all()
    permission_classes = [IsAuthenticated, IsOwner]
    serializer_class = LessonSerializer

class SubscriptionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['course_id'],
            properties={
                'course_id': openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description='ID курса',
                    example=1
                ),
            },
        ),
        responses={
            200: openapi.Response('Подписка добавлена или удалена'),
            404: openapi.Response('Курс не найден'),
        })
    def post(self, request, *args, **kwargs):
        user = request.user
        course_id = request.data.get('course_id')
        course_item = get_object_or_404(Course, pk=course_id)
        subs_item = Subscription.objects.filter(user=user,course=course_item)
        if subs_item.exists():
            subs_item.delete()
            message = 'подписка удалена'
        else:
            Subscription.objects.create(user=user,course=course_item)
            message = 'подписка добавлена'
        return Response({"message": message})


