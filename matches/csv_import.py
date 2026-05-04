import csv
import io
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def import_from_fileobj(fileobj, season_name):
    """
    Parse a text-mode CSV file-like object and bulk-create Match rows.
    Returns (created_count, skipped_count).
    """
    from .models import Match, Season, Team

    season, _ = Season.objects.get_or_create(name=season_name)
    team_cache = {}

    def get_team(name):
        if name not in team_cache:
            team_cache[name], _ = Team.objects.get_or_create(name=name)
        return team_cache[name]

    matches = []
    errors = 0

    reader = csv.DictReader(fileobj)
    for lineno, row in enumerate(reader, start=2):
        try:
            matches.append(_parse_row(row, season, get_team))
        except Exception as exc:
            logger.warning('Row %d skipped: %s — %r', lineno, exc, row)
            errors += 1

    created = Match.objects.bulk_create(matches, ignore_conflicts=True)
    return len(created), errors


def _parse_row(row, season, get_team):
    from .models import Match

    raw_date = row['Date'].strip()
    for fmt in ('%d/%m/%y', '%d/%m/%Y'):
        try:
            date = datetime.strptime(raw_date, fmt).date()
            break
        except ValueError:
            continue
    else:
        raise ValueError(f'Unrecognised date format: {raw_date!r}')

    return Match(
        season=season,
        div=row['Div'].strip(),
        date=date,
        home_team=get_team(row['HomeTeam'].strip()),
        away_team=get_team(row['AwayTeam'].strip()),
        full_time_home_goals=int(row['FTHG']),
        full_time_away_goals=int(row['FTAG']),
        full_time_result=row['FTR'].strip(),
        half_time_home_goals=_int(row.get('HTHG')),
        half_time_away_goals=_int(row.get('HTAG')),
        half_time_result=row.get('HTR', '').strip() or None,
        referee=row.get('Referee', '').strip() or None,
        home_shots=_int(row.get('HS')),
        away_shots=_int(row.get('AS')),
        home_shots_on_target=_int(row.get('HST')),
        away_shots_on_target=_int(row.get('AST')),
        home_fouls=_int(row.get('HF')),
        away_fouls=_int(row.get('AF')),
        home_corners=_int(row.get('HC')),
        away_corners=_int(row.get('AC')),
        home_yellow_cards=_int(row.get('HY')),
        away_yellow_cards=_int(row.get('AY')),
        home_red_cards=_int(row.get('HR')),
        away_red_cards=_int(row.get('AR')),
    )


def _int(value):
    if value is None or str(value).strip() == '':
        return None
    return int(value)