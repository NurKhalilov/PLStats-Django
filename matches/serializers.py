from rest_framework import serializers
from .models import Match, Season, Team


class SeasonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Season
        fields = ['id', 'name']


class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['id', 'name']


class MatchListSerializer(serializers.ModelSerializer):
    season = SeasonSerializer(read_only=True)
    home_team = TeamSerializer(read_only=True)
    away_team = TeamSerializer(read_only=True)
    home_goals = serializers.IntegerField(source='full_time_home_goals')
    away_goals = serializers.IntegerField(source='full_time_away_goals')

    class Meta:
        model = Match
        fields = ['id', 'season', 'home_team', 'away_team', 'date', 'div', 'home_goals', 'away_goals']


class MatchSerializer(serializers.ModelSerializer):
    season = SeasonSerializer(read_only=True)
    home_team = TeamSerializer(read_only=True)
    away_team = TeamSerializer(read_only=True)

    class Meta:
        model = Match
        fields = '__all__'


class StandingsEntrySerializer(serializers.Serializer):
    position = serializers.IntegerField()
    team = serializers.CharField()
    matches_played = serializers.IntegerField()
    wins = serializers.IntegerField()
    draws = serializers.IntegerField()
    losses = serializers.IntegerField()
    goals_for = serializers.IntegerField()
    goals_against = serializers.IntegerField()
    goal_difference = serializers.IntegerField()
    points = serializers.IntegerField()
    form = serializers.ListField(child=serializers.CharField(max_length=1))