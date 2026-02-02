from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FlightLogViewSet

router = DefaultRouter()
router.register(r'flights', FlightLogViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('upload/', FlightLogViewSet.as_view({'post': 'create'}), name='flight-upload'),
]
