from django.db import models
from .managers import StandingsManager


class Season(models.Model):
    name = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name


class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Match(models.Model):
    RESULT_HOME = 'H'
    RESULT_AWAY = 'A'
    RESULT_DRAW = 'D'
    RESULT_CHOICES = [
        (RESULT_HOME, 'Home Win'),
        (RESULT_AWAY, 'Away Win'),
        (RESULT_DRAW, 'Draw'),
    ]

    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name='matches')
    div = models.CharField(max_length=10)
    date = models.DateField(db_index=True)
    home_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='home_matches')
    away_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='away_matches')

    full_time_home_goals = models.PositiveSmallIntegerField()
    full_time_away_goals = models.PositiveSmallIntegerField()
    full_time_result = models.CharField(max_length=1, choices=RESULT_CHOICES)

    half_time_home_goals = models.PositiveSmallIntegerField(null=True, blank=True)
    half_time_away_goals = models.PositiveSmallIntegerField(null=True, blank=True)
    half_time_result = models.CharField(max_length=1, null=True, blank=True)

    referee = models.CharField(max_length=100, null=True, blank=True)

    home_shots = models.PositiveSmallIntegerField(null=True, blank=True)
    away_shots = models.PositiveSmallIntegerField(null=True, blank=True)
    home_shots_on_target = models.PositiveSmallIntegerField(null=True, blank=True)
    away_shots_on_target = models.PositiveSmallIntegerField(null=True, blank=True)
    home_fouls = models.PositiveSmallIntegerField(null=True, blank=True)
    away_fouls = models.PositiveSmallIntegerField(null=True, blank=True)
    home_corners = models.PositiveSmallIntegerField(null=True, blank=True)
    away_corners = models.PositiveSmallIntegerField(null=True, blank=True)
    home_yellow_cards = models.PositiveSmallIntegerField(null=True, blank=True)
    away_yellow_cards = models.PositiveSmallIntegerField(null=True, blank=True)
    home_red_cards = models.PositiveSmallIntegerField(null=True, blank=True)
    away_red_cards = models.PositiveSmallIntegerField(null=True, blank=True)

    objects = models.Manager()
    standings = StandingsManager()

    class Meta:
        unique_together = [['date', 'home_team', 'away_team']]
        ordering = ['date']

    def __str__(self):
        return f"{self.home_team} vs {self.away_team} ({self.date})"