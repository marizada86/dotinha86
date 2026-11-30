"""Modelos do M1 (SPEC-DOTA86-004 B1–B3, B7, B9). Regras ficam no motor (engine/dota86)."""
from django.conf import settings
from django.db import models

RARITY_CHOICES = [(r, r) for r in ("common", "rare", "epic", "legendary")]
KIND_CHOICES = [(k, k) for k in ("pro", "hero", "team", "item")]


class Player(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="player")
    points = models.PositiveIntegerField(default=0)        # Pontos (loja de colecionáveis)
    fragments = models.PositiveIntegerField(default=0)     # Fragmentos (loja de combate)
    subscriber = models.BooleanField(default=False)
    # contadores diários (zerados quando muda o dia)
    day = models.DateField(null=True, blank=True)
    full_reward_matches = models.PositiveIntegerField(default=0)
    chests_bought = models.PositiveIntegerField(default=0)
    singles_bought = models.PositiveIntegerField(default=0)
    free_chests_claimed = models.PositiveIntegerField(default=0)
    forges_today = models.PositiveIntegerField(default=0)       # Forja (PLAN-DOTA86-005)
    pve_cleared = models.PositiveSmallIntegerField(default=0)   # etapas do circuito PvE já vencidas (1..n)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} ({self.points} Pontos, {self.fragments} Fragmentos)"


class Card(models.Model):
    """Um exemplar de carta. Durabilidade só para itens; nível só para pros."""
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="cards")
    kind = models.CharField(max_length=8, choices=KIND_CHOICES)
    card_id = models.CharField(max_length=64)
    rarity = models.CharField(max_length=10, choices=RARITY_CHOICES)
    durability = models.PositiveSmallIntegerField(null=True, blank=True)
    level = models.PositiveSmallIntegerField(default=1)
    xp = models.PositiveIntegerField(default=0)                 # XP total do pro (progresso permanente)
    trained_today = models.PositiveIntegerField(default=0)      # XP comprado em treino no dia
    trained_day = models.DateField(null=True, blank=True)
    forged = models.BooleanField(default=False)                 # cópia da Forja: não funde nem desmonta
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["owner", "kind", "card_id"])]


class ItemDiscovery(models.Model):
    """Item descoberto (1º exemplar recebido): libera a Forja e marca o álbum (PLAN-DOTA86-005)."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="discoveries")
    item_id = models.CharField(max_length=64)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["player", "item_id"], name="unique_item_discovery")]

    def __str__(self):
        return f"{self.kind}:{self.card_id} ({self.rarity})"


class Deck(models.Model):
    """Deck: tática, carta de time e 5 slots em JSON com ids de Card.

    slots = [{"position": 1, "pro": id, "hero": id, "starting": [ids], "items": [ids]}, ...]
    """
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="decks")
    name = models.CharField(max_length=60)
    tactic = models.CharField(max_length=20, default="balanced")
    team_card = models.ForeignKey(Card, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    slots = models.JSONField(default=list)
    updated = models.DateTimeField(auto_now=True)

    def card_ids(self) -> set[int]:
        ids = {self.team_card_id} if self.team_card_id else set()
        for s in self.slots:
            ids |= {s["pro"], s["hero"], *s.get("starting", []), *s.get("items", [])}
        return ids


class Match(models.Model):
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="matches")
    deck = models.ForeignKey(Deck, null=True, on_delete=models.SET_NULL)
    mode = models.CharField(max_length=10, default="pve")
    stage = models.PositiveSmallIntegerField(null=True, blank=True)   # etapa do circuito PvE
    opponent = models.CharField(max_length=80)
    seed = models.BigIntegerField()
    won = models.BooleanField()
    reason = models.CharField(max_length=20)
    ended_phase = models.CharField(max_length=10)
    log = models.JSONField(default=list)
    rewards = models.JSONField(default=dict)
    created = models.DateTimeField(auto_now_add=True)


class Ledger(models.Model):
    """Registro de toda movimentação de moeda (B9)."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="ledger")
    action = models.CharField(max_length=30)
    points_delta = models.IntegerField(default=0)
    fragments_delta = models.IntegerField(default=0)
    points_after = models.PositiveIntegerField()
    fragments_after = models.PositiveIntegerField()
    detail = models.JSONField(default=dict)
    created = models.DateTimeField(auto_now_add=True)
