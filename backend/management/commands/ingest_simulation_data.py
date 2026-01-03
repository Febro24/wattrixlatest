"""
Django management command to ingest simulation data.
"""
from django.core.management.base import BaseCommand
from backend.services.simulation_ingestion import ingest_simulation_data


class Command(BaseCommand):
    help = 'Ingest simulation data from JSON file'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Path to simulation JSON file')
        parser.add_argument(
            '--create-prosumers',
            action='store_true',
            help='Create prosumer records if they do not exist'
        )

    def handle(self, *args, **options):
        json_file = options['json_file']
        create_prosumers = options.get('create_prosumers', False)

        self.stdout.write(f'Ingesting simulation data from {json_file}...')
        
        stats = ingest_simulation_data(json_file, create_prosumers=create_prosumers)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nIngestion complete!\n'
                f'  Processed: {stats["processed"]}\n'
                f'  Created: {stats["created"]}\n'
                f'  Updated: {stats["updated"]}\n'
                f'  Errors: {stats["errors"]}\n'
                f'  Skipped: {stats["skipped"]}'
            )
        )

