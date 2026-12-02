"""Pedir personagem (PLAN-DOTA86-019 B-007): duas tabelas novas; migração só aditiva."""
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0018_setclaim")]

    operations = [
        migrations.CreateModel(
            name="CharacterRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(choices=[("pro", "Pro"), ("hero", "Herói"), ("item", "Item"), ("team", "Time")], max_length=8)),
                ("name", models.CharField(max_length=60)),
                ("ref", models.CharField(blank=True, default="", max_length=200)),
                ("note", models.CharField(blank=True, default="", max_length=200)),
                ("norm_key", models.CharField(max_length=80)),
                ("status", models.CharField(choices=[("pending", "Pendente"), ("reviewing", "Em análise"), ("approved", "Aprovado"),
                                                     ("rejected", "Recusado"), ("exists", "Já existe"),
                                                     ("added", "Adicionado ao catálogo")], default="pending", max_length=10)),
                ("reason", models.CharField(blank=True, default="", max_length=200)),
                ("season", models.CharField(blank=True, default="", max_length=40)),
                ("votes", models.PositiveIntegerField(default=1)),
                ("requester_seen", models.BooleanField(default=True)),
                ("created", models.DateTimeField(auto_now_add=True)),
                ("updated", models.DateTimeField(auto_now=True)),
                ("decided_at", models.DateTimeField(blank=True, null=True)),
                ("requester", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="char_requests",
                                                to="game.player")),
            ],
        ),
        migrations.CreateModel(
            name="RequestVote",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created", models.DateTimeField(auto_now_add=True)),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="request_votes",
                                             to="game.player")),
                ("request", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="vote_rows",
                                              to="game.characterrequest")),
            ],
        ),
        migrations.AddConstraint(
            model_name="characterrequest",
            constraint=models.UniqueConstraint(condition=models.Q(("status", "rejected"), _negated=True), fields=("norm_key",),
                                               name="unique_live_request_key"),
        ),
        migrations.AddConstraint(
            model_name="requestvote",
            constraint=models.UniqueConstraint(fields=("request", "player"), name="unique_request_vote"),
        ),
    ]
