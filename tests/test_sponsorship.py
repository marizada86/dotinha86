"""Patrocínio (PLAN-DOTA86-064, B-001): taxa por carta, faixas, janelas e a regra do mínimo."""
import unittest
from datetime import datetime, timedelta

from dota86 import economy as E
from dota86 import sponsorship as P


def at(day: int, hour: int) -> datetime:
    return datetime(2026, 12, day, hour, 30)


class RateTests(unittest.TestCase):
    def test_only_teams_and_pros_pay(self):
        for kind in ("hero", "item", "item_complete", "item_initial", "coringa"):
            self.assertEqual(P.card_rate(kind, "legendary"), 0)
        self.assertEqual(P.card_rate("pro", "mythic"), 0)

    def test_table_of_the_plan(self):
        self.assertEqual(P.PRO_RATE, {"common": 16, "rare": 50, "epic": 140, "legendary": 430})
        self.assertEqual([P.card_rate("team", r) for r in P.PRO_RATE], [32, 100, 280, 860])

    def test_team_pays_double_the_pro_of_the_same_rarity(self):
        for rarity in P.PRO_RATE:
            self.assertEqual(P.card_rate("team", rarity), 2 * P.card_rate("pro", rarity))

    def test_rate_climbs_about_x3_per_rarity_like_dismantle(self):
        values = [E.DISMANTLE[r] for r in P.PRO_RATE]
        for rarity, value in zip(P.PRO_RATE, values):
            self.assertAlmostEqual(P.card_rate("pro", rarity) / P.CP / value, 0.016, delta=0.004)

    def test_every_copy_pays(self):
        self.assertEqual(P.account_rate([("pro", "common")] * 5), 5 * 16)
        self.assertEqual(P.account_rate([("pro", "rare"), ("team", "epic"), ("hero", "legendary")]), 50 + 280)

    def test_fusion_never_lowers_the_rate(self):
        for low, high in (("common", "rare"), ("rare", "epic"), ("epic", "legendary")):
            self.assertGreater(P.card_rate("pro", high), 2 * P.card_rate("pro", low))
            self.assertGreater(P.card_rate("team", high), 2 * P.card_rate("team", low))


class BandTests(unittest.TestCase):
    def test_values_of_the_plan_table(self):
        # taxa bruta em cP/dia -> cP/dia pagos (régua de 20 Pontos por dia)
        for raw, paid in ((0, 0), (160, 160), (1000, 1000), (2000, 1850), (2440, 2114), (10000, 3540), (30000, 3940),
                          (105000, 5440)):
            self.assertEqual(P.daily_income(raw), paid, raw)

    def test_each_band_only_pays_its_own_part(self):
        self.assertEqual(P.daily_income(P.BAND_EDGES[0]), P.BAND_EDGES[0])      # a 1ª faixa paga 100%
        step = 1000
        before = P.daily_income(P.BAND_EDGES[-1])
        self.assertEqual(P.daily_income(P.BAND_EDGES[-1] + step) - before, step * P.BAND_PERCENT[-1] // 100)

    def test_a_new_card_always_pays_something_and_never_more_than_the_raw_rate(self):
        previous = 0
        for raw in range(0, 200_000, 137):
            paid = P.daily_income(raw)
            self.assertLessEqual(paid, raw)
            self.assertGreaterEqual(paid, previous)
            previous = paid
        self.assertGreater(P.daily_income(500_000 + 430), P.daily_income(500_000))     # até uma Lendária nova paga na cauda de 2%

    def test_marginal_rate_never_goes_up(self):
        slopes = []
        for raw in range(0, 120_000, 1000):
            slopes.append(P.daily_income(raw + 1000) - P.daily_income(raw))
        self.assertEqual(slopes, sorted(slopes, reverse=True))

    def test_edges_are_the_ruler_times_the_plan_multipliers(self):
        self.assertEqual(P.BAND_EDGES, (1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000))
        self.assertEqual(len(P.BAND_PERCENT), len(P.BAND_EDGES) + 1)


class WindowTests(unittest.TestCase):
    def test_four_windows_a_day_at_00_08_14_20(self):
        slots = [P.window_index(at(7, h)) - P.window_index(at(7, 0)) for h in (0, 7, 8, 13, 14, 19, 20, 23)]
        self.assertEqual(slots, [0, 0, 1, 1, 2, 2, 3, 3])

    def test_next_day_continues_the_count(self):
        self.assertEqual(P.window_index(at(8, 0)), P.window_index(at(7, 23)) + 1)
        self.assertEqual(P.window_index(at(8, 0)) - P.window_index(at(7, 0)), P.WINDOWS_PER_DAY)

    def test_the_month_and_year_boundaries_stay_consecutive(self):
        dec31 = datetime(2026, 12, 31, 21)
        jan1 = datetime(2027, 1, 1, 0, 5)
        self.assertEqual(P.window_index(jan1), P.window_index(dec31) + 1)

    def test_start_hour_of_a_window(self):
        base = P.window_index(at(7, 0))
        self.assertEqual([P.window_start_hour(base + i) for i in range(4)], [0, 8, 14, 20])

    def test_pending_windows(self):
        self.assertEqual(P.pending_windows(None, 500), 1)       # nunca resgatou: a atual
        self.assertEqual(P.pending_windows(500, 500), 0)
        self.assertEqual(P.pending_windows(500, 501), 1)
        self.assertEqual(P.pending_windows(500, 502), 2)        # a atual mais UMA guardada
        self.assertEqual(P.pending_windows(500, 900), 2)        # o resto se perde
        self.assertEqual(P.pending_windows(500, 400), 0)        # relógio para trás não paga


class ClaimTests(unittest.TestCase):
    W = P.window_index(at(7, 0))

    def test_first_claim_pays_the_current_window_at_the_current_rate(self):
        c = P.claim(None, 2000, self.W)
        self.assertEqual((c.windows, c.rate, c.daily), (1, 2000, 1850))
        self.assertEqual(c.points, 4)                           # 1850 / 4 = 462 cP = 4 Pontos
        self.assertEqual(c.state.window, self.W)
        self.assertEqual(c.points * 400 + c.state.carry, 1850)

    def test_same_window_twice_pays_nothing_and_keeps_the_state(self):
        first = P.claim(None, 5000, self.W)
        again = P.claim(first.state, 5000, self.W)
        self.assertEqual((again.points, again.windows), (0, 0))
        self.assertEqual(again.state, first.state)

    def test_one_missed_window_is_kept_but_only_one(self):
        state = P.State(self.W, 4000, 0)
        two = P.claim(state, 4000, self.W + 2)
        long = P.claim(state, 4000, self.W + 30)
        self.assertEqual(two.windows, 2)
        self.assertEqual((long.windows, long.points), (2, two.points))

    def test_buying_before_the_claim_pays_nothing_extra(self):
        state = P.State(self.W, 1000, 0)
        rich = P.claim(state, 100_000, self.W + 1)
        poor = P.claim(state, 1000, self.W + 1)
        self.assertEqual(rich.points, poor.points)
        self.assertEqual(rich.rate, 1000)
        self.assertEqual(rich.state.rate, 100_000)              # no resgate seguinte a nova coleção já vale

    def test_selling_before_the_claim_lowers_the_pay(self):
        state = P.State(self.W, 10_000, 0)
        kept = P.claim(state, 10_000, self.W + 2)
        sold = P.claim(state, 1000, self.W + 2)
        self.assertLess(sold.points, kept.points)
        self.assertEqual(sold.rate, 1000)

    def test_the_next_claim_uses_the_new_rate(self):
        state = P.claim(P.State(self.W, 1000, 0), 20_000, self.W + 1).state
        nxt = P.claim(state, 20_000, self.W + 2)
        self.assertEqual(nxt.rate, 20_000)
        self.assertEqual(nxt.daily, P.daily_income(20_000))

    def test_no_cards_pays_nothing_and_never_fails(self):
        c = P.claim(None, 0, self.W)
        self.assertEqual((c.points, c.daily), (0, 0))
        self.assertEqual(P.claim(c.state, 0, self.W + 1).points, 0)

    def test_claiming_every_window_loses_nothing_to_rounding(self):
        # 1,6 Ponto/dia = 160 cP/dia: 40 cP por janela, nunca inteiro sozinho
        state, total = None, 0
        window = self.W
        for _ in range(4 * 100):
            c = P.claim(state, 160, window)
            total += c.points
            state = c.state
            window += 1
        self.assertEqual(total, 160 * 100 // P.CP)              # 100 dias × 1,6 = 160 Pontos exatos

    def test_claiming_once_a_day_pays_two_windows_of_the_four(self):
        # o casual que volta a cada 24 h leva só 2 das 4 janelas (a atual e uma guardada)
        state, total = None, 0
        window = self.W
        for _ in range(100):
            c = P.claim(state, 10_000, window)
            total += c.points
            state = c.state
            window += 4
        every = 100 * P.daily_income(10_000) // P.CP            # 100 dias pagos por inteiro, em Pontos
        self.assertLess(total, every)
        self.assertAlmostEqual(total / every, 0.5, delta=0.02)

    def test_result_is_integer_and_deterministic(self):
        a = P.claim(P.State(self.W, 7777, 123), 8888, self.W + 2)
        b = P.claim(P.State(self.W, 7777, 123), 8888, self.W + 2)
        self.assertEqual(a, b)
        self.assertIsInstance(a.points, int)
        self.assertTrue(0 <= a.state.carry < 400)

    def test_module_never_pays_fragments_or_other_currencies(self):
        self.assertEqual(set(P.Claim.__dataclass_fields__), {"points", "windows", "rate", "daily", "state"})


class DayCycleTests(unittest.TestCase):
    def test_a_real_day_of_clock_times(self):
        state = None
        start = datetime(2026, 12, 7, 0, 1)
        got = []
        for step in range(8):                                   # a cada 3 h, durante um dia
            now = start + timedelta(hours=3 * step)
            c = P.claim(state, 5000, P.window_index(now))
            got.append(c.windows)
            state = c.state
        self.assertEqual(got, [1, 0, 0, 1, 0, 1, 0, 1])         # 00h | 09h (janela das 8) | 15h (14) | 21h (20)


if __name__ == "__main__":
    unittest.main()
