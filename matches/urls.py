from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MatchViewSet, StandingsView, SeasonViewSet, TeamViewSet, CSVUploadView

router = DefaultRouter()
router.register('matches', MatchViewSet, basename='match')
router.register('seasons', SeasonViewSet, basename='season')
router.register('teams', TeamViewSet, basename='team')

urlpatterns = [
    path('', include(router.urls)),
    path('standings/', StandingsView.as_view(), name='standings'),
    path('upload/', CSVUploadView.as_view(), name='csv-upload'),
]