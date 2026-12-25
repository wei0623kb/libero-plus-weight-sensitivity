#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""不确定性传播：给每个分项成功率加上抽样噪声，重算首位归属与 rho 的分布。

原论文只报告点估计。若某一类成功率由 n 次 rollout 汇总而来，其标准误约为
sqrt(p(100-p)/n)（p 以百分点计）。按该噪声模型重复抽样，回答两个问题：
  1. 在假设的噪声模型下，等权首位能在多大比例的模拟中保持独占？
  2. rho 在这些模拟中摆动的幅度有多大？

模型性质（引用本文结果时必须连带说明，否则容易过度解读）：
  * 这是"基于二项标准误的正态近似"，不是精确的二项抽样——噪声取自 N(0, SE)
    并截断到 [0, 100]，成功率接近 0 或 100 时二项分布明显偏斜，区间会被高估。
  * 假设各模型、各类别相互独立。真实评测通常在同一批任务上跑所有模型（配对），
    独立性假设会改变分差方差的估计，方向取决于配置间的相关性（正相关则本脚本
    低估首位频率，负相关则相反），本脚本未做配对校正。
  * rho 只在"首位仍由 LEADER 独占"的重抽样中统计，因此它是一个条件分布：
    给定首位不变，门槛还能摆到哪里。它和首位频率一起看才有意义。

用法:
    python src/uncertainty.py            # n = 200 / 500 / 1000 三档
    python src/uncertainty.py 800 20000  # 指定 n 与抽样次数
"""
import csv
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, '..', 'data', 'libero_plus_table2.csv')
CATS = ['camera', 'robot_initial_state', 'language', 'light',
        'background', 'noise', 'layout']
LEADER = 'OpenVLA-OFT'
RIVAL = 'OpenVLA-OFT_m'


def load():
    names, M = [], []
    with open(CSV, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            names.append(r['model'])
            M.append([float(r[c]) for c in CATS])
    return names, M


def rho(a, b):
    g = [a[k] - b[k] for k in range(7)]
    need = sum(g) / 7
    if need <= 1e-12:
        return 0.0
    dst = min(range(7), key=lambda k: g[k])
    rem, delta = need, 0.0
    for k in sorted(range(7), key=lambda k: -g[k]):
        if k == dst:
            continue
        unit = g[k] - g[dst]
        if unit <= 1e-12:
            return float('inf')
        w = rem / unit
        if w <= 1 / 7 + 1e-12:
            return delta + w
        delta += 1 / 7
        rem -= unit / 7
    return float('inf')


def percentile(xs, q):
    xs = sorted(xs)
    if not xs:
        return float('nan')
    k = (len(xs) - 1) * q
    lo, hi = int(math.floor(k)), int(math.ceil(k))
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def stats(names, M, n, draws=4000, seed=0):
    """返回该 n 下的首位分布与 rho 分位数。"""
    rnd = random.Random(seed)
    se = [[math.sqrt(max(p, 1e-6) * (100 - max(p, 1e-6)) / n) for p in row] for row in M]
    li = names.index(LEADER)
    lead = [0] * len(names)
    rhos, rival_hit = [], 0
    for _ in range(draws):
        S = [[min(100.0, max(0.0, row[k] + rnd.gauss(0, se[i][k]))) for k in range(7)]
             for i, row in enumerate(M)]
        means = [sum(r) / 7 for r in S]
        best = max(means)
        win = [i for i, s in enumerate(means) if abs(s - best) < 1e-12]
        if len(win) == 1:
            lead[win[0]] += 1
        if win == [li]:
            cand = sorted((rho(S[li], S[j]), names[j]) for j in range(len(names)) if j != li)
            rhos.append(cand[0][0] * 100)
            if cand[0][1] == RIVAL:
                rival_hit += 1
    return {
        'n': n, 'draws': draws, 'lead': lead, 'names': names,
        'p_leader': lead[li] / draws * 100,
        'rho_med': percentile(rhos, .5),
        'rho_lo': percentile(rhos, .025),
        'rho_hi': percentile(rhos, .975),
        'rival_hit': (rival_hit / len(rhos) * 100) if rhos else float('nan'),
        'se_cat': se[li][0],
    }


def run(names, M, n, draws):
    s = stats(names, M, n, draws)
    print(f'\n== n={n} 次/类，正态近似重抽样 {draws} 次 ==')
    print(f'{LEADER} 保持独占首位的模拟频率 : {s["p_leader"]:5.1f}%'
          f'（该模型下的条件频率，非概率置信区间）')
    top = sorted(zip(names, s['lead']), key=lambda t: -t[1])[:3]
    print('  前三：' + '，'.join(f'{k} {v/draws*100:.1f}%' for k, v in top))
    print(f'rho 中位数      : {s["rho_med"]:.2f} pp   '
          f'条件 95% 分位 [{s["rho_lo"]:.2f}, {s["rho_hi"]:.2f}]（仅统计首位不变的模拟）')
    print(f'最近竞争者={RIVAL} 的占比: {s["rival_hit"]:.1f}%（条件于首位不变）')
    print(f'单类标准误约 ±{s["se_cat"]:.2f} pp（n={n}，二项标准误，误差按正态近似）')


def main():
    names, M = load()
    if len(sys.argv) >= 2:
        run(names, M, int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4000)
    else:
        for n in (200, 500, 1000):
            run(names, M, n, 4000)


if __name__ == '__main__':
    main()
