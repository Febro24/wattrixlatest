from django.contrib import admin
from django.contrib import messages

from .models import Prosumer, EnergyListing, Transaction, Wallet, WalletTransaction


@admin.register(Prosumer)
class ProsumerAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "wallet_address", "blockchain_prosumer_id", "is_active")
    search_fields = ("user__username", "wallet_address")
    list_filter = ("is_active",)
    actions = ("register_selected_onchain",)

    @admin.action(description="Register selected prosumers on-chain (fill blockchain_prosumer_id)")
    def register_selected_onchain(self, request, queryset):
        from backend.apps.blockchain.services.web3_service import get_web3_service

        ws = get_web3_service()
        ok = 0
        skipped = 0
        failed = 0

        for p in queryset:
            if not p.wallet_address:
                skipped += 1
                continue

            try:
                bid = ws.get_prosumer_id(p.wallet_address)
                if not bid:
                    ws.ensure_backend_registered()
                    result = ws.register_prosumer_for(p.wallet_address, p.house_address)
                    if not result.get("success"):
                        failed += 1
                        continue
                    event_data = result.get("event_data") or {}
                    bid = event_data.get("prosumerId") or ws.get_prosumer_id(p.wallet_address)

                if bid and p.blockchain_prosumer_id != bid:
                    p.blockchain_prosumer_id = bid
                    p.save(update_fields=["blockchain_prosumer_id", "updated_at"])
                ok += 1
            except Exception:
                failed += 1

        if ok:
            self.message_user(request, f"Registered/updated {ok} prosumer(s) on-chain.", level=messages.SUCCESS)
        if skipped:
            self.message_user(request, f"Skipped {skipped} prosumer(s) with no wallet_address.", level=messages.WARNING)
        if failed:
            self.message_user(request, f"Failed to register {failed} prosumer(s). Check server logs for details.", level=messages.ERROR)


@admin.register(EnergyListing)
class EnergyListingAdmin(admin.ModelAdmin):
    list_display = ("id", "prosumer", "energy_amount", "price_per_kwh", "is_active", "blockchain_listing_id")
    list_filter = ("is_active",)
    search_fields = ("prosumer__user__username",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "trade_id", "buyer", "seller", "energy_amount", "total_price", "timestamp")
    search_fields = ("trade_id", "buyer__user__username", "seller__user__username")


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "token_balance")
    search_fields = ("user__username",)


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "wallet", "amount", "transaction_type", "timestamp")
    list_filter = ("transaction_type",)
    search_fields = ("wallet__user__username",)

