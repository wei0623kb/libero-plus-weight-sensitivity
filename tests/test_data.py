#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据完整性测试：表 2 的十个配置 × 七类扰动 + 官方 Total 列。

数值出处：LIBERO-Plus (CVPR 2026) 正式版论文 Table 2，
https://openaccess.thecvf.com/content/CVPR2026/papers/Fei_LIBERO-Plus_A_Progressive_Robustness_Benchmark_for_Visual-Language-Action_Models_CVPR_2026_paper.pdf
核对日期 2026-12-25。若上游论文更新版本，先改 data/ 再改这里的期望值。
"""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))

import analyze  # noqa: E402

CATS = ['camera', 'robot_initial_state', 'language', 'light',
        'background', 'noise', 'layout']

# 官方 Table 2 的 Total 列（不是七类的算术平均，原表按任务数加权）
OFFICIAL_TOTAL = {
    'OpenVLA': 15.6, 'OpenVLA-OFT': 69.6, 'OpenVLA-OFT_w': 55.8,
    'OpenVLA-OFT_m': 67.9, 'pi0': 53.6, 'pi0-fast': 61.6,
    'RIPT-VLA': 68.4, 'UniVLA': 42.9, 'NORA': 39.0, 'WorldVLA': 25.0,
}


class TestData(unittest.TestCase):
    def setUp(self):
        self.rows = []
        with open(analyze.CSV, newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                self.rows.append(r)

    def test_row_count(self):
        self.assertEqual(len(self.rows), 10)
        self.assertEqual({r['model'] for r in self.rows}, set(OFFICIAL_TOTAL))

    def test_columns_present(self):
        for r in self.rows:
            for c in CATS + ['total']:
                self.assertIn(c, r, f'{r["model"]} 缺少列 {c}')

    def test_values_in_range(self):
        for r in self.rows:
            for c in CATS + ['total']:
                v = float(r[c])
                self.assertGreaterEqual(v, 0.0, f'{r["model"]}.{c}')
                self.assertLessEqual(v, 100.0, f'{r["model"]}.{c}')

    def test_one_decimal_precision(self):
        """原表一位小数：四舍五入后与自身相等（防止录入时多写了尾数）。"""
        for r in self.rows:
            for c in CATS + ['total']:
                v = float(r[c])
                self.assertAlmostEqual(v, round(v, 1), places=9,
                                       msg=f'{r["model"]}.{c} 不是一位小数')

    def test_total_matches_official_table(self):
        for r in self.rows:
            self.assertAlmostEqual(float(r['total']), OFFICIAL_TOTAL[r['model']],
                                   places=1, msg=f'{r["model"]} 的 Total 与官方表 2 不一致')

    def test_equal_weight_mean_differs_from_total(self):
        """Total ≠ 七类算术平均：这个差额正是等权口径要被单独报告的理由。"""
        for r in self.rows:
            m = sum(float(r[c]) for c in CATS) / 7
            self.assertGreater(abs(m - float(r['total'])), 0.05,
                               f'{r["model"]}: 等权均值与 Total 意外相等')


if __name__ == '__main__':
    unittest.main()
