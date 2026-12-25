#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抽样层测试：种子可复现、标准误公式、条件分布的性质。"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))

import uncertainty  # noqa: E402


class TestUncertainty(unittest.TestCase):
    def setUp(self):
        self.names, self.M = uncertainty.load()

    def test_seed_reproducible(self):
        """同一 seed 必须给出完全相同的模拟结果（否则结果无法复现）。"""
        a = uncertainty.stats(self.names, self.M, 500, draws=300, seed=7)
        b = uncertainty.stats(self.names, self.M, 500, draws=300, seed=7)
        self.assertEqual(a['lead'], b['lead'])
        self.assertEqual(a['rho_med'], b['rho_med'])
        self.assertEqual(a['rho_lo'], b['rho_lo'])
        self.assertEqual(a['rho_hi'], b['rho_hi'])

    def test_different_seed_differs(self):
        a = uncertainty.stats(self.names, self.M, 500, draws=300, seed=1)
        b = uncertainty.stats(self.names, self.M, 500, draws=300, seed=2)
        self.assertNotEqual(a['lead'], b['lead'])

    def test_standard_error_formula(self):
        """SE = sqrt(p(100−p)/n)：领导者相机项 56.4、n=500 → ±2.22 pp。"""
        s = uncertainty.stats(self.names, self.M, 500, draws=50, seed=0)
        self.assertAlmostEqual(s['se_cat'], 2.22, delta=0.005)

    def test_se_shrinks_with_n(self):
        s1 = uncertainty.stats(self.names, self.M, 200, draws=50, seed=0)['se_cat']
        s2 = uncertainty.stats(self.names, self.M, 800, draws=50, seed=0)['se_cat']
        self.assertAlmostEqual(s1 / s2, 2.0, delta=0.01)  # 4 倍样本 → 一半标准误

    def test_leader_frequency_increases_with_n(self):
        p200 = uncertainty.stats(self.names, self.M, 200, draws=1200, seed=3)['p_leader']
        p1000 = uncertainty.stats(self.names, self.M, 1000, draws=1200, seed=3)['p_leader']
        self.assertLess(p200, p1000)
        self.assertAlmostEqual(uncertainty.stats(self.names, self.M, 500,
                                                draws=2000, seed=0)['p_leader'],
                               84.2, delta=3.0)

    def test_rho_is_conditional_and_positive(self):
        """ρ 只在首位仍属领导者的模拟中记录，因此是正值、且有界。"""
        s = uncertainty.stats(self.names, self.M, 500, draws=800, seed=0)
        self.assertGreater(s['rho_lo'], 0.0)
        self.assertLess(s['rho_lo'], s['rho_med'])
        self.assertLess(s['rho_med'], s['rho_hi'])
        self.assertLess(s['rho_hi'], 100.0)

    def test_rival_share_is_a_percentage(self):
        s = uncertainty.stats(self.names, self.M, 500, draws=800, seed=0)
        self.assertGreaterEqual(s['rival_hit'], 0.0)
        self.assertLessEqual(s['rival_hit'], 100.0)


if __name__ == '__main__':
    unittest.main()
