from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('ads', '0002_chauffeur_client_bus_intervention_client'),
    ]

    operations = [
        migrations.AddField(
            model_name='technician',
            name='domain',
            field=models.CharField(max_length=150, blank=True, default=''),
        ),
        migrations.AddField(
            model_name='technician',
            name='years_experience',
            field=models.PositiveIntegerField(default=0),
        ),
    ]
