# Generated manually for ProsumerSimulation model

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('energy_trading', '0003_wallet_wallettransaction_transaction_co2_saved_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='ProsumerSimulation',
            fields=[
                ('prosumer', models.OneToOneField(
                    on_delete=django.db.models.deletion.CASCADE,
                    primary_key=True,
                    related_name='simulation',
                    serialize=False,
                    to='energy_trading.prosumer',
                )),
                ('energy_production', models.DecimalField(
                    decimal_places=3,
                    default=0,
                    help_text='Energy production in kWh (editable by prosumer)',
                    max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)],
                )),
                ('energy_consumption', models.DecimalField(
                    decimal_places=3,
                    default=0,
                    help_text='Energy consumption in kWh (editable by prosumer)',
                    max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)],
                )),
                ('battery_level', models.DecimalField(
                    decimal_places=3,
                    default=0,
                    help_text='Battery level in kWh (editable by prosumer)',
                    max_digits=12,
                    validators=[django.core.validators.MinValueValidator(0)],
                )),
                ('selling_price', models.DecimalField(
                    decimal_places=0,
                    default=0,
                    help_text='Selling price per kWh in wei (editable by prosumer)',
                    max_digits=20,
                    validators=[django.core.validators.MinValueValidator(0)],
                )),
                ('demand_profile', models.CharField(
                    choices=[
                        ('residential', 'Residential'),
                        ('commercial', 'Commercial'),
                        ('industrial', 'Industrial'),
                        ('energy_efficient', 'Energy Efficient'),
                        ('high_consumption', 'High Consumption'),
                    ],
                    default='residential',
                    help_text='Demand profile: residential, commercial, etc.',
                    max_length=32,
                )),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Prosumer simulation',
                'verbose_name_plural': 'Prosumer simulations',
            },
        ),
    ]
