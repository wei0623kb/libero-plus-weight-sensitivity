#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网格层测试：组合计数、间距归一化（除以 10N）、舍入界阈值（margin <= N）、并列判定。

其中 test_gap_normalization / test_rounding_threshold 是针对 v1.0 单位错误的回归测试：
旧版把间距除以 10 而不是 10N（高估 N 倍），并把阈值写成 margin <= 1（实为 0.1/N pp），
导致「≤ 0.1 pp」一列从 306/8 687/74 516 缩成 23/435/2 445。谁再改坏这两条，CI 会红。
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))

import grid  # noqa: E402


def comb(n, k):
    from math import comb as _c
    return _c(n, k)


class TestCompositions(unittest.TestCase):
    def test_count_matches_stars_and_bars(self):
        for N, m in [(10, 0), (10, 1), (20, 0), (20, 1)]:
            s = grid.summarize(N, m)
            self.assertEqual(s['combos'], comb(N - 7 * m + 6, 6), f'N={N}, m={m}')

    def test_composition_sum(self):
        flat = grid.compositions(13, 7)
        for vec in zip(*[flat] * 7):
            self.assertEqual(sum(vec), 13)
            self.assertTrue(all(a >= 0 for a in vec))

    def test_known_totals(self):
        self.assertEqual(grid.summarize(10, 0)['combos'], 8008)
        self.assertEqual(grid.summarize(20, 0)['combos'], 230230)


class TestGapNormalization(unittest.TestCase):
    def test_gap_divided_by_10N(self):
        """间距 = (最高分 − 次高分) / (10N)。N=10 时最小间距 0.01 pp，中位 0.92 pp。"""
        s = grid.summarize(10, 0)
        self.assertAlmostEqual(s['gap_pp_min'], 0.01, places=6)
        self.assertAlmostEqual(s['gap_pp_med'], 0.92, places=6)
        self.assertAlmostEqual(s['gap_pp_max'], 8.70, places=6)

    def test_gap_shrinks_as_grid_refines(self):
        """同一网格的最小间距应随 N 加密而变小：说明确实除以了 N。"""
        for m in (0, 1):
            g10 = grid.summarize(10, m)['gap_pp_min']
            g20 = grid.summarize(20, m)['gap_pp_min']
            self.assertLess(g20, g10 + 1e-12, f'm={m}')

    def test_margin_units_are_tenths_times_shares(self):
        """一个分数单位 = 0.1 pp × 一份权重，故 margin_int = gap_pp × 10N 必为整数。"""
        s = grid.summarize(10, 0)
        self.assertAlmostEqual(s['gap_pp_med'] * 10 * 10, 92.0, places=9)


class TestRoundingThreshold(unittest.TestCase):
    def test_threshold_is_margin_le_N(self):
        """≤ 0.1 pp 的整数判据是 margin <= N；N=10 时全部独占首位中应有 306 组。"""
        s = grid.summarize(10, 0)
        self.assertEqual(s['near_ties_all'], 306)
        self.assertEqual(s['near_ties_leader'], 156)
        self.assertEqual(s['solo_total'], 7992)
        self.assertAlmostEqual(s['near_ties_all'] / s['solo_total'] * 100, 3.83, delta=0.005)

    def test_regression_old_wrong_threshold(self):
        """旧实现 margins.count(1) 会得到 23，这是必须避免的回归。"""
        s = grid.summarize(10, 0)
        self.assertNotEqual(s['near_ties_all'], 23)

    def test_old_draft_column_is_reproducible(self):
        """v0 研究稿「超出误差界」列 = OFT 独占且间距 > 0.1 pp（N=30 行对应 m=1）。"""
        self.assertEqual(grid.summarize(10, 0)['beyond_leader'], 5392)
        self.assertEqual(grid.summarize(20, 0)['beyond_leader'], 167493)

    def test_near_and_beyond_partition_leader_wins(self):
        for N, m in [(10, 0), (10, 1), (20, 1)]:
            s = grid.summarize(N, m)
            self.assertEqual(s['near_ties_leader'] + s['beyond_leader'], s['leader_solo'],
                             f'N={N}, m={m}')


class TestSoloAndTies(unittest.TestCase):
    def test_leader_share(self):
        s = grid.summarize(20, 0)
        self.assertEqual(s['leader_solo'], 171870)
        self.assertAlmostEqual(s['leader_solo'] / s['combos'] * 100, 74.65, delta=0.005)

    def test_ties_counted_once(self):
        s = grid.summarize(10, 0)
        self.assertEqual(s['ties'], 16)
        self.assertEqual(s['solo_total'] + s['ties'], s['combos'])

    def test_identical_models_always_tie(self):
        """两个完全相同的配置：任何权重下都是并列，独占首位必然为 0。"""
        row = [10, 20, 30, 40, 50, 60, 70]
        data = (['A', 'B'], [row, list(row)])
        s = grid.summarize(10, 0, leader='A', data=data)
        self.assertEqual(s['solo_total'], 0)
        self.assertEqual(s['ties'], s['combos'])
        self.assertEqual(s['leader_solo'], 0)


if __name__ == '__main__':
    unittest.main()
