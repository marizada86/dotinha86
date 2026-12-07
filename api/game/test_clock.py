"""Relógio do jogo (PLAN-DOTA86-065, B-001): os horários de reset que o `me` entrega à barra do dia."""
from datetime import datetime

from django.test import Client, TestCase, override_settings
from django.utils import timezone

from . import clock as CK
from . import services as S
from . import sponsorship as SPN
from . import views as V
from . import wheel as WH
from .tests import make_player

# dezembro de 2026: dia 6 é domingo, dia 7 é segunda
OFF = {"DOTA86_WHEEL_ON": False, "DOTA86_SPONSORSHIP_ON": False,
       "DOTA86_MISSIONS_START": "2026-12-05", "DOTA86_MISSIONS_CYCLE_START": ""}
ON = {**OFF, "DOTA86_WHEEL_ON": True, "DOTA86_SPONSORSHIP_ON": True}


def at(day, hour, minute=0, month=12):
    return datetime(2026, month, day, hour, minute, tzinfo=timezone.get_default_timezone())


def player(name="relogio", **kw):
    kw.setdefault("starter_chests_left", 0)
    return make_player(name, **kw)


def marks(out):
    return {datetime.fromisoformat(m["at"]): m["items"] for m in out["marks"]}


def next_of(out, item):
    now = datetime.fromisoformat(out["now"])
    return min(when for when, items in marks(out).items() if when > now and item in items)


def later(out):
    return {item: datetime.fromisoformat(e["at"]) for e in out["later"] for item in e["items"]}


@override_settings(**ON)
class ClockMarksTest(TestCase):
    def test_day_runs_from_midnight_to_midnight_with_every_mark(self):
        out = CK.state(player(), at(7, 13, 12))
        self.assertEqual(datetime.fromisoformat(out["now"]), at(7, 13, 12))
        self.assertEqual(datetime.fromisoformat(out["day_start"]), at(7, 0))
        self.assertEqual(datetime.fromisoformat(out["day_end"]), at(8, 0))
        everything = ["daily", "singles", "wheel", "sponsorship"]
        self.assertEqual(marks(out), {
            at(7, 0): everything, at(7, 8): ["singles", "wheel", "sponsorship"], at(7, 14): ["sponsorship"],
            at(7, 16): ["singles", "wheel"], at(7, 20): ["sponsorship"], at(8, 0): everything,
        })
        self.assertEqual(list(marks(out)), sorted(marks(out)))

    def test_next_reset_matches_the_server_rules_around_the_boundaries(self):
        p = player()
        for now in (at(7, 0), at(7, 7, 59), at(7, 8), at(7, 13, 59), at(7, 14), at(7, 16), at(7, 23, 59)):
            with self.subTest(now=now):
                out = CK.state(p, now)
                self.assertEqual(next_of(out, "singles"), S.singles_window_bounds(now)[1])
                self.assertEqual(next_of(out, "wheel"), datetime.fromisoformat(WH._next_window_at(now.replace(tzinfo=None))))
                self.assertEqual(next_of(out, "sponsorship"),
                                 datetime.fromisoformat(SPN._next_window_at(now.replace(tzinfo=None))))
                self.assertEqual(next_of(out, "daily").date().toordinal(), now.date().toordinal() + 1)

    def test_features_off_do_not_appear(self):
        p = player()
        with override_settings(**OFF):
            out = CK.state(p, at(7, 13))
        self.assertEqual(marks(out), {at(7, 0): ["daily", "singles"], at(7, 8): ["singles"],
                                      at(7, 16): ["singles"], at(8, 0): ["daily", "singles"]})
        self.assertNotIn("wheel_pool", later(out))

    def test_playtester_has_no_sponsorship_and_locked_wheel_has_no_spins(self):
        out = CK.state(player(playtester=True, starter_chests_left=3), at(7, 13))
        found = {item for items in marks(out).values() for item in items}
        self.assertEqual(found, {"daily", "singles"})
        self.assertIn("wheel_pool", later(out))              # o pool troca para todos


@override_settings(**ON)
class ClockLaterTest(TestCase):
    def test_week_turns_on_monday_midnight(self):
        p = player()
        sunday, monday = CK.state(p, at(6, 23, 59)), CK.state(p, at(7, 0))
        self.assertEqual(later(sunday)["wheel_pool"], at(7, 0))
        self.assertEqual(later(sunday)["mission_week"], at(7, 0))
        self.assertEqual(later(monday)["wheel_pool"], at(14, 0))
        self.assertEqual(later(monday)["mission_week"], at(14, 0))

    def test_without_cycle_shows_the_month(self):
        out = CK.state(player(), at(7, 13))
        self.assertEqual(later(out)["mission_month"], datetime(2027, 1, 1, tzinfo=timezone.get_default_timezone()))
        self.assertNotIn("mission_cycle", later(out))

    def test_active_cycle_shows_its_end_instead_of_the_month(self):
        p = player()
        with override_settings(DOTA86_MISSIONS_CYCLE_START="2026-12-07"):
            first = CK.state(p, at(7, 0))
            last = CK.state(p, at(3, 23, 59, month=1).replace(year=2027))
            second = CK.state(p, at(4, 0, month=1).replace(year=2027))
        end = datetime(2027, 1, 4, tzinfo=timezone.get_default_timezone())
        self.assertEqual(later(first)["mission_cycle"], end)
        self.assertEqual(later(last)["mission_cycle"], end)
        self.assertEqual(later(second)["mission_cycle"], datetime(2027, 2, 1, tzinfo=timezone.get_default_timezone()))
        self.assertNotIn("mission_month", later(first))

    def test_future_cycle_hides_a_month_that_will_not_close_before_it(self):
        with override_settings(DOTA86_MISSIONS_CYCLE_START="2026-12-14"):
            out = CK.state(player(), at(7, 13))
        self.assertEqual(set(later(out)), {"wheel_pool", "mission_week"})

    def test_missions_not_started_are_left_out(self):
        with override_settings(DOTA86_MISSIONS_START="2026-12-20"):
            out = CK.state(player(), at(7, 13))
        self.assertEqual(set(later(out)), {"wheel_pool"})

    def test_same_instant_is_grouped_and_sorted(self):
        out = CK.state(player(), at(7, 13))
        self.assertEqual(out["later"][0]["items"], ["wheel_pool", "mission_week"])
        instants = [datetime.fromisoformat(e["at"]) for e in out["later"]]
        self.assertEqual(instants, sorted(set(instants)))


@override_settings(**ON)
class ClockRouteTest(TestCase):
    def test_me_carries_the_clock(self):
        p = player()
        c = Client()
        c.force_login(p.user)
        data = c.get("/api/me").json()
        self.assertEqual(data["clock"]["day_end"], V._day_resets_at())
        self.assertEqual(data["clock"]["marks"][-1]["at"], data["today"]["resets_at"])
