import django_filters
from .models import Match


class MatchFilter(django_filters.FilterSet):
    season = django_filters.CharFilter(field_name='season__name', lookup_expr='iexact')
    season_id = django_filters.NumberFilter(field_name='season_id')
    home_team = django_filters.CharFilter(field_name='home_team__name', lookup_expr='icontains')
    home_team_id = django_filters.NumberFilter(field_name='home_team_id')
    away_team = django_filters.CharFilter(field_name='away_team__name', lookup_expr='icontains')
    away_team_id = django_filters.NumberFilter(field_name='away_team_id')
    date_from = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='date', lookup_expr='lte')
    referee = django_filters.CharFilter(lookup_expr='icontains')

    class Meta:
        model = Match
        fields = [
            'season', 'season_id',
            'home_team', 'home_team_id',
            'away_team', 'away_team_id',
            'date_from', 'date_to',
            'referee',
        ]