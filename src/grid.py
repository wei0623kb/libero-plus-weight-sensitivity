#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离散权重网格：把总权重分成 N 份，枚举全部权重向量，统计每个模型独占首位的比例，
以及独占首位时的领先间距（换算成百分点，即除以 10N）。

单位说明（v1.1 修正）：
  * 成功率放大 10 倍存成整数（原表一位小数）
  * 权重放大 N 倍存成整数份数 a_k，sum(a)=N
  * 于是分数 = sum(a_k * 10 * S_k)，一个分数单位 = 0.1% × 1 份
  * 折算回百分点：gap_pp = (best - second) / (10 * N)
  * 因此「领先不超过 0.1 个百分点」的整数判据是 margin <= N，而不是 margin <= 1
    （旧版写成 margins.count(1)，实际把阈值压到 0.1/N 个百分点，只统计到完全相同的分数）

用法:
    python src/grid.py 10 0
    python src/grid.py 20 1
    python src/grid.py all          # 跑常用六组
    python src/grid.py table        # 只打印六组的汇总表
"""
import csv
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, '..', 'data', 'libero_plus_table2.csv')
CATS = ['camera', 'robot_initial_state', 'language', 'light',
        'background', 'noise', 'layout']
LEADER = 'OpenVLA-OFT'
GRID = [(10, 0), (10, 1), (20, 0), (20, 1), (30, 0), (30, 1)]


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


def summarize(N, m, leader=LEADER, data=None):
    """枚举网格，返回统计字典（供命令行与 tests/ 复用）。

    data 为 (names, M) 二元组；省略时读取 data/libero_plus_table2.csv。
    """
    names, M = data if data is not None else load()
    li = names.index(leader)
    tot = N - 7 * m
    if tot < 0:
        raise SystemExit('N 必须 >= 7m')
    cnt = ties = 0
    solo = [0] * len(M)
    margins = []            # (margin_int, winner_index)，独占首位才记录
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
            wi = winners[0]
            solo[wi] += 1
            second = max(s for i, s in enumerate(scores) if i != wi)
            margins.append((best - second, wi))

    gaps = sorted(g for g, _ in margins)
    n_solo = len(gaps)
    solo_leader = [g for g, wi in margins if wi == li]
    # 0.1 个百分点 = N 个分数单位
    thr = N
    near_all = sum(1 for g in gaps if g <= thr)
    near_leader = sum(1 for g in solo_leader if g <= thr)
    beyond_leader = sum(1 for g in solo_leader if g > thr)
    med = gaps[n_solo // 2] if n_solo else 0
    return {
        'N': N, 'm': m,
        'combos': cnt,
        'ties': ties,
        'solo': solo,
        'solo_total': n_solo,
        'names': names,
        'leader_solo': solo[li],
        'gap_pp_min': gaps[0] / (10 * N) if n_solo else 0.0,
        'gap_pp_med': med / (10 * N) if n_solo else 0.0,
        'gap_pp_max': gaps[-1] / (10 * N) if n_solo else 0.0,
        'near_ties_all': near_all,
        'near_ties_leader': near_leader,
        'beyond_leader': beyond_leader,
    }


def report(N, m):
    s = summarize(N, m)
    cnt, n_solo = s['combos'], s['solo_total']
    print(f'N={N} m={m} 组合总数 {cnt}，并列（无唯一最高分）{s["ties"]}，独占首位 {n_solo}')
    print(f'独占首位时的领先间距（百分点，已除以 10N）：'
          f'最小 {s["gap_pp_min"]:.3f}，中位 {s["gap_pp_med"]:.3f}，最大 {s["gap_pp_max"]:.3f}')
    print(f'间距 <= 0.1 pp（舍入界内）：全部独占首位 {s["near_ties_all"]}/{n_solo}'
          f'（{s["near_ties_all"]/n_solo*100:.2f}%），'
          f'其中 OpenVLA-OFT 独占 {s["near_ties_leader"]}/{s["leader_solo"]}'
          f'（{s["near_ties_leader"]/max(s["leader_solo"],1)*100:.2f}%）')
    print(f'OpenVLA-OFT 独占首位且间距 > 0.1 pp：{s["beyond_leader"]}')
    print(f'{"model":15s} {"独占首位":>8s} {"占比":>8s}')
    for n, c in sorted(zip(s['names'], s['solo']), key=lambda t: -t[1]):
        print(f'{n:15s} {c:8d} {c/cnt*100:7.2f}%')


def table():
    hdr = (f'{"N":>3s} {"m":>2s} {"组合总数":>9s} {"并列":>5s} {"独占":>7s} '
           f'{"中位间距/pp":>11s} {"<=0.1pp(全部)":>13s} {"占比":>7s} '
           f'{"<=0.1pp(OFT)":>12s} {">0.1pp(OFT)":>12s}')
    print(hdr)
    for N, m in GRID:
        s = summarize(N, m)
        print(f'{N:3d} {m:2d} {s["combos"]:9d} {s["ties"]:5d} {s["solo_total"]:7d} '
              f'{s["gap_pp_med"]:11.3f} {s["near_ties_all"]:13d} '
              f'{s["near_ties_all"]/s["solo_total"]*100:6.2f}% '
              f'{s["near_ties_leader"]:12d} {s["beyond_leader"]:12d}')


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1] == 'all':
        for N, m in GRID:
            report(N, m)
            print('-' * 60)
    elif len(sys.argv) == 2 and sys.argv[1] == 'table':
        table()
    else:
        report(int(sys.argv[1]), int(sys.argv[2]))
