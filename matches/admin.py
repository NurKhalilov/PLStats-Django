from django.contrib import admin
from .models import Match, Season, Team


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['date', 'season', 'home_team', 'full_time_home_goals',
                    'full_time_away_goals', 'away_team', 'full_time_result']
    list_filter = ['season', 'full_time_result']
    search_fields = ['home_team__name', 'away_team__name', 'referee']
    ordering = ['-date']