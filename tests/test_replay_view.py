"""Replay visto do outro lado (PLAN-DOTA86-062 Lote C): trocar os lados não perde nem inventa nada."""
import json
from pathlib import Path

from dota86.replay_view import swap_sides

FIX = Path(__file__).parent / "fixtures" / "battle_sample.json"
REPLAYS = [m.get("replay", m) for m in json.loads(FIX.read_text(encoding="utf-8"))]


def test_swapping_twice_returns_the_original():
    for replay in REPLAYS:
        assert swap_sides(swap_sides(replay)) == replay


def test_original_is_not_modified():
    for replay in REPLAYS:
        before = json.dumps(replay, sort_keys=True)
        swap_sides(replay)
        assert json.dumps(replay, sort_keys=True) == before


def test_winner_bar_and_win_chance_flip():
    for replay in REPLAYS:
        out = swap_sides(replay)
        assert out["winner"] != replay["winner"]
        assert out["bar"] == (-replay["bar"] if replay["bar"] else replay["bar"])
        assert out["win"]["start"] == round(100 - replay["win"]["start"], 1)
        assert out["reason"] == replay["reason"] and out["minutes"] == replay["minutes"]
        assert out["lanes"] == replay["lanes"] and out["structures"] == replay["structures"]


def test_heroes_stats_and_shops_change_sides():
    for replay in REPLAYS:
        out = swap_sides(replay)
        assert out["heroes"]["A"] == replay["heroes"]["B"] and out["heroes"]["B"] == replay["heroes"]["A"]
        assert out["stats"]["A"] == replay["stats"]["B"]
        assert [s["side"] for s in out["shops"]] == ["B" if s["side"] == "A" else "A" for s in replay["shops"]]
        assert [s["hero"] for s in out["shops"]] == [s["hero"] for s in replay["shops"]]


def test_every_event_swaps_both_teams():
    for replay in REPLAYS:
        out = swap_sides(replay)
        assert len(out["events"]) == len(replay["events"])
        for old, new in zip(replay["events"], out["events"]):
            assert (new["a"], new["b"]) == (old["b"], old["a"])
            assert (new["pw_a"], new["pw_b"]) == (old["pw_b"], old["pw_a"])
            assert new["alive"] == {"A": old["alive"]["B"], "B": old["alive"]["A"]}
            assert new["dead"]["A"] == old["dead"]["B"]
            assert new["hp"]["A"] == old["hp"]["B"]
            assert [k["side"] for k in new["kills"]] == ["B" if k["side"] == "A" else "A" for k in old["kills"]]
            assert [k["victim"] for k in new["kills"]] == [k["victim"] for k in old["kills"]]
            assert [f["side"] for f in new["fell"]] == ["B" if f["side"] == "A" else "A" for f in old["fell"]]
            assert (new["push"] or {}).get("side") == {"A": "B", "B": "A"}.get((old["push"] or {}).get("side"))
            assert new["seq"] == old["seq"] and new["t"] == old["t"]


def test_empty_replay_is_left_alone():
    assert swap_sides({}) == {}
