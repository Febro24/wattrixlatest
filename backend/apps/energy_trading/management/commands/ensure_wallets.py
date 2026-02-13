"""
Django management command to ensure all users have wallets.

Creates missing wallets for users who were created before the wallet feature
or by simulation persistence (which now creates wallets, but this fixes existing data).
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from backend.apps.energy_trading.models import Wallet


class Command(BaseCommand):
    help = 'Create wallets for all users who do not have one'

    def handle(self, *args, **options):
        created = 0
        for user in User.objects.all():
            if not Wallet.objects.filter(user=user).exists():
                Wallet.objects.create(user=user, token_balance=0.0)
                created += 1
                self.stdout.write(f'  Created wallet for {user.username}')

        self.stdout.write(self.style.SUCCESS(f'\nDone. Wallets created: {created}'))
