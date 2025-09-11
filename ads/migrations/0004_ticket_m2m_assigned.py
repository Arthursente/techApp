from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('ads', '0003_add_technician_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='ticket',
            name='assigned_technicians',
            field=models.ManyToManyField(blank=True, related_name='assigned_tickets', to='ads.Technician'),
        ),
    ]
