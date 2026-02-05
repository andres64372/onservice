from django.urls import include, path
from rest_framework import routers

from .views import JourneyViewSet

app_name = "journeys"

router = routers.DefaultRouter()

router.register(r'', JourneyViewSet)

urlpatterns = [
    path("", include(router.urls)),
]