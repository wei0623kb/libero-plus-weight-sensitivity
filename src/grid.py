#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离散权重网格：把总权重分成 N 份，枚举全部权重向量，统计每个模型独占首位的比例。

规则（与论文 4.1 一致）：
  * 第 k 类获得整数份数 a_k，权重 a_k/N，sum(a)=N，a_k >= m
  * 分数用 10 倍整数（原表一位小数）计算，避免浮点比较
  * 严格最高分只记给一个模型；并列不计入"独占首位"

用法:
    python src/grid.py 10 0
    python src/grid.py 20 1
    python src/grid.py all          # 跑常用几组（N=30,m=0 约需数分钟）
"""
import csv
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, '..', 'data', 'libero_plus_table2.csv')
CATS = ['camera', 'robot_initial_state', 'language', 'light',
        'background', 'noise', 'layout']


def load():
    names, M = [], []
    with open(CSV, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            names.append(r['model'])
            M.append([round(float(r[c]) * 10) for c in CATS])  # 10 倍整数
    return names, M


def compositions(total, parts):
    """隔板法：(total+parts-1) 个位置里选 parts-1 个隔板，逐个产出份数向量。"""
    for c in itertools.combinations(range(total + parts - 1), parts - 1):
        prev, out = -1, []
        for x in c:
            out.append(x - prev - 1)
            prev = x
        out.append(total + parts - 1 - prev - 1)
        yield from out          # 摊平产出，配合 zip(*[gen]*7) 每次取一组


def main(N, m):
    names, M = load()
    tot = N - 7 * m
    if tot < 0:
        raise SystemExit('N 必须 >= 7m')
    expect = 1
    for i in range(6):
        expect = expect * (tot + 6 - i) // (i + 1)
    print(f'N={N} m={m} 组合数应为 C({tot}+6,6)={expect}')

    cnt = 0
    solo = [0] * len(M)
    ties = 0
    margins = []        # 独占首位时的领先间距（0.1pp 为单位的整数）
    flat = compositions(tot, 7)
    for vec in zip(*[flat] * 7):
        w = [a + m for a in vec]
        cnt += 1
        scores = [sum(w[k] * row[k] for k in range(7)) for row in M]
        best = max(scores)
        winners = [i for i, s in enumerate(scores) if s == best]
        if len(winners) > 1:
            ties += 1
        else:
            solo[winners[0]] += 1
            second = max(s for i, s in enumerate(scores) if i != winners[0])
            margins.append(best - second)
    margins.sort()
    n_m = len(margins)
    med = margins[n_m // 2] if n_m else 0
    print(f'组合总数 {cnt}，并列 {ties}')
    print(f'独占首位时的领先间距：最小 {margins[0]/10:.1f} pp，中位 {med/10:.1f} pp，'
          f'最大 {margins[-1]/10:.1f} pp（舍入误差界 0.1 pp）')
    print(f'间距不超过 0.1 pp（落在舍入界内）的组合：{margins.count(1)} / {n_m}')
    print(f'{"model":15s} {"独占首位":>8s} {"占比":>8s}')
    for n, c in sorted(zip(names, solo), key=lambda t: -t[1]):
        print(f'{n:15s} {c:8d} {c/cnt*100:7.2f}%')


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1] == 'all':
        for N, m in [(10, 0), (10, 1), (20, 0), (20, 1), (30, 1)]:
            main(N, m)
            print('-' * 44)
    else:
        main(int(sys.argv[1]), int(sys.argv[2]))
