"""Mural da comunidade (PLAN-DOTA86-071): dicas e ideias dos jogadores, com curtidas.

Todo post passa por aprovação antes de aparecer. Curtida não dá prêmio e nada aqui muda o jogo sozinho. Ligado só com
DOTA86_COMMUNITY_ON e DOTA86_POSTS_ON."""
from __future__ import annotations

import hashlib
import threading
import unicodedata
from datetime import timedelta
from uuid import UUID

from django.conf import settings
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.http import Http404
from django.utils import timezone

from . import chat
from . import community as CM
from . import community_images as CI
from .models import Player, PlayerBlock, Post, PostImage, PostLike, PostLog, PostReport, PostSuspension
from .services import GameError
from .wallet import WalletError

TITLE_MAX, TEXT_MAX, REPLY_MAX, REASON_MAX = 60, 600, 400, 200
MIN_AGE = timedelta(days=3)
PER_DAY, MAX_PENDING = 2, 3
HOLD_REPORTS = 3
HOT_WINDOW = timedelta(days=30)
PAGE_SIZE, PANEL_LIMIT = 20, 50
VIEWS = ("hot", "new", "top", "answered", "mine")
ALT_MAX = 120
IMAGE_SIDE = 1600                  # captura de tela continua legível
IMAGE_PIXELS = 8_000_000           # menor que o do painel: aqui qualquer conta envia
_converting = threading.Lock()     # uma conversão por processo de cada vez, por causa da memória


def enabled() -> bool:
    return CM.enabled() and settings.DOTA86_POSTS_ON


def require_enabled() -> None:
    if not enabled():
        raise Http404("não encontrado")


def manual_numbers() -> dict:
    return {"posts_on": 1, "posts_age_days": MIN_AGE.days, "posts_per_day": PER_DAY, "posts_pending": MAX_PENDING,
            "posts_hot_days": HOT_WINDOW.days, "posts_hold": HOLD_REPORTS}


def can_moderate(user) -> bool:
    return user.has_perm("game.moderate_posts")


def summary(user) -> dict:
    """Entra em me.community. `queue` só para quem modera."""
    moderate_access = can_moderate(user)
    return {"moderate": moderate_access, "queue": _queue().count() if moderate_access else 0}


def _why_not(p: Player) -> str | None:
    """Por que esta conta não pode publicar agora (None = pode)."""
    if not CM._can_vote(p):
        return "Escolha um nick para publicar."
    if timezone.now() - p.created < MIN_AGE:
        return f"Contas com menos de {MIN_AGE.days} dias ainda não publicam."
    if PostSuspension.objects.filter(player=p).exists():
        return "Sua conta está sem permissão para publicar no Mural."
    return None


def _clean(value, name: str, limit: int, lines: bool = False) -> str:
    """Texto puro, sem link e sem palavra bloqueada (as mesmas regras do chat)."""
    if not isinstance(value, str):
        raise GameError(f"{name}: informe um texto.")
    rows = [" ".join(row.split()) for row in unicodedata.normalize("NFKC", value).replace("\r", "").split("\n")]
    out = "\n".join(rows).strip() if lines else " ".join(" ".join(rows).split())
    while "\n\n\n" in out:
        out = out.replace("\n\n\n", "\n\n")
    if not out or len(out) > limit or any(c != "\n" and unicodedata.category(c).startswith("C") for c in out):
        raise GameError(f"{name}: informe até {limit} caracteres.")
    if chat.URL.search(out):
        raise GameError("Links não são permitidos no Mural.")
    plain = "".join(c for c in unicodedata.normalize("NFKD", out.casefold()) if not unicodedata.combining(c))
    if chat.WORDS.intersection(chat.WORD.findall(plain)):
        raise GameError("Revise a linguagem antes de enviar.")
    return out


def _name(p: Player) -> str:
    return p.nick or (p.user.username if not hasattr(p.user, "federated") else "Jogador")


def _with_picture(qs):
    return qs.prefetch_related(Prefetch("picture", queryset=PostImage.objects.defer("data")))


def _image_json(post: Post) -> dict | None:
    picture = getattr(post, "picture", None)
    if picture is None:
        return None
    return {"url": f"/api/posts/{post.pk}/image?v={picture.digest}", "alt": picture.alt}


def _json(post: Post, p: Player, likes: int, liked: bool) -> dict:
    own = post.author_id == p.pk
    row = {"id": post.pk, "kind": post.kind, "title": post.title, "text": post.text, "author": _name(post.author),
           "own": own, "image": _image_json(post), "likes": likes, "liked": liked, "date": (post.published or post.created).isoformat(),
           "reply": {"status": post.reply_status, "label": post.get_reply_status_display(), "text": post.reply}
           if post.reply_status else None}
    if own:
        row["status"], row["reason"] = post.status, post.reason
    return row


def _visible(p: Player):
    """O que `p` vê no Mural: publicado, de conta ativa e de quem ele não bloqueou."""
    blocked = PlayerBlock.objects.filter(blocker=p).values("blocked_id")
    return Post.objects.filter(status=Post.Status.PUBLISHED, author__user__is_active=True).exclude(author_id__in=blocked)


def _page(value) -> int:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return 1
    return n if 0 < n <= 10_000 else 1


def state(p: Player, view: str = "hot", kind: str = "", page=1) -> dict:
    if view not in VIEWS:
        raise GameError("Ordem inválida.")
    if kind and kind not in Post.Kind.values:
        raise GameError("Tipo inválido.")
    qs = Post.objects.filter(author=p).exclude(status=Post.Status.DELETED) if view == "mine" else _visible(p)
    if kind:
        qs = qs.filter(kind=kind)
    qs = _with_picture(qs.annotate(n=Count("likes")).select_related("author__user"))
    if view == "hot":
        qs = qs.filter(published__gte=timezone.now() - HOT_WINDOW).order_by("-n", "-published", "-pk")
    elif view == "top":
        qs = qs.order_by("-n", "-published", "-pk")
    elif view == "mine":
        qs = qs.order_by("-created", "-pk")
    else:
        if view == "answered":
            qs = qs.exclude(reply_status="")
        qs = qs.order_by("-published", "-pk")
    page = _page(page)
    rows = list(qs[(page - 1) * PAGE_SIZE:page * PAGE_SIZE + 1])
    more, rows = len(rows) > PAGE_SIZE, rows[:PAGE_SIZE]
    liked = set(PostLike.objects.filter(player=p, post__in=rows).values_list("post_id", flat=True))
    why = _why_not(p)
    return {"can_post": why is None, "why_not": why, "can_like": CM._can_vote(p), "page": page, "more": more,
            "posts": [_json(x, p, x.n, x.pk in liked) for x in rows],
            "limits": {"title": TITLE_MAX, "text": TEXT_MAX, "per_day": PER_DAY, "pending": MAX_PENDING,
                       "alt": ALT_MAX, "upload": CI.MAX_UPLOAD, "side": IMAGE_SIDE}}


def _picture(upload, alt) -> tuple[bytes, str]:
    if upload.size > CI.MAX_UPLOAD:
        raise GameError(f"Arquivo grande demais: o limite é {CI.MAX_UPLOAD // 1024} KB.")
    alt = _clean(alt, "Descrição da imagem", ALT_MAX)
    with _converting:
        return CI.convert(upload.read(), IMAGE_SIDE, IMAGE_PIXELS), alt


@transaction.atomic
def create(p: Player, body: dict, upload=None) -> dict:
    try:
        nonce = UUID(body.get("nonce"))
    except (ValueError, TypeError, AttributeError) as e:
        raise GameError("Identificador de envio inválido.") from e
    p = Player.objects.select_for_update(no_key=True).get(pk=p.pk)     # os limites valem com pedidos simultâneos
    previous = Post.objects.filter(author=p, nonce=nonce).first()
    if previous:
        return {"id": previous.pk}
    why = _why_not(p)
    if why:
        raise GameError(why)
    if body.get("rules") is not True:
        raise GameError("Aceite as regras do Mural para publicar.")
    kind = body.get("kind")
    if kind not in Post.Kind.values:
        raise GameError("Escolha Dica ou Ideia para o jogo.")
    title = _clean(body.get("title"), "Título", TITLE_MAX)
    text = _clean(body.get("text"), "Texto", TEXT_MAX, lines=True)
    mine = Post.objects.filter(author=p)
    if mine.filter(created__gt=timezone.now() - timedelta(days=1)).count() >= PER_DAY:
        raise GameError(f"Você pode enviar até {PER_DAY} posts por dia.")
    if mine.filter(status=Post.Status.PENDING).count() >= MAX_PENDING:
        raise GameError(f"Você já tem {MAX_PENDING} posts aguardando análise.")
    picture = _picture(upload, body.get("alt")) if upload is not None else None   # só depois dos limites
    post = Post.objects.create(author=p, nonce=nonce, kind=kind, title=title, text=text)
    if picture:
        data, alt = picture
        PostImage.objects.create(post=post, data=data, alt=alt, digest=hashlib.sha256(data).hexdigest()[:16])
    return {"id": post.pk}


def image(p: Player, user, post_id: int) -> tuple[bytes, bool]:
    """Bytes e se é pública. Fora do ar (pendente ou retida), só o autor e a moderação veem."""
    public = _visible(p).filter(pk=post_id).exists()
    if not public and not can_moderate(user) and not Post.objects.filter(pk=post_id, author=p).exists():
        raise Http404("imagem não encontrada")
    data = PostImage.objects.filter(post_id=post_id).values_list("data", flat=True).first()
    if data is None:
        raise Http404("imagem não encontrada")
    return bytes(data), public


def _target(p: Player, post_id: int) -> Post:
    """Post publicado que `p` enxerga, travado para escrita."""
    post = Post.objects.select_for_update().filter(pk=post_id).first()
    if post is None or not _visible(p).filter(pk=post_id).exists():
        raise Http404("post não encontrado")
    return post


@transaction.atomic
def like(p: Player, post_id: int, liked) -> dict:
    if not CM._can_vote(p):
        raise GameError("Escolha um nick para curtir.")
    if not isinstance(liked, bool):
        raise GameError("Requisição inválida.")
    post = _target(p, post_id)
    if post.author_id == p.pk:
        raise GameError("Não dá para curtir o próprio post.")
    if liked:
        PostLike.objects.get_or_create(post=post, player=p)
    else:
        PostLike.objects.filter(post=post, player=p).delete()
    return {"id": post.pk, "liked": liked, "likes": post.likes.count()}


@transaction.atomic
def report(p: Player, post_id: int, category) -> dict:
    if not CM._can_vote(p):
        raise GameError("Escolha um nick para denunciar.")
    if category not in PostReport.Category.values:
        raise GameError("Escolha uma categoria de denúncia.")
    if PostReport.objects.filter(post_id=post_id, reporter=p).exists():
        return {"ok": True}                                  # já denunciado, mesmo que tenha saído do ar
    post = _target(p, post_id)
    if post.author_id == p.pk:
        raise GameError("Não dá para denunciar o próprio post.")
    PostReport.objects.get_or_create(post=post, reporter=p, defaults={"category": category})
    if post.reports.filter(handled=False).count() >= HOLD_REPORTS:
        post.status = Post.Status.HELD
        post.save(update_fields=["status"])
    return {"ok": True}


def _erase(post: Post, status: str, reason: str = "") -> None:
    post.status, post.reason = status, reason
    post.title = post.text = post.reply = post.reply_status = ""
    post.save()
    PostImage.objects.filter(post=post).delete()
    post.likes.all().delete()
    post.reports.filter(handled=False).update(handled=True)


@transaction.atomic
def delete_own(p: Player, post_id: int) -> dict:
    post = Post.objects.select_for_update().filter(pk=post_id, author=p).exclude(status=Post.Status.DELETED).first()
    if post is None:
        raise Http404("post não encontrado")
    _erase(post, Post.Status.DELETED)
    return {"ok": True}


# --- Moderação --------------------------------------------------------------------------------------------------

def _queue():
    """Aguardando análise, tirados do ar por denúncia e publicados com denúncia aberta."""
    reported = PostReport.objects.filter(handled=False).values("post_id")
    return Post.objects.filter(Q(status__in=(Post.Status.PENDING, Post.Status.HELD))
                               | Q(status=Post.Status.PUBLISHED, pk__in=reported))


def _panel_json(post: Post) -> dict:
    reports: dict = {}
    for r in post.reports.all():
        if not r.handled:
            reports[r.get_category_display()] = reports.get(r.get_category_display(), 0) + 1
    return {"id": post.pk, "kind": post.kind, "title": post.title, "text": post.text, "status": post.status,
            "author": _name(post.author), "author_id": post.author_id,
            "suspended": hasattr(post.author, "post_suspension"), "reports": reports,
            "image": _image_json(post), "date": post.created.isoformat(), "reply_status": post.reply_status, "reply": post.reply}


def panel_state(user) -> dict:
    def rows(qs):
        qs = _with_picture(qs.select_related("author__user", "author__post_suspension").prefetch_related("reports"))
        return [_panel_json(x) for x in qs[:PANEL_LIMIT]]

    queue = _queue().order_by("created", "pk")
    return {"queue": rows(queue), "waiting": queue.count(),
            "published": rows(Post.objects.filter(status=Post.Status.PUBLISHED).order_by("-published", "-pk")),
            "can_answer": CM.can_manage(user), "replies": Post.Reply.choices}


def _log(actor, action: str, post: Post | None = None, player_id: int | None = None, detail: str = "") -> None:
    PostLog.objects.create(actor=actor, action=action, post_ref=post.pk if post else None,
                           player_ref=player_id, detail=detail[:REASON_MAX])


def _reason(body: dict) -> str:
    value = body.get("reason")
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > REASON_MAX:
        raise GameError(f"Informe um motivo de até {REASON_MAX} caracteres.")
    return value.strip()


@transaction.atomic
def moderate(actor, post_id: int, action: str, body: dict) -> None:
    post = Post.objects.select_for_update().filter(pk=post_id).first()
    if post is None:
        raise Http404("post não encontrado")
    detail = ""
    if action == "approve":                       # aprova o novo, devolve o retido ou mantém o denunciado
        if not _queue().filter(pk=post.pk).exists():
            raise GameError("Este post não está na fila.")
        post.status, post.published = Post.Status.PUBLISHED, post.published or timezone.now()
        post.save(update_fields=["status", "published"])
        post.reports.filter(handled=False).update(handled=True)
    elif action in ("reject", "remove"):
        allowed = (Post.Status.PENDING,) if action == "reject" else (Post.Status.PUBLISHED, Post.Status.HELD)
        if post.status not in allowed:
            raise GameError("O estado deste post mudou. Recarregue a fila.")
        detail = _reason(body)
        _erase(post, Post.Status.REJECTED if action == "reject" else Post.Status.REMOVED, detail)
    elif action == "reply":
        if not CM.can_manage(actor):
            raise WalletError("Só a administração responde posts.", status=403)
        if post.status != Post.Status.PUBLISHED:
            raise GameError("Só um post publicado recebe resposta.")
        status = body.get("status") or ""
        if status and status not in Post.Reply.values:
            raise GameError("Situação inválida.")
        text = body.get("text") or ""
        if not isinstance(text, str) or len(text.strip()) > REPLY_MAX or (text.strip() and not status):
            raise GameError(f"Resposta: até {REPLY_MAX} caracteres, junto de uma situação.")
        post.reply_status, post.reply = status, text.strip()
        post.save(update_fields=["reply_status", "reply"])
        detail = status
    else:
        raise Http404("ação desconhecida")
    _log(actor, action, post, post.author_id, detail)


@transaction.atomic
def suspend(actor, player_id: int, action: str, body: dict) -> None:
    if action not in ("suspend", "resume"):
        raise Http404("ação desconhecida")
    player = Player.objects.select_for_update(no_key=True).filter(pk=player_id).first()
    if player is None:
        raise Http404("conta não encontrada")
    reason = _reason(body)
    if action == "suspend":
        PostSuspension.objects.update_or_create(player=player, defaults={"reason": reason})
    else:
        PostSuspension.objects.filter(player=player).delete()
    _log(actor, action, player_id=player.pk, detail=reason)
