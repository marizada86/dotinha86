"""Nick público do jogador (PLAN-DOTA86-022 N1): quatro colunas novas e uma restrição de unicidade; migração só aditiva."""
from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):
    dependencies = [("game", "0019_character_requests")]

    operations = [
        migrations.AddField("player", "nick", models.CharField(blank=True, default="", max_length=16)),
        migrations.AddField("player", "nick_key", models.CharField(blank=True, default="", max_length=16)),
        migrations.AddField("player", "nick_changed", models.DateTimeField(blank=True, null=True)),
        migrations.AddField("player", "nick_history", models.JSONField(blank=True, default=list)),
        migrations.AddConstraint("player", models.UniqueConstraint(condition=~Q(nick_key=""), fields=("nick_key",), name="player_nick_key_unique")),
    ]
