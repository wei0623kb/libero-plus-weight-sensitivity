#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""不确定性传播：给每个分项成功率加上二项抽样噪声，重算首位归属与 rho 的分布。

原论文只报告点估计。若某一类成功率由 n 次 rollout 汇总而来，其标准误约为
sqrt(p(100-p)/n)（p 以百分点计）。按该噪声模型重复抽样，回答两个问题：
  1. 等权首位这件事本身有多确定？
  2. rho 的抽样波动有多大？

注意：这里假设各模型独立抽样。真实评测通常在同一批任务上跑所有模型（配对），
分差的方差会更小，因此本脚本给出的"首位概率"偏保守。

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
    print(f'\n== n={n} 次/类，抽样 {draws} 次 ==')
    print(f'{LEADER} 独占首位概率 : {s["p_leader"]:5.1f}%')
    top = sorted(zip(names, s['lead']), key=lambda t: -t[1])[:3]
    print('  前三：' + '，'.join(f'{k} {v/draws*100:.1f}%' for k, v in top))
    print(f'rho 中位数      : {s["rho_med"]:.2f} pp   '
          f'[{s["rho_lo"]:.2f}, {s["rho_hi"]:.2f}] (95%)')
    print(f'最近竞争者={RIVAL} 的占比: {s["rival_hit"]:.1f}%')
    print(f'单类标准误约 ±{s["se_cat"]:.2f} pp（n={n}）')


def main():
    names, M = load()
    if len(sys.argv) >= 2:
        run(names, M, int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4000)
    else:
        for n in (200, 500, 1000):
            run(names, M, n, 4000)


if __name__ == '__main__':
    main()
