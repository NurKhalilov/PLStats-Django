import io
import re

from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.filters import OrderingFilter
from rest_framework.parsers import MultiPartParser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import serializers as drf_serializers
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, inline_serializer
from drf_spectacular.types import OpenApiTypes

from .models import Match, Season, Team
from .serializers import MatchSerializer, MatchListSerializer, StandingsEntrySerializer, SeasonSerializer, TeamSerializer
from .filters import MatchFilter
from .csv_import import import_from_fileobj

SEASON_RE = re.compile(r'^\d{4}-\d{2}$')


@extend_schema_view(
    list=extend_schema(tags=['Stats']),
    retrieve=extend_schema(exclude=True),
)
class SeasonViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Season.objects.all().order_by('name')
    serializer_class = SeasonSerializer


@extend_schema_view(
    list=extend_schema(tags=['Stats']),
    retrieve=extend_schema(exclude=True),
)
class TeamViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Team.objects.all().order_by('name')
    serializer_class = TeamSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ['name']


@extend_schema_view(
    list=extend_schema(tags=['Stats']),
    retrieve=extend_schema(tags=['Stats']),
)
class MatchViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Match.objects.select_related('season', 'home_team', 'away_team').all()
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = MatchFilter
    ordering_fields = ['date', 'home_team__name', 'away_team__name', 'season__name']
    ordering = ['date']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return MatchSerializer
        return MatchListSerializer


_error_response = inline_serializer(
    name='ErrorResponse',
    fields={'error': drf_serializers.CharField()},
)


@extend_schema(
    tags=['Stats'],
    summary='League standings',
    description=(
        'Returns the full league table for a given season, ordered by '
        'points → goal difference → goals scored. '
        'Form shows the last 5 results oldest→newest (W/D/L).'
    ),
    parameters=[
        OpenApiParameter(
            name='season',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Season in YYYY-YY format (e.g. 2018-19)',
        ),
    ],
    responses={
        200: StandingsEntrySerializer(many=True),
        400: _error_response,
        404: _error_response,
    },
)
class StandingsView(APIView):

    def get(self, request):
        season = request.query_params.get('season')

        if not season:
            return Response(
                {'error': 'season query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not SEASON_RE.match(season):
            return Response(
                {'error': f'Malformed season "{season}". Expected format: YYYY-YY (e.g. 2018-19)'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not Season.objects.filter(name=season).exists():
            return Response(
                {'error': f'No data found for season "{season}"'},
                status=status.HTTP_404_NOT_FOUND,
            )

        standings = Match.standings.get_standings(season)
        serializer = StandingsEntrySerializer(standings, many=True)
        return Response(serializer.data)


@extend_schema(
    tags=['Stats'],
    summary='Upload season CSV',
    description=(
        'Accepts a CSV file and imports '
        'all matches for the given season. Duplicate rows are silently skipped. '
        'Malformed rows are logged and counted in the skipped field.'
    ),
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '.csv file',
                },
                'season': {
                    'type': 'string',
                    'description': 'Season label, e.g. 2018-19',
                },
            },
            'required': ['file', 'season'],
        },
    },
    responses={
        201: inline_serializer(
            name='CSVUploadResponse',
            fields={
                'season': drf_serializers.CharField(),
                'imported': drf_serializers.IntegerField(),
                'skipped': drf_serializers.IntegerField(),
            },
        ),
        400: _error_response,
    },
)
class CSVUploadView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request):
        season_name = request.data.get('season', '').strip()
        csv_file = request.FILES.get('file')

        if not season_name:
            return Response(
                {'error': 'season field is required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not SEASON_RE.match(season_name):
            return Response(
                {'error': f'Malformed season "{season_name}". Expected format: YYYY-YY (e.g. 2018-19)'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not csv_file:
            return Response(
                {'error': 'file field is required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not csv_file.name.endswith('.csv'):
            return Response(
                {'error': 'Uploaded file must be a .csv file'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        text_file = io.TextIOWrapper(csv_file.file, encoding='utf-8')
        created, skipped = import_from_fileobj(text_file, season_name)

        return Response(
            {
                'season': season_name,
                'imported': created,
                'skipped': skipped,
            },
            status=status.HTTP_201_CREATED,
        )