#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分析层测试：等权均值、最大后悔值、稳定半径 ρ、逐类剔除。"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))

import analyze  # noqa: E402

TOL = 5e-3  # 期望值按两位小数给出


class TestMean(unittest.TestCase):
    def setUp(self):
        self.data = analyze.load()
        self.d = dict(self.data)

    def test_equal_weight_mean_of_leader(self):
        self.assertAlmostEqual(analyze.mean(self.d['OpenVLA-OFT']), 71.40, delta=TOL)

    def test_all_means(self):
        expected = {'OpenVLA-OFT': 71.40, 'RIPT-VLA': 70.24, 'OpenVLA-OFT_m': 69.90,
                    'pi0-fast': 62.47, 'OpenVLA-OFT_w': 58.54, 'pi0': 56.13,
                    'UniVLA': 45.81, 'NORA': 40.50, 'WorldVLA': 25.61, 'OpenVLA': 16.27}
        for name, exp in expected.items():
            self.assertAlmostEqual(analyze.mean(self.d[name]), exp, delta=TOL, msg=name)

    def test_leader_margin_is_1_16(self):
        gap = analyze.mean(self.d['OpenVLA-OFT']) - analyze.mean(self.d['RIPT-VLA'])
        self.assertAlmostEqual(gap, 1.16, delta=TOL)


class TestRegret(unittest.TestCase):
    def setUp(self):
        self.data = analyze.load()

    def test_regret_values(self):
        expected = {'OpenVLA-OFT': 14.3, 'RIPT-VLA': 15.0, 'OpenVLA-OFT_m': 24.5,
                    'pi0-fast': 24.6, 'OpenVLA-OFT_w': 54.7, 'pi0': 51.3,
                    'UniVLA': 63.3, 'NORA': 66.2, 'WorldVLA': 76.5, 'OpenVLA': 84.6}
        for name, exp in expected.items():
            self.assertAlmostEqual(analyze.regret(self.data, name), exp, delta=0.05, msg=name)

    def test_regret_never_below_zero(self):
        for name, _ in self.data:
            self.assertGreaterEqual(analyze.regret(self.data, name), 0.0)


class TestRho(unittest.TestCase):
    def setUp(self):
        self.d = dict(analyze.load())
        self.lead = self.d['OpenVLA-OFT']

    def test_nearest_tie(self):
        """最近并列点 δ = 0.105634（即 10.56 个百分点）。"""
        self.assertAlmostEqual(analyze.rho(self.lead, self.d['OpenVLA-OFT_m']),
                               0.105634, delta=1e-5)

    def test_dominated_models_are_unreachable(self):
        """OpenVLA 与 WorldVLA 在七类上被逐项支配，任何非负权重都无法追平。"""
        for name in ('OpenVLA', 'WorldVLA'):
            self.assertEqual(analyze.rho(self.lead, self.d[name]), float('inf'), name)

    def test_other_thresholds(self):
        expected = {'RIPT-VLA': 0.8571, 'pi0-fast': 0.3241, 'OpenVLA-OFT_w': 0.3201,
                    'pi0': 0.5052, 'UniVLA': 0.3900, 'NORA': 0.5788}
        for name, exp in expected.items():
            self.assertAlmostEqual(analyze.rho(self.lead, self.d[name]), exp, delta=1e-4, msg=name)

    def test_weight_vector_stays_normalized(self):
        """转移 δ 后权重仍求和为 1：ρ 是 TV 距离，不是任意缩放。"""
        delta = analyze.rho(self.lead, self.d['OpenVLA-OFT_m'])
        g = [self.lead[k] - self.d['OpenVLA-OFT_m'][k] for k in range(7)]
        src = max(range(7), key=lambda k: g[k])
        dst = min(range(7), key=lambda k: g[k])
        w = [1 / 7] * 7
        w[src] -= delta
        w[dst] += delta
        self.assertAlmostEqual(sum(w), 1.0, places=12)
        self.assertGreaterEqual(min(w), -1e-12)

    def test_equal_vectors_tie_at_zero(self):
        """完全相同的两个配置：ρ = 0（已经是并列，不需要转移权重）。"""
        self.assertAlmostEqual(analyze.rho(self.lead, list(self.lead)), 0.0, places=12)


class TestLeaveOneOut(unittest.TestCase):
    def test_leave_one_category_out(self):
        """逐类剔除后的稳定半径（表 3），单位百分点。"""
        data = analyze.load()
        d = dict(data)
        expected = {0: 11.38, 1: 0.53, 2: 14.08, 3: 19.68, 4: 9.62, 5: 15.61, 6: 5.87}
        for drop, exp in expected.items():
            idx = [k for k in range(7) if k != drop]
            top = max(data, key=lambda t: analyze.mean([t[1][k] for k in idx]))[0]
            self.assertEqual(top, 'OpenVLA-OFT')
            cand = min((analyze.rho(d[top], d[nm], idx), nm) for nm, _ in data if nm != top)
            self.assertAlmostEqual(cand[0] * 100, exp, delta=0.005, msg=f'drop={drop}')


if __name__ == '__main__':
    unittest.main()
