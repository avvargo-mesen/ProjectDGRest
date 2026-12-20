from django.urls import path

from materials.apps import MaterialsConfig
from rest_framework.routers import DefaultRouter

from materials.views import CourseViewSet, LessonCreateAPIView, LessonListAPIView, LessonRetrieveAPIView, \
    LessonUpdateAPIView, LessonDestroyAPIView, SubscriptionAPIView

app_name = MaterialsConfig.name

router = DefaultRouter()
router.register(r'course', CourseViewSet, basename='course')

urlpatterns = [
                  path("lesson/create/", LessonCreateAPIView.as_view(), name='LessonCreate'),
                  path("lesson/", LessonListAPIView.as_view(), name='LessonList'),
                  path("lesson/<int:pk>/", LessonRetrieveAPIView.as_view(), name='LessonRetrieve'),
                  path("lesson/update/<int:pk>/", LessonUpdateAPIView.as_view(), name='LessonUpdate'),
                  path("lesson/delete/<int:pk>/", LessonDestroyAPIView.as_view(), name='LessonDelete'),
                  path("subscription/", SubscriptionAPIView.as_view(), name='Subscription'),
              ] + router.urls
