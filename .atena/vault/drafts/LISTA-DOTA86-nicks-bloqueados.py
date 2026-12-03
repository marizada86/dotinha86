"""APROVADA e aplicada em api/game/nick.py (2026-12-03, "Sim, aplique"): lista de bloqueio de nicks do Dota86. Contém palavras ofensivas, de propósito.
Rodar para conferir: PYTHONPATH=engine python -B .atena/vault/drafts/LISTA-DOTA86-nicks-bloqueados.py"""
import re

# bloqueia em qualquer parte do nick (termos que quase não aparecem dentro de palavra inocente)
TRECHOS = (
    # ódio e discriminação
    "nazi", "hitler", "heil", "kkk", "nigger", "nigga", "crioulo", "viado", "viadinho", "boiola", "sapatao", "traveco",
    "faggot", "retardado", "mongoloide",
    # violência sexual e crimes
    "estupr", "pedofil", "pedofilia", "molester", "rapist", "suicid",
    # sexual explícito
    "porra", "caralho", "buceta", "boceta", "xoxota", "xereca", "piroca", "punheta", "siririca", "boquete", "foder",
    "fodase", "fodido", "arrombad", "putaria", "porno", "penis", "vagina", "blowjob", "pussy", "fuck",
    # insultos fortes
    "filhodaputa", "filhadaputa", "fdp", "vagabund", "cuzao", "cuzinho", "babaca", "otario", "merda", "bosta",
    "bitch", "asshole", "motherfuck",
)
# bloqueia só se o nick inteiro for isto (dentro de outra palavra seriam falsos positivos)
EXATOS = ("cu", "cus", "puta", "puto", "pau", "rola", "anal", "gay", "sex", "sexo", "xxx", "kys", "rape", "cock", "dick",
          "shit", "cum", "tits", "ass")

LEET = str.maketrans("013457@$!", "oieastasi")
# palavras inocentes que contêm um trecho: são tiradas antes da comparação
EXCECOES = ("therapist", "aviador", "ignazi", "heilig")


def formas(nick: str) -> set[str]:
    """As leituras comparadas: sem dígitos e separadores (como hoje) e com os dígitos lidos como letras; cada uma
    também com letras repetidas reduzidas a uma ou a duas ("porrra" → "porra")."""
    low = nick.lower()
    base = {re.sub(r"[\d_-]", "", low), re.sub(r"[_-]", "", low).translate(LEET)}
    todas = base | {re.sub(r"(.)\1+", r"\1", f) for f in base} | {re.sub(r"(.)\1{2,}", r"\1\1", f) for f in base}
    for e in EXCECOES:
        todas = {f.replace(e, " ") for f in todas}
    return todas


def bloqueado(nick: str) -> str | None:
    f = formas(nick)
    for w in TRECHOS:
        if any(w in x for x in f):
            return w
    for w in EXATOS:
        if w in f:
            return w
    return None


if __name__ == "__main__":
    from dota86 import load_catalog

    cat = load_catalog()
    nomes = [x.name for g in (cat.heroes, cat.pros, cat.teams, cat.items) for x in g.values()]
    inocentes = """Curumim Cuiaba Circulo Documento Acumulado Assis Cassio Passaro Classico Sussurro Analise Banana Canal
        Paulo Paula Pauta Rolando Carola Controla Disputa Computador Deputado Reputado Sexta Sexteto Essex Dickens
        Hancock Peacock Cockpit Scrapes Grape Therapist Titsworth Nazare Ignazio Heiliger Pornchai Sapato Penisula
        Violino Viaduto Aviador Capitao86 Mariz Guilherme Marcos Gabriela Raposa Otavio Botafogo Shitake Cumulo Kyselka
        """.split()
    falsos = []
    for n in nomes + inocentes:
        nick = re.sub(r"[^A-Za-z0-9_-]", "", n)
        w = bloqueado(nick)
        if w:
            falsos.append((n, w))
    print(f"{len(nomes)} nomes do catálogo + {len(inocentes)} inocentes: {len(falsos)} barrados")
    for n, w in falsos:
        print(f"  {n}  <- {w}")
    ruins = ["Porra86", "p0rra", "P_O_R_R_A", "porrra", "xX_Hitler_Xx", "n4z1", "Caralh0", "v14d0", "puta", "cu123",
             "FDP_mid", "estuprador", "sh1t", "fuuuck", "b0st4"]
    passam = [n for n in ruins if not bloqueado(n)]
    print(f"{len(ruins)} variações ofensivas: {len(passam)} passam {passam}")
