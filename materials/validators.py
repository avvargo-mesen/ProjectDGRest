from rest_framework.serializers import ValidationError


def validate_youtube_url(value):
    if value is not None and value != "":
        if "youtube.com" not in value.lower():
            raise ValidationError("Разрешены только ссылки на youtube.com.")
