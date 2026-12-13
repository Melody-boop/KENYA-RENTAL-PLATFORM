from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('listings', '0009_add_county_code'),
    ]

    operations = [
        migrations.AddField(
            model_name='rentalhouse',
            name='is_published',
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name='rentalhouse',
            name='is_taken',
            field=models.BooleanField(default=False),
        ),
    ]
