import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('game', '0053_durability_ranges'),
    ]

    operations = [
        migrations.CreateModel(
            name='SponsorshipState',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('window', models.PositiveIntegerField()),
                ('rate', models.PositiveIntegerField()),
                ('carry', models.PositiveSmallIntegerField(default=0)),
                ('player', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='sponsorship', to='game.player')),
            ],
        ),
    ]
