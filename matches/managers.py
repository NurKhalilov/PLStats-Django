import logging
from django.db import models
from django.db.models import Sum, Count, Case, When, IntegerField, Q

logger = logging.getLogger(__name__)


class StandingsManager(models.Manager):
    def get_standings(self, season):
        qs = self.filter(season__name=season)

        home_stats = (
            qs.values('home_team__name')
            .annotate(
                played=Count('id'),
                won=Sum(Case(When(full_time_result='H', then=1), default=0, output_field=IntegerField())),
                drawn=Sum(Case(When(full_time_result='D', then=1), default=0, output_field=IntegerField())),
                lost=Sum(Case(When(full_time_result='A', then=1), default=0, output_field=IntegerField())),
                goals_for=Sum('full_time_home_goals'),
                goals_against=Sum('full_time_away_goals'),
            )
        )

        away_stats = (
            qs.values('away_team__name')
            .annotate(
                played=Count('id'),
                won=Sum(Case(When(full_time_result='A', then=1), default=0, output_field=IntegerField())),
                drawn=Sum(Case(When(full_time_result='D', then=1), default=0, output_field=IntegerField())),
                lost=Sum(Case(When(full_time_result='H', then=1), default=0, output_field=IntegerField())),
                goals_for=Sum('full_time_away_goals'),
                goals_against=Sum('full_time_home_goals'),
            )
        )

        stats = {}

        for row in home_stats:
            team = row['home_team__name']
            stats[team] = {
                'team': team,
                'matches_played': row['played'],
                'wins': row['won'],
                'draws': row['drawn'],
                'losses': row['lost'],
                'goals_for': row['goals_for'],
                'goals_against': row['goals_against'],
            }

        for row in away_stats:
            team = row['away_team__name']
            if team in stats:
                stats[team]['matches_played'] += row['played']
                stats[team]['wins'] += row['won']
                stats[team]['draws'] += row['drawn']
                stats[team]['losses'] += row['lost']
                stats[team]['goals_for'] += row['goals_for']
                stats[team]['goals_against'] += row['goals_against']
            else:
                stats[team] = {
                    'team': team,
                    'matches_played': row['played'],
                    'wins': row['won'],
                    'draws': row['drawn'],
                    'losses': row['lost'],
                    'goals_for': row['goals_for'],
                    'goals_against': row['goals_against'],
                }

        for team_data in stats.values():
            team_data['goal_difference'] = team_data['goals_for'] - team_data['goals_against']
            team_data['points'] = team_data['wins'] * 3 + team_data['draws']

        form_map = self._get_last_five(qs, list(stats.keys()))
        for team, form in form_map.items():
            if team in stats:
                stats[team]['form'] = form

        standings = sorted(
            stats.values(),
            key=lambda x: (-x['points'], -x['goal_difference'], -x['goals_for']),
        )

        for i, entry in enumerate(standings, 1):
            entry['position'] = i

        return standings

    @staticmethod
    def _get_last_five(qs, teams):
        recent_matches = list(
            qs.filter(Q(home_team__name__in=teams) | Q(away_team__name__in=teams))
            .order_by('-date', '-id')
            .values('id', 'home_team__name', 'away_team__name', 'full_time_result')
        )

        home_result_map = {'H': 'W', 'A': 'L', 'D': 'D'}
        away_result_map = {'A': 'W', 'H': 'L', 'D': 'D'}

        result = {}
        for team in teams:
            team_matches = [
                m for m in recent_matches
                if m['home_team__name'] == team or m['away_team__name'] == team
            ][:5]

            form = []
            for m in reversed(team_matches):
                if m['home_team__name'] == team:
                    form.append(home_result_map[m['full_time_result']])
                else:
                    form.append(away_result_map[m['full_time_result']])

            result[team] = form

        return result