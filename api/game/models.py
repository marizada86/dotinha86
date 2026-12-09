"""Modelos do M1 (SPEC-DOTA86-004 B1–B3, B7, B9). Regras ficam no motor (engine/dota86)."""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

RARITY_CHOICES = [(r, r) for r in ("common", "rare", "epic", "legendary")]
KIND_CHOICES = [(k, k) for k in ("pro", "hero", "team", "item")]


class Player(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="player")
    points = models.PositiveIntegerField(default=0)        # Pontos (loja de colecionáveis)
    fragments = models.PositiveIntegerField(default=0)     # Fragmentos (loja de combate)
    subscriber = models.BooleanField(default=False)          # assinatura concedida pelo admin (testes)
    subscriber_until = models.DateTimeField(null=True, blank=True)   # VIP comprado com Marizetes (ou cortesia)
    vip_trial_used = models.BooleanField(default=False)               # 3 dias de VIP ao fechar o Amador (uma vez)
    # contadores diários (zerados quando muda o dia)
    day = models.DateField(null=True, blank=True)
    full_reward_matches = models.PositiveIntegerField(default=0)
    chests_bought = models.PositiveIntegerField(default=0)
    singles_bought = models.PositiveIntegerField(default=0)     # na janela atual (economy.SINGLES_RESET_HOURS)
    singles_window = models.PositiveSmallIntegerField(default=0, db_default=0)    # db_default: voltar a imagem antiga segue criando conta
    favorite_items = models.JSONField(default=list, db_default=[], blank=True)
    free_chests_claimed = models.PositiveIntegerField(default=0)
    forges_today = models.PositiveIntegerField(default=0)       # Forja (PLAN-DOTA86-005)
    pve_cleared = models.PositiveSmallIntegerField(default=0)   # etapas do circuito PvE já vencidas (1..n)
    career_progress = models.JSONField(default=dict, blank=True)  # Pro Net e cursores independentes das trilhas (PLAN-DOTA86-056 B-003)
    progress_generation = models.PositiveIntegerField(default=0)  # reset Playtester: gerações isolam progresso sem apagar o Ledger
    starter_chests_left = models.PositiveSmallIntegerField(default=0)   # pacote inicial ainda fechado (PLAN-012)
    mission_chests = models.PositiveIntegerField(default=0, db_default=0)
    # Sorte acumulada (PLAN-DOTA86-019 B-002): cartas de baú desde a última Épica+ e desde a última Lendária
    pity_epic = models.PositiveIntegerField(default=0)
    pity_legendary = models.PositiveIntegerField(default=0)
    # Guia (PLAN-DOTA86-010 Q3): só o que não dá para derivar do estado. {"seen": [ids], "dismissed": [...]}
    guide = models.JSONField(default=dict, blank=True)
    # Modo playtester (PLAN-DOTA86-011, SPEC-DOTA86-012 PT0): espelho do claim `marizverso_playtester` do central.
    # Só leitura no admin, exceto contas de dev com DEBUG. Toda partida desta conta é casual.
    playtester = models.BooleanField(default=False)
    playtester_checked = models.DateTimeField(null=True, blank=True)
    # Título escolhido (PLAN-DOTA86-013 D10): id de uma conquista desbloqueada; "" = sem título.
    title = models.CharField(max_length=40, blank=True, default="")
    # Nick público (PLAN-DOTA86-022 N1): o que aparece no Início, no ranking, na Arena e nas defesas. Nunca o e-mail.
    # `nick_key` é o nick em minúsculas (unicidade sem diferenciar caixa; mantido pelo save). Regras em game/nick.py.
    nick = models.CharField(max_length=16, blank=True, default="")
    nick_key = models.CharField(max_length=16, blank=True, default="")
    nick_changed = models.DateTimeField(null=True, blank=True)
    nick_history = models.JSONField(default=list, blank=True)       # últimas trocas ({nick, at}), para o admin
    # Último patch que o jogador marcou como visto no Início ("O que mudou", PLAN-DOTA86-024 F0): versão de data/seed/patch_notes.json.
    patch_seen = models.CharField(max_length=32, blank=True, default="")
    # Melhorias liberadas (ids de engine/dota86/perks.py). Nulo = nenhuma; voltar a imagem antiga segue criando conta.
    perks = models.JSONField(null=True, blank=True, default=list)
    # Vagas de deck e Melhorias de painel (SPEC-DOTA86-029). Nulos valem o padrão: voltar a imagem antiga segue criando conta.
    deck_slots = models.PositiveSmallIntegerField(null=True, blank=True)          # nulo = 1
    decks_saved = models.PositiveIntegerField(default=0, db_default=0)
    auto_repair = models.JSONField(null=True, blank=True)                          # {"on", "reserve", "cap"}
    founder_since = models.DateTimeField(null=True, blank=True)     # Pacote Fundador (PLAN-DOTA86-033); nulo = não é
    founder_reported = models.DateTimeField(null=True, blank=True)  # "Informar pagamento" pendente (SPEC-DOTA86-041)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["nick_key"], condition=~Q(nick_key=""), name="player_nick_key_unique")]

    def save(self, *args, **kwargs):
        self.nick_key = self.nick.lower()
        if kwargs.get("update_fields") is not None and "nick" in kwargs["update_fields"]:
            kwargs["update_fields"] = {*kwargs["update_fields"], "nick_key"}
        super().save(*args, **kwargs)

    @property
    def is_subscriber(self) -> bool:
        from django.utils import timezone
        return self.subscriber or bool(self.subscriber_until and self.subscriber_until > timezone.now())

    def __str__(self):
        return f"{self.user} ({self.points} Pontos, {self.fragments} Fragmentos)"


class ProfilePreference(models.Model):
    class Visibility(models.TextChoices):
        PUBLIC = "public"
        FRIENDS = "friends"
        PRIVATE = "private"

    player = models.OneToOneField(Player, on_delete=models.CASCADE, related_name="profile_preference")
    visibility = models.CharField(max_length=7, choices=Visibility.choices, default=Visibility.PUBLIC)
    trade_visibility = models.CharField(max_length=7, default="none", db_default="none")
    feed_autolist = models.BooleanField(default=False, db_default=False)   # Feed de drops (PLAN-DOTA86-080)


class Friendship(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        CLOSED = "closed"

    first = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="friendships_first")
    second = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="friendships_second")
    requested_by_first = models.BooleanField()
    requested_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PENDING)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["first", "second"], name="friendship_pair_unique"),
            models.CheckConstraint(condition=Q(first__lt=models.F("second")), name="friendship_pair_ordered"),
        ]


class PlayerBlock(models.Model):
    blocker = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="blocks_made")
    blocked = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="blocks_received")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["blocker", "blocked"], name="player_block_unique"),
            models.CheckConstraint(condition=~Q(blocker=models.F("blocked")), name="player_block_distinct"),
        ]


class ChatMember(models.Model):
    player = models.OneToOneField(Player, on_delete=models.CASCADE, related_name="chat_member")
    invited = models.BooleanField(default=True)
    suspended = models.BooleanField(default=False)
    muted = models.BooleanField(default=False)
    market_muted = models.JSONField(default=list, db_default=[])
    seen_activity = models.PositiveBigIntegerField(default=0)


class ChatMute(models.Model):
    member = models.ForeignKey(ChatMember, on_delete=models.CASCADE, related_name="muted_players")
    target = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="chat_muted_by")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["member", "target"], name="chat_mute_unique")]


class ChatMessage(models.Model):
    author = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="chat_messages")
    nonce = models.UUIDField()
    body = models.CharField(max_length=200)
    channel = models.CharField(max_length=8, default="general", db_default="general", db_index=True)
    market_ref = models.PositiveBigIntegerField(null=True)
    reply_to = models.ForeignKey("self", on_delete=models.SET_NULL, blank=True, null=True)
    hidden = models.BooleanField(default=False)
    created = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["author", "nonce"], name="chat_message_nonce_unique")]
        indexes = [models.Index(fields=["author", "created"], name="chat_author_created")]


class ChatMention(models.Model):
    message = models.ForeignKey(ChatMessage, on_delete=models.CASCADE, related_name="mentions")
    recipient = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="chat_mentions")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["message", "recipient"], name="chat_mention_unique")]


class ChatChannel(models.Model):
    paused = models.BooleanField(default=False)
    pinned = models.ForeignKey(ChatMessage, on_delete=models.SET_NULL, blank=True, null=True)


class ChatReport(models.Model):
    class Category(models.TextChoices):
        HARASSMENT = "harassment", "Assédio ou ofensa"
        SPAM = "spam", "Spam"
        OTHER = "other", "Outro"

    class Status(models.TextChoices):
        PENDING = "pending"
        DISMISSED = "dismissed"
        RESOLVED = "resolved"

    message = models.ForeignKey(ChatMessage, on_delete=models.SET_NULL, blank=True, null=True, related_name="reports")
    reporter = models.ForeignKey(Player, on_delete=models.SET_NULL, null=True, related_name="chat_reports")
    category = models.CharField(max_length=10, choices=Category.choices)
    status = models.CharField(max_length=9, choices=Status.choices, default=Status.PENDING)
    created = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["message", "reporter"], name="chat_report_unique")]


class ChatModerationLog(models.Model):
    actor = models.CharField(max_length=150)
    action = models.CharField(max_length=16)
    subject_id = models.PositiveBigIntegerField(null=True)
    reason = models.CharField(max_length=200)
    created = models.DateTimeField(default=timezone.now, db_index=True)


class PilotOperation(models.Model):
    task = models.CharField(max_length=24, primary_key=True)
    last_attempt = models.DateTimeField(null=True, blank=True)
    last_success = models.DateTimeField(null=True, blank=True)
    last_failure = models.DateTimeField(null=True, blank=True)
    result = models.JSONField(default=dict, blank=True)


class AccountRoleChange(models.Model):
    target = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="role_changes")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="panel_role_changes")
    before = models.JSONField()
    after = models.JSONField()
    reason = models.CharField(max_length=200)
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        default_permissions = ()
        permissions = [("manage_panel_accounts", "Can manage Dotinha86 panel account roles")]


class WheelState(models.Model):
    """Roleta (SPEC-DOTA86-047): saldo de giros na última janela usada e a data do último Dotinha+ ganho."""
    player = models.OneToOneField(Player, on_delete=models.CASCADE, related_name="wheel")
    spins = models.PositiveSmallIntegerField(default=0)
    window = models.PositiveIntegerField(null=True, blank=True)       # dota86.wheel.window_index
    vip_won_at = models.DateTimeField(null=True, blank=True)


class SponsorshipState(models.Model):
    """Patrocínio (PLAN-DOTA86-064): o último resgate da conta. Sem linha, a conta nunca resgatou."""
    player = models.OneToOneField(Player, on_delete=models.CASCADE, related_name="sponsorship")
    window = models.PositiveIntegerField()                          # dota86.sponsorship.window_index do último resgate
    rate = models.PositiveIntegerField()                            # taxa bruta (cP/dia) naquele resgate
    carry = models.PositiveSmallIntegerField(default=0)             # resto em quartos de cP (0..399)


class WheelPool(models.Model):
    """Troca manual do pool de uma semana; sem registro, vale o automático do motor."""
    week = models.DateField(unique=True, help_text="Segunda-feira da semana.")
    cards = models.JSONField(help_text='Lista de [tipo, id], p. ex. [["pro", "id"], ["hero", "id"]]. '
                                       "Tipos: pro, hero, team, item (só item completo).")

    def clean(self):
        from dota86 import wheel as W

        from .services import catalog
        if self.week:
            self.week = W.week_start(self.week)
        cat = catalog()
        known = {"pro": set(cat.pros), "hero": set(cat.heroes), "team": set(cat.teams),
                 "item": {i for i, item in cat.items.items() if item.tier == "complete"}}
        ok = isinstance(self.cards, list) and bool(self.cards) and all(
            isinstance(c, list) and len(c) == 2 and all(isinstance(x, str) for x in c)
            and c[1] in known.get(c[0], ()) for c in self.cards)
        if not ok:
            raise ValidationError({"cards": "Use uma lista de [tipo, id] com cartas que existem no catálogo."})

    def __str__(self):
        return f"Pool de {self.week}"


class Card(models.Model):
    """Um exemplar de carta. Durabilidade (atual e máxima, sorteada na faixa da raridade) só para itens; nível só para pros."""
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="cards")
    kind = models.CharField(max_length=8, choices=KIND_CHOICES)
    card_id = models.CharField(max_length=128)
    rarity = models.CharField(max_length=10, choices=RARITY_CHOICES)
    durability = models.PositiveSmallIntegerField(null=True, blank=True)
    durability_max = models.PositiveSmallIntegerField(null=True, blank=True)   # sorteado na criação (PLAN-017)
    level = models.PositiveSmallIntegerField(default=1)
    xp = models.PositiveIntegerField(default=0)                 # XP total do pro (progresso permanente)
    trained_today = models.PositiveIntegerField(default=0)      # XP comprado em treino no dia
    trained_day = models.DateField(null=True, blank=True)
    forged = models.BooleanField(default=False)                 # cópia da Forja: não funde nem desmonta
    locked = models.BooleanField(default=False)                 # trava de segurança: não desmonta, funde nem queima (PLAN-019 S-003)
    market_origin = models.CharField(max_length=12, blank=True, default="", db_default="")
    trade_listed = models.BooleanField(default=False, db_default=False)
    market_reserved = models.BooleanField(default=False, db_default=False)
    broken_at = models.DateTimeField(null=True, blank=True)       # quando o item chegou a 0; 24 h para consertar (PLAN-DOTA86-063)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["owner", "kind", "card_id"])]


class Trade(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        DECLINED = "declined"
        CANCELLED = "cancelled"
        COUNTERED = "countered"
        EXPIRED = "expired"
        INVALID = "invalid"

    sender = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="trades_sent")
    recipient = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="trades_received")
    nonce = models.UUIDField()
    parent = models.OneToOneField("self", null=True, on_delete=models.SET_NULL, related_name="counter")
    status = models.CharField(max_length=9, choices=Status.choices, default=Status.PENDING)
    created = models.DateTimeField(default=timezone.now)
    expires = models.DateTimeField()
    reviewed_at = models.DateTimeField(null=True)
    closed_at = models.DateTimeField(null=True, db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["sender", "nonce"], name="market_trade_nonce_unique")]


class TradeCard(models.Model):
    trade = models.ForeignKey(Trade, on_delete=models.CASCADE, related_name="entries")
    card_pk = models.PositiveBigIntegerField(db_index=True)
    offered = models.BooleanField()
    snapshot = models.JSONField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["trade", "card_pk"], name="market_trade_card_unique")]


class DropFeedEntry(models.Model):
    """Drop de baú (Rara ou melhor) de jogador com perfil público, para o Feed do Mercado (PLAN-DOTA86-080)."""
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="feed_entries")
    card = models.ForeignKey("Card", null=True, on_delete=models.SET_NULL, related_name="+")
    kind = models.CharField(max_length=8)
    code = models.CharField(max_length=128)
    rarity = models.CharField(max_length=10, db_index=True)
    origin = models.CharField(max_length=12)
    snapshot = models.JSONField()
    created = models.DateTimeField(default=timezone.now, db_index=True)


class AuctionRoom(models.Model):
    """Linha fixa usada para serializar reservas e liquidações do piloto."""


class Auction(models.Model):
    class Status(models.TextChoices):
        OPEN = "open"
        SOLD = "sold"
        EXPIRED = "expired"
        CANCELLED = "cancelled"

    seller = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="auctions")
    card = models.ForeignKey(Card, null=True, on_delete=models.SET_NULL, related_name="auction_history")
    leader = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="auctions_leading")
    nonce = models.UUIDField()
    snapshot = models.JSONField()
    minimum = models.PositiveIntegerField()
    amount = models.PositiveIntegerField(default=0)
    fee = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=9, choices=Status.choices, default=Status.OPEN)
    created = models.DateTimeField(default=timezone.now)
    ends = models.DateTimeField(db_index=True)
    closed_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["seller", "nonce"], name="market_auction_nonce_unique"),
            models.UniqueConstraint(fields=["card"], condition=Q(status="open"), name="market_auction_card_unique"),
        ]


class AuctionBid(models.Model):
    auction = models.ForeignKey(Auction, on_delete=models.CASCADE, related_name="bids")
    bidder = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="market_bids")
    nonce = models.UUIDField()
    amount = models.PositiveIntegerField()
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["bidder", "nonce"], name="market_bid_nonce_unique")]


class ItemDiscovery(models.Model):
    """Item descoberto (1º exemplar recebido): libera a Forja e marca o álbum (PLAN-DOTA86-005)."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="discoveries")
    item_id = models.CharField(max_length=64)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["player", "item_id"], name="unique_item_discovery")]

    def __str__(self):
        return f"{self.kind}:{self.card_id} ({self.rarity})"


class SetClaim(models.Model):
    """Prêmio único de uma coleção completa já resgatado (PLAN-DOTA86-019 B-003). Nunca se perde: se o catálogo crescer e a
    coleção reabrir, o prêmio já pago fica pago."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="set_claims")
    set_id = models.CharField(max_length=40)
    size = models.PositiveSmallIntegerField()                    # cartas do conjunto no resgate
    points = models.PositiveIntegerField(default=0)
    fragments = models.PositiveIntegerField(default=0)
    claimed = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["player", "set_id"], name="unique_set_claim")]


class CharacterRequest(models.Model):
    """Pedido de carta que falta no catálogo (PLAN-DOTA86-019 B-007, SPEC-DOTA86-017). Só o dono decide, no admin; o
    aprovado entra na próxima temporada de catálogo, nunca na hora."""
    STATUS_CHOICES = [("pending", "Pendente"), ("reviewing", "Em análise"), ("approved", "Aprovado"),
                      ("rejected", "Recusado"), ("exists", "Já existe"), ("added", "Adicionado ao catálogo")]
    KIND_CHOICES = [("pro", "Pro"), ("hero", "Herói"), ("item", "Item"), ("team", "Time")]
    kind = models.CharField(max_length=8, choices=KIND_CHOICES)
    name = models.CharField(max_length=60)
    ref = models.CharField(max_length=200, blank=True, default="")      # Liquipedia ou OpenDota, só texto
    note = models.CharField(max_length=200, blank=True, default="")
    norm_key = models.CharField(max_length=80)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    reason = models.CharField(max_length=200, blank=True, default="")   # do dono; só o autor vê
    season = models.CharField(max_length=40, blank=True, default="")
    votes = models.PositiveIntegerField(default=1)
    requester = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="char_requests")
    requester_seen = models.BooleanField(default=True)      # False quando o estado mudou e o autor ainda não viu
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["norm_key"], condition=~models.Q(status="rejected"),
                                               name="unique_live_request_key")]

    def __str__(self):
        return f"{self.kind}:{self.name} ({self.status}, +{self.votes})"


class RequestVote(models.Model):
    """+1 num pedido. O pedido do autor conta como o primeiro."""
    request = models.ForeignKey(CharacterRequest, on_delete=models.CASCADE, related_name="vote_rows")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="request_votes")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["request", "player"], name="unique_request_vote")]


class Deck(models.Model):
    """Deck: tática, carta de time e 5 slots em JSON com ids de Card.

    slots = [{"position": 1, "pro": id, "hero": id, "starting": [ids], "mid_items": [ids], "items": [ids]}, ...]
    """
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="decks")
    name = models.CharField(max_length=60)
    tactic = models.CharField(max_length=20, default="balanced")
    team_card = models.ForeignKey(Card, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    slots = models.JSONField(default=list)
    # Criação (PLAN métricas D3): decks de antes da migração 0022 têm `created` = `updated` (o mais cedo que se sabe).
    created = models.DateTimeField(null=True, blank=True, default=timezone.now)
    updated = models.DateTimeField(auto_now=True)

    def card_ids(self) -> set[int]:
        ids = {self.team_card_id} if self.team_card_id else set()
        for s in self.slots:
            ids |= {s["pro"], s["hero"], *s.get("starting", []), *s.get("mid_items", []), *s.get("items", [])}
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
    replay = models.JSONField(default=dict, blank=True)   # resumo estruturado (MatchResult.replay); {} em partidas antigas
    casual = models.BooleanField(default=False)            # partida de teste (PLAN-011): não paga nem gasta nada
    watched = models.BooleanField(default=False, db_default=False)   # tocou até o fim na janela (SPEC-DOTA86-045)
    trace = models.JSONField(default=list, blank=True)     # eventos estruturados do motor; só em partidas casuais
    rewards = models.JSONField(default=dict)
    created = models.DateTimeField(auto_now_add=True)
    nonce = models.CharField(max_length=40, blank=True, default="", db_default="")   # chave de idempotência do POST (PLAN-062 D)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["owner", "nonce"], condition=~models.Q(nonce=""), name="unique_match_nonce")]


class Achievement(models.Model):
    """Conquista desbloqueada (PLAN-DOTA86-013 D9): gravada uma vez e nunca perdida. Catálogo em dota86.achievements.
    `seen` = o jogador já viu o aviso de desbloqueio."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="achievements")
    achievement_id = models.CharField(max_length=40)
    unlocked_at = models.DateTimeField(auto_now_add=True)
    seen = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["player", "achievement_id"], name="unique_achievement")]


class DefenseDeck(models.Model):
    """Deck de defesa do PvP (SPEC-DOTA86-008 §3, §12): retrato congelado; mudar a coleção não muda a defesa."""
    player = models.OneToOneField(Player, on_delete=models.CASCADE, related_name="defense")
    deck = models.ForeignKey(Deck, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    snapshot = models.JSONField()                   # dota86.snapshot.lineup_to_json
    snapshot_hash = models.CharField(max_length=64)
    market_card_ids = models.JSONField(null=True)
    index = models.FloatField()                     # índice de força (dota86.strength.strength_index)
    updated = models.DateTimeField(auto_now=True)
    last_challenged = models.DateTimeField(null=True, blank=True)


class Rating(models.Model):
    """Ranking do PvP (Elo, SPEC-DOTA86-008 §10–§11). `offer` é a lista de oponentes vigente (troca 1×/hora)."""
    player = models.OneToOneField(Player, on_delete=models.CASCADE, related_name="rating")
    rating = models.FloatField(default=1000.0)
    wins = models.PositiveIntegerField(default=0)
    losses = models.PositiveIntegerField(default=0)
    defense_wins = models.PositiveIntegerField(default=0)
    defense_losses = models.PositiveIntegerField(default=0)
    defense_paid_today = models.PositiveSmallIntegerField(default=0)
    day = models.DateField(null=True, blank=True)
    offer = models.JSONField(default=dict, blank=True)
    offer_at = models.DateTimeField(null=True, blank=True)


class SandboxDeck(models.Model):
    """Deck do sandbox do playtester (PLAN-DOTA86-011 §2, SPEC-DOTA86-012 PT2): ids do catálogo com raridade, nível e
    durabilidade escolhidos à mão, no formato do retrato (`dota86.snapshot`, v1). Não cria cartas."""
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="sandbox_decks")
    name = models.CharField(max_length=60)
    deck = models.JSONField()
    updated = models.DateTimeField(auto_now=True)


class PlaytestBatch(models.Model):
    """Lote de partidas do playtester (PLAN-DOTA86-011 §3, SPEC-DOTA86-012 PT4). Guarda os dois decks como estavam,
    a faixa de seeds e o agregado; cada partida é recalculada quando aberta (mesmos decks e seed → mesmo log)."""
    owner = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="playtest_batches")
    a = models.JSONField()                                  # retrato v1 do lado A no momento do lote
    b = models.JSONField()
    a_name = models.CharField(max_length=60)
    b_name = models.CharField(max_length=60)
    stage = models.PositiveSmallIntegerField(null=True, blank=True)   # B = bot desta etapa
    n = models.PositiveIntegerField()
    seed0 = models.BigIntegerField()                       # seeds seed0, seed0+1, …, seed0+n−1
    summary = models.JSONField(default=dict)               # agregado + [[seed, venceu, motivo, fase]]
    versions = models.JSONField(default=dict)               # {"engine": hash, "catalog": hash}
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
    generation = models.PositiveIntegerField(null=True, blank=True, default=None)
    operation_id = models.UUIDField(null=True, blank=True, editable=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["player", "generation", "action"], name="ledger_player_gen_action")]
        constraints = [models.UniqueConstraint(fields=["player", "operation_id"], condition=Q(operation_id__isnull=False),
                                               name="ledger_player_operation_unique")]

    def save(self, *args, **kwargs):
        if self.generation is None and self.player_id:
            self.generation = Player.objects.filter(pk=self.player_id).values_list("progress_generation", flat=True).first()
        super().save(*args, **kwargs)

    @classmethod
    def progress(cls, player):
        return cls.objects.filter(player=player, generation=player.progress_generation)


class DailyActivity(models.Model):
    """Atividade de um jogador num dia civil (America/Sao_Paulo), para as métricas agregadas (D1, `game/activity.py`).
    O endpoint de métricas só devolve contagens e medianas. O menu usa a janela de acesso e exibe só o nick público.
    `sessions`: uma sessão nova quando o intervalo entre duas requisições passa de `activity.SESSION_GAP`;
    `active_seconds`: soma dos intervalos, cada um limitado a `activity.ACTIVE_CAP`."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="activity")
    day = models.DateField()
    first_at = models.DateTimeField()
    last_at = models.DateTimeField()
    last_action_at = models.DateTimeField(null=True, blank=True)   # última ação (não leitura): métrica players_24h
    actions = models.PositiveIntegerField(default=0)           # requisições que mudam o jogo (POST/DELETE com sucesso)
    sessions = models.PositiveSmallIntegerField(default=1)
    active_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["player", "day"], name="unique_daily_activity")]
        indexes = [models.Index(fields=["day"])]


class StateSnapshot(models.Model):
    """Métricas de estado (coleção, ranking, guia, VIP…) congeladas por dia (D5): o estado de um dia já fechado não se
    reconstrói depois, então a 1ª consulta feita após a meia-noite grava a foto e as seguintes devolvem a mesma."""
    day = models.DateField(unique=True)
    data = models.JSONField()
    taken_at = models.DateTimeField(default=timezone.now)


# --- Conta Marizverso (PLAN-DOTA86-004; mesmo padrão da Ruth) -------------------------

class FederatedIdentity(models.Model):
    """Vínculo explícito conta central (issuer, sub) → usuário local. O e-mail nunca é chave de vínculo."""
    issuer = models.URLField(max_length=500)
    subject = models.CharField(max_length=255)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="federated")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["issuer", "subject"], name="dota86_federated_subject")]


class FederatedSession(models.Model):
    """Token de acesso do central, cifrado, preso à sessão do servidor."""
    session = models.OneToOneField("sessions.Session", primary_key=True, on_delete=models.CASCADE)
    binding = models.ForeignKey(FederatedIdentity, on_delete=models.CASCADE)
    token_ciphertext = models.BinaryField()
    identity_revision = models.PositiveBigIntegerField()
    expires_at = models.DateTimeField()
    created = models.DateTimeField(auto_now_add=True)


class WalletIntent(models.Model):
    """Intenção de compra com Marizetes (intenção → confirmação → fila do central → entrega)."""
    STATES = [(s, s) for s in ("registered", "confirming", "pending_delivery", "delivered", "void", "compensated")]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="wallet_intents")
    subject = models.CharField(max_length=255)
    product = models.CharField(max_length=30)
    quantity = models.PositiveSmallIntegerField(default=1)
    price = models.PositiveIntegerField(null=True, blank=True)      # informado pelo central no registro
    fingerprint = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    state = models.CharField(max_length=20, choices=STATES, default="registered")
    central_purchase_id = models.UUIDField(null=True, blank=True)
    receipt = models.JSONField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


class WalletDelivery(models.Model):
    """Evento da fila do central já aplicado (idempotência da entrega)."""
    event_id = models.UUIDField(primary_key=True)
    purchase_id = models.UUIDField(unique=True)
    intent = models.ForeignKey(WalletIntent, on_delete=models.PROTECT, related_name="deliveries")
    state = models.CharField(max_length=10)          # applied | void
    created = models.DateTimeField(auto_now_add=True)


class DiamondAccount(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="diamond_accounts")
    sandbox = models.BooleanField(default=False)
    balance = models.PositiveBigIntegerField(default=0)
    reserved = models.PositiveBigIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("player", "sandbox"), name="diamond_account_realm_unique"),
            models.CheckConstraint(condition=Q(balance__gte=models.F("reserved")), name="diamond_reserve_within_balance"),
        ]


class DiamondEntry(models.Model):
    class Kind(models.TextChoices):
        CREDIT = "credit"
        SPEND = "spend"
        RESERVE = "reserve"
        RELEASE = "release"
        CAPTURE = "capture"
        REFUND = "refund"

    account = models.ForeignKey(DiamondAccount, on_delete=models.CASCADE, related_name="entries")
    kind = models.CharField(max_length=8, choices=Kind)
    source = models.CharField(max_length=32)
    reference = models.UUIDField()
    amount = models.PositiveBigIntegerField()
    balance_after = models.PositiveBigIntegerField()
    reserved_after = models.PositiveBigIntegerField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("account", "source", "reference", "kind"), name="diamond_entry_once"),
            models.UniqueConstraint(fields=("account", "source", "reference"),
                                    condition=Q(kind__in=("release", "capture")), name="diamond_reserve_finish_once"),
            models.CheckConstraint(condition=Q(amount__gt=0), name="diamond_entry_positive"),
        ]


class DiamondDuel(models.Model):
    class Status(models.TextChoices):
        INVITED = "invited"
        READY = "ready"
        RUNNING = "running"
        SETTLED = "settled"
        RETURNED = "returned"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sender = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="diamond_invites_sent")
    recipient = models.ForeignKey(Player, null=True, on_delete=models.SET_NULL, related_name="diamond_invites_received")
    nonce = models.UUIDField()
    stake = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=10, choices=Status, default=Status.INVITED)
    sender_deck = models.PositiveBigIntegerField()
    recipient_deck = models.PositiveBigIntegerField(null=True)
    lineup_a = models.JSONField(default=dict)
    lineup_b = models.JSONField(default=dict)
    power_a = models.FloatField()
    power_b = models.FloatField(null=True)
    seed = models.PositiveIntegerField(null=True)
    winner = models.CharField(max_length=1, blank=True)
    reason = models.CharField(max_length=16, blank=True)
    expires = models.DateTimeField()
    created = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True)
    started_at = models.DateTimeField(null=True)
    replay = models.JSONField(default=dict, blank=True)    # replay do lado A, gravado quando o duelo é liquidado (PLAN-062 Lote C)
    closed_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("sender", "nonce"), name="diamond_duel_nonce_unique"),
            models.CheckConstraint(condition=~Q(sender=models.F("recipient")), name="diamond_duel_distinct"),
        ]
        indexes = [models.Index(fields=("status", "expires"), name="diamond_duel_expiry")]


class VipPurchase(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="vip_purchases")
    sandbox = models.BooleanField(default=False)
    key = models.UUIDField()
    sku = models.CharField(max_length=40)
    price = models.PositiveSmallIntegerField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("player", "sandbox", "key"), name="vip_purchase_key_unique"),
        ]


class VipSkin(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="vip_skins")
    sandbox = models.BooleanField(default=False)
    sku = models.CharField(max_length=40)
    kind = models.CharField(max_length=8)
    card_id = models.CharField(max_length=64)
    equipped = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("player", "sandbox", "sku"), name="vip_skin_owned_once"),
            models.UniqueConstraint(fields=("player", "sandbox", "kind", "card_id"),
                                    condition=Q(equipped=True), name="vip_skin_equipped_once"),
        ]


class Notice(models.Model):
    """Aviso do dono no Início (SPEC-DOTA86-039)."""
    KINDS = [("novidade", "Novidade"), ("manutencao", "Manutenção"), ("evento", "Evento"), ("aviso", "Aviso")]
    AUDIENCES = [("all", "Todos"), ("vip", "DOTA86+")]

    title = models.CharField("título", max_length=80)
    text = models.CharField("texto", max_length=400)
    kind = models.CharField("tipo", max_length=12, choices=KINDS, default="aviso")
    audience = models.CharField("público", max_length=3, choices=AUDIENCES, default="all")
    starts = models.DateTimeField("início", default=timezone.now)
    ends = models.DateTimeField("fim", null=True, blank=True)
    pinned = models.BooleanField("fixo", default=False)
    # botão opcional (SPEC-DOTA86-050): só o jogo (#/...) ou o próprio marizverso.com; o texto continua puro
    link = models.CharField("link", max_length=200, blank=True,
                            validators=[RegexValidator(r"\A(#/[A-Za-z0-9/_-]*|https://marizverso\.com(/[A-Za-z0-9/_-]*)?)\Z",
                                                       "Use #/... ou https://marizverso.com/...")])
    link_label = models.CharField("rótulo do link", max_length=30, blank=True)

    class Meta:
        verbose_name = "aviso"
        verbose_name_plural = "avisos"

    def clean(self):
        if bool(self.link) != bool(self.link_label):
            raise ValidationError({"link_label": "Link e rótulo vão juntos"})

    def __str__(self):
        return self.title


class NoticeRead(models.Model):
    """O "Entendi" de um jogador num aviso."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="notice_reads")
    notice = models.ForeignKey(Notice, on_delete=models.CASCADE, related_name="reads")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["player", "notice"], name="unique_notice_read")]


class Poll(models.Model):
    """Votação consultiva da Comunidade (PLAN-DOTA86-068)."""
    class Kind(models.TextChoices):
        TEXT = "text", "Texto"
        IMAGE = "image", "Imagem"

    class Status(models.TextChoices):
        DRAFT = "draft", "Rascunho"
        OPEN = "open", "Aberta"
        CLOSED = "closed", "Encerrada"
        CANCELLED = "cancelled", "Cancelada"

    title = models.CharField(max_length=80)
    text = models.CharField(max_length=400, blank=True, default="")
    kind = models.CharField(max_length=8, choices=Kind.choices, default=Kind.TEXT)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, db_index=True)
    days = models.PositiveSmallIntegerField(default=7)
    card_kind = models.CharField(max_length=8, blank=True, default="")    # moldura da carta (só votação de imagem)
    card_id = models.CharField(max_length=60, blank=True, default="")
    decision = models.CharField(max_length=400, blank=True, default="")
    cancel_reason = models.CharField(max_length=200, blank=True, default="")
    created = models.DateTimeField(auto_now_add=True)
    published = models.DateTimeField(null=True, blank=True)
    closes = models.DateTimeField(null=True, blank=True)                  # vira a hora do encerramento antecipado


class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="options")
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=60)
    alt = models.CharField(max_length=120, blank=True, default="")
    image = models.BinaryField(null=True, blank=True)                     # WebP regravado pelo servidor
    image_hash = models.CharField(max_length=16, blank=True, default="")


class PollVote(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="votes")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="poll_votes")
    option = models.ForeignKey(PollOption, on_delete=models.CASCADE, related_name="votes")
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["poll", "player"], name="unique_poll_vote")]


class CommunityLog(models.Model):
    """Quem fez o quê no painel da Comunidade. Guarda só os números, para sobreviver ao rascunho apagado."""
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    action = models.CharField(max_length=20)
    poll_ref = models.PositiveBigIntegerField(null=True, blank=True)
    notice_ref = models.PositiveBigIntegerField(null=True, blank=True)
    detail = models.CharField(max_length=200, blank=True, default="")
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        default_permissions = ()
        permissions = [("manage_community", "Can manage Dotinha86 community")]


class Post(models.Model):
    """Post de jogador no Mural da comunidade (PLAN-DOTA86-071). Recusado, removido ou apagado fica sem título e texto;
    a linha continua para contar o limite diário de envios."""
    class Kind(models.TextChoices):
        TIP = "tip", "Dica"
        IDEA = "idea", "Ideia para o jogo"

    class Status(models.TextChoices):
        PENDING = "pending", "Aguardando análise"
        PUBLISHED = "published", "Publicado"
        HELD = "held", "Em revisão"
        REJECTED = "rejected", "Recusado"
        REMOVED = "removed", "Removido"
        DELETED = "deleted", "Apagado pelo autor"

    class Reply(models.TextChoices):
        SEEN = "seen", "Vista pela equipe"
        REVIEWING = "reviewing", "Em análise"
        DONE = "done", "Entrou no jogo"
        DECLINED = "declined", "Não vai entrar"

    author = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="posts")
    nonce = models.UUIDField()                                            # reenvio do mesmo pedido não duplica
    kind = models.CharField(max_length=4, choices=Kind.choices)
    title = models.CharField(max_length=60, blank=True, default="")
    text = models.CharField(max_length=600, blank=True, default="")
    status = models.CharField(max_length=9, choices=Status.choices, default=Status.PENDING, db_index=True)
    reason = models.CharField(max_length=200, blank=True, default="")     # da recusa ou remoção; o autor vê
    reply_status = models.CharField(max_length=9, choices=Reply.choices, blank=True, default="")
    reply = models.CharField(max_length=400, blank=True, default="")      # resposta oficial
    created = models.DateTimeField(default=timezone.now)
    published = models.DateTimeField(null=True, blank=True, db_index=True)   # primeira aprovação

    class Meta:
        default_permissions = ()
        constraints = [models.UniqueConstraint(fields=["author", "nonce"], name="post_nonce_unique")]


class PostImage(models.Model):
    """Imagem de um post, separada para a lista não carregar os bytes. WebP regravado pelo servidor."""
    post = models.OneToOneField(Post, on_delete=models.CASCADE, related_name="picture")
    data = models.BinaryField()
    digest = models.CharField(max_length=16)
    alt = models.CharField(max_length=120)

    class Meta:
        default_permissions = ()


class PostLike(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="post_likes")
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        default_permissions = ()
        constraints = [models.UniqueConstraint(fields=["post", "player"], name="post_like_unique")]


class PostReport(models.Model):
    class Category(models.TextChoices):
        HARASSMENT = "harassment", "Assédio ou ofensa"
        SPAM = "spam", "Spam"
        IMAGE = "image", "Imagem imprópria"
        OTHER = "other", "Outro"

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="reports")
    reporter = models.ForeignKey(Player, on_delete=models.SET_NULL, null=True, related_name="post_reports")
    category = models.CharField(max_length=10, choices=Category.choices)
    handled = models.BooleanField(default=False)
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        default_permissions = ()
        constraints = [models.UniqueConstraint(fields=["post", "reporter"], name="post_report_unique")]


class PostSuspension(models.Model):
    """Conta impedida só de publicar no Mural."""
    player = models.OneToOneField(Player, on_delete=models.CASCADE, related_name="post_suspension")
    reason = models.CharField(max_length=200)
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        default_permissions = ()


class PostLog(models.Model):
    """Quem fez o quê na moderação do Mural. Guarda só os números."""
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    action = models.CharField(max_length=12)
    post_ref = models.PositiveBigIntegerField(null=True, blank=True)
    player_ref = models.PositiveBigIntegerField(null=True, blank=True)
    detail = models.CharField(max_length=200, blank=True, default="")
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        default_permissions = ()
        permissions = [("moderate_posts", "Can moderate Dotinha86 community posts")]
