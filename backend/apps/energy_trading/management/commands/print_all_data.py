"""
Print all database data to the console.
Usage: python manage.py print_all_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from backend.apps.energy_trading.models import (
    Prosumer, EnergyData, EnergyListing, Transaction,
    Wallet, WalletTransaction, ProsumerSimulation,
)


class Command(BaseCommand):
    help = 'Print all database data to the console'

    def handle(self, *args, **options):
        self.stdout.write('\n' + '=' * 60)
        self.stdout.write(self.style.SUCCESS('WATTRIX DATABASE DUMP'))
        self.stdout.write('=' * 60)

        # Users
        users = User.objects.all()
        self.stdout.write(f'\n--- USERS ({users.count()}) ---')
        for u in users:
            self.stdout.write(f'  id={u.id} username={u.username} email={u.email}')

        # Prosumers
        prosumers = Prosumer.objects.select_related('user').all()
        self.stdout.write(f'\n--- PROSUMERS ({prosumers.count()}) ---')
        for p in prosumers:
            self.stdout.write(
                f'  id={p.id} user={p.user.username} house={p.house_address} '
                f'generated={p.total_energy_generated} consumed={p.total_energy_consumed}'
            )

        # Energy Data
        energy_data = EnergyData.objects.select_related('prosumer__user').all()
        self.stdout.write(f'\n--- ENERGY DATA ({energy_data.count()}) ---')
        for ed in energy_data[:20]:  # limit to 20 to avoid huge output
            self.stdout.write(
                f'  id={ed.id} prosumer={ed.prosumer.user.username} '
                f'ts={ed.timestamp} gen={ed.energy_generated} cons={ed.energy_consumed}'
            )
        if energy_data.count() > 20:
            self.stdout.write(f'  ... and {energy_data.count() - 20} more')

        # Listings
        listings = EnergyListing.objects.select_related('prosumer__user').all()
        self.stdout.write(f'\n--- ENERGY LISTINGS ({listings.count()}) ---')
        for l in listings:
            self.stdout.write(
                f'  id={l.id} prosumer={l.prosumer.user.username} '
                f'amount={l.energy_amount} available={l.available_amount} '
                f'price={l.price_per_kwh} active={l.is_active}'
            )

        # Transactions
        txns = Transaction.objects.select_related('buyer__user', 'seller__user').all()
        self.stdout.write(f'\n--- TRANSACTIONS ({txns.count()}) ---')
        for t in txns:
            self.stdout.write(
                f'  id={t.id} trade_id={t.trade_id} '
                f'seller={t.seller.user.username} buyer={t.buyer.user.username} '
                f'amount={t.energy_amount} kWh'
            )

        # Wallets
        wallets = Wallet.objects.select_related('user').all()
        self.stdout.write(f'\n--- WALLETS ({wallets.count()}) ---')
        for w in wallets:
            self.stdout.write(f'  id={w.id} user={w.user.username} balance={w.token_balance}')

        # Wallet Transactions
        wt = WalletTransaction.objects.select_related('wallet__user').all()
        self.stdout.write(f'\n--- WALLET TRANSACTIONS ({wt.count()}) ---')
        for t in wt:
            self.stdout.write(
                f'  id={t.id} user={t.wallet.user.username} '
                f'type={t.transaction_type} amount={t.amount}'
            )

        # Prosumer Simulations
        sims = ProsumerSimulation.objects.select_related('prosumer__user').all()
        self.stdout.write(f'\n--- PROSUMER SIMULATIONS ({sims.count()}) ---')
        for s in sims:
            self.stdout.write(
                f'  prosumer={s.prosumer.user.username} '
                f'production={s.energy_production} consumption={s.energy_consumption}'
            )

        self.stdout.write('\n' + '=' * 60 + '\n')
