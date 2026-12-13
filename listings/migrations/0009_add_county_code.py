from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('listings', '0008_create_passwordresetcode'),
    ]

    operations = [
        migrations.AddField(
            model_name='county',
            name='code',
            field=models.CharField(blank=True, max_length=20),
        ),
    ]
