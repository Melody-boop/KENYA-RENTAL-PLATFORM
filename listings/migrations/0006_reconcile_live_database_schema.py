import uuid

import django.db.models.deletion
from django.db import migrations, models


def add_missing_property_schema(apps, schema_editor):
    connection = schema_editor.connection
    rental_model = apps.get_model('listings', 'RentalHouse')
    existing_tables = set(connection.introspection.table_names())
    if rental_model._meta.db_table not in existing_tables:
        return

    with connection.cursor() as cursor:
        existing_columns = {
            column.name
            for column in connection.introspection.get_table_description(
                cursor,
                rental_model._meta.db_table,
            )
        }

    new_property_fields = (
        'street_building',
        'nearby_landmark',
        'directions',
        'bedrooms',
        'bathrooms',
        'toilets',
        'furnishing_status',
        'floor_number',
        'size_sqm',
        'parking_available',
        'amenities',
        'security_deposit',
        'availability_option',
        'available_from',
        'minimum_rental_months',
        'rental_requirements',
        'viewing_instructions',
    )
    for field_name in new_property_fields:
        field = rental_model._meta.get_field(field_name)
        if field.column not in existing_columns:
            schema_editor.add_field(rental_model, field)
            existing_columns.add(field.column)

    photo_model = apps.get_model('listings', 'RentalHousePhoto')
    if photo_model._meta.db_table not in existing_tables:
        schema_editor.create_model(photo_model)


def noop_reverse(apps, schema_editor):
    # The migration is intentionally forward-only to protect live listing data.
    pass


class Migration(migrations.Migration):
    dependencies = [
        ('listings', '0001_initial'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(add_missing_property_schema, noop_reverse),
            ],
            state_operations=[
                migrations.RemoveField(
                    model_name='mpesatransaction',
                    name='property_id',
                ),
                migrations.RemoveField(
                    model_name='mpesatransaction',
                    name='user',
                ),
                migrations.AlterField(
                    model_name='mpesatransaction',
                    name='id',
                    field=models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False),
                ),
                migrations.AddField(
                    model_name='mpesatransaction',
                    name='listing',
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='transactions',
                        to='listings.rentalhouse',
                    ),
                ),
                migrations.AddField(
                    model_name='mpesatransaction',
                    name='merchant_request_id',
                    field=models.CharField(blank=True, max_length=100, null=True),
                ),
                migrations.AlterField(
                    model_name='mpesatransaction',
                    name='checkout_request_id',
                    field=models.CharField(blank=True, max_length=100, null=True, unique=True),
                ),
                migrations.AlterField(
                    model_name='mpesatransaction',
                    name='mpesa_receipt_number',
                    field=models.CharField(blank=True, max_length=50, null=True, unique=True),
                ),
                migrations.AlterField(
                    model_name='mpesatransaction',
                    name='status',
                    field=models.CharField(
                        choices=[
                            ('pending', 'Pending'),
                            ('completed', 'Completed'),
                            ('cancelled', 'Cancelled'),
                            ('timeout', 'Timed out'),
                            ('failed', 'Failed'),
                        ],
                        default='pending',
                        max_length=20,
                    ),
                ),
                migrations.AddField(
                    model_name='mpesatransaction',
                    name='verification_method',
                    field=models.CharField(
                        choices=[('stk', 'STK Push'), ('manual', 'Manual SMS review')],
                        default='stk',
                        max_length=10,
                    ),
                ),
            ],
        ),
    ]
