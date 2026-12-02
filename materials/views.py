from django.shortcuts import render
from rest_framework import generics, viewsets
from materials.serializers import CourseSerializer, LessonSerializer
from materials.models import Course, Lesson
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsModer, IsOwner

# Create your views here.

class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer
    queryset = Course.objects.all()

    def get_permissions(self):
         if self.action in ['create']:
             self.permission_classes = [IsAuthenticated, ~IsModer]
         elif self.action in ['destroy']:
             self.permission_classes = [IsAuthenticated, ~IsModer, IsOwner]
         elif self.action in ['retrieve', 'update', 'partial_update']:
            self.permission_classes = [IsAuthenticated,  IsModer | IsOwner]
         elif self.action in ['list']:
            self.permission_classes = [IsAuthenticated]
         return [permission() for permission in self.permission_classes]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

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
    permission_classes = [IsAuthenticated, ~IsModer, IsOwner]

