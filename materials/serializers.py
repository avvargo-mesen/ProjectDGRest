from rest_framework import serializers
from rest_framework.serializers import ModelSerializer

from materials.models import Course, Lesson, Subscription
from materials.validators import validate_youtube_url

class LessonSerializer(ModelSerializer):
    video = serializers.CharField(validators=[validate_youtube_url], required=False, allow_null=True, allow_blank=True)
    class Meta:
        model = Lesson
        fields = '__all__'


class CourseSerializer(ModelSerializer):
    lessons_count = serializers.SerializerMethodField()
    is_subscribed = serializers.SerializerMethodField()
    lesson_set = LessonSerializer(many=True, read_only=True)

    class Meta:
         model = Course
         fields = '__all__'

    def get_lessons_count(self, obj):
        return obj.lesson_set.count()

    def get_is_subscribed(self, obj):
        request = self.context.get('request')
        if request is not None and request.user.is_authenticated:
            return Subscription.objects.filter(user=request.user, course=obj).exists()
        else:
            return False





