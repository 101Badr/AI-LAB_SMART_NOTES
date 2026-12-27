from django.conf import settings


def ai_mode(request):
    return {"offline": settings.AI_PRACTICE_MODE}
