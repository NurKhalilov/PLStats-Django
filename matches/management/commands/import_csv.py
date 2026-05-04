import logging
from django.core.management.base import BaseCommand
from matches.csv_import import import_from_fileobj

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Import matches from a CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')
        parser.add_argument('--season', type=str, required=True, help='Season label, e.g. 2018-19')

    def handle(self, *args, **options):
        with open(options['csv_file'], newline='', encoding='utf-8') as f:
            created, errors = import_from_fileobj(f, options['season'])

        self.stdout.write(
            self.style.SUCCESS(
                f'Imported {created} matches. Skipped {errors} rows as they are malformed or exist.'
            )
        )