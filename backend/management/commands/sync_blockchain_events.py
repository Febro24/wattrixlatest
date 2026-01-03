"""
Django management command to sync blockchain events.
"""
from django.core.management.base import BaseCommand
from backend.apps.blockchain.services.event_listener import sync_blockchain_events


class Command(BaseCommand):
    help = 'Sync blockchain events to database'

    def handle(self, *args, **options):
        self.stdout.write('Syncing blockchain events...')
        
        try:
            sync_blockchain_events()
            self.stdout.write(self.style.SUCCESS('Blockchain events synced successfully'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error syncing events: {e}'))

