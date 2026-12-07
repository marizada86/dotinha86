"""Imagem de opção de votação (PLAN-DOTA86-068): o servidor nunca guarda o arquivo enviado, só uma cópia regravada em
WebP, reduzida e sem metadados."""
from __future__ import annotations

import hashlib
from io import BytesIO

from django.db import transaction
from django.http import Http404
from PIL import Image, ImageOps, UnidentifiedImageError

from .models import CommunityLog, Poll, PollOption
from .services import GameError

MAX_UPLOAD = 900 * 1024            # o nginx da web aceita pedidos de até 1 MB
MAX_SIDE = 1024
MAX_PIXELS = 16_000_000
FORMATS = ("PNG", "JPEG", "WEBP")
BAD_FILE = "Envie uma imagem PNG, JPEG ou WebP válida."


def convert(data: bytes, max_side: int = MAX_SIDE, max_pixels: int = MAX_PIXELS) -> bytes:
    try:
        with Image.open(BytesIO(data), formats=FORMATS) as img:
            if img.width * img.height > max_pixels:
                raise GameError(f"Imagem grande demais: o limite é {max_pixels // 1_000_000} milhões de pixels.")
            out = ImageOps.exif_transpose(img)
            out = out.convert("RGBA" if out.has_transparency_data else "RGB")
            out.thumbnail((max_side, max_side))
            out.info = {}                                  # sem EXIF, perfil de cor ou comentário
            buf = BytesIO()
            out.save(buf, "WEBP", quality=88, method=4)
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError, Image.DecompressionBombError) as e:
        raise GameError(BAD_FILE) from e
    return buf.getvalue()


@transaction.atomic
def store(actor, option_id: int, upload) -> None:
    if upload is None:
        raise GameError(BAD_FILE)
    if upload.size > MAX_UPLOAD:
        raise GameError(f"Arquivo grande demais: o limite é {MAX_UPLOAD // 1024} KB.")
    option = PollOption.objects.defer("image").filter(pk=option_id).first()
    if option is None:
        raise Http404("opção não encontrada")
    poll = Poll.objects.select_for_update().get(pk=option.poll_id)
    if poll.status != Poll.Status.DRAFT or poll.kind != Poll.Kind.IMAGE:
        raise GameError("Imagem só entra em rascunho de votação de imagem.")
    data = convert(upload.read())
    PollOption.objects.filter(pk=option_id).update(image=data, image_hash=hashlib.sha256(data).hexdigest()[:16])
    CommunityLog.objects.create(actor=actor, action="poll_image", poll_ref=poll.pk)
