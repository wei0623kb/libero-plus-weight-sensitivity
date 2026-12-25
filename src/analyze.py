#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""核心分析：等权均值、最大后悔值、排名稳定半径 rho、逐类剔除。

只依赖标准库。数据来源见 README（LIBERO-Plus, CVPR 2026, Table 2）。

用法:
    python src/analyze.py
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, '..', 'data', 'libero_plus_table2.csv')

CATS = ['camera', 'robot_initial_state', 'language', 'light',
        'background', 'noise', 'layout']
SHORT = ['cam', 'robot', 'lang', 'light', 'bg', 'noise', 'layout']
LEADER = 'OpenVLA-OFT'


def load():
    rows = []
    with open(CSV, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append((r['model'], [float(r[c]) for c in CATS]))
    return rows


def mean(v):
    return sum(v) / len(v)


def regret(data, name):
    """R_i = max_k (max_j x_jk - x_ik)：固定 i 的事后最大机会损失。"""
    colmax = [max(v[k] for _, v in data) for k in range(7)]
    v = dict(data)[name]
    return max(colmax[k] - v[k] for k in range(7))


def rho(a, b, idx=None):
    """式(1) 的最小 TV 距离：使等权首位 a 失去唯一第一名所需的最少净转移权重。

    每转移 delta 权重，分差缩小 delta*(g_src - g_dst)，故从分差最大项转给最小项最优；
    供给项最多提供 1/n 权重，耗尽后换次大项。返回净转移量（= TV 距离）。
    """
    idx = list(range(7)) if idx is None else list(idx)
    n = len(idx)
    g = [a[k] - b[k] for k in idx]
    need = sum(g) / n
    if need <= 1e-12:
        return 0.0
    dst = min(range(n), key=lambda k: g[k])
    rem, delta = need, 0.0
    for k in sorted(range(n), key=lambda k: -g[k]):
        if k == dst:
            continue
        unit = g[k] - g[dst]
        if unit <= 1e-12:
            return float('inf')
        w = rem / unit
        if w <= 1.0 / n + 1e-12:
            return delta + w
        delta += 1.0 / n
        rem -= unit / n
    return float('inf')


def main():
    data = load()
    d = dict(data)

    print('== 表 1：等权均值 / 最低分 / 最大后悔值 / 并列门槛 ==')
    print(f'{"model":15s} {"mean":>6s} {"min":>6s} {"regret":>7s} {"rho(pp)":>9s}')
    for name, v in data:
        r = '—' if name == LEADER else rho(d[LEADER], v)
        rs = '—' if name == LEADER else ('不可达' if r == float('inf') else f'{r*100:.2f}')
        print(f'{name:15s} {mean(v):6.2f} {min(v):6.1f} {regret(data, name):7.1f} {rs:>9s}')

    # 最近的并列点：OFT vs OFT_m，权重从 robot_initial_state 转给 light
    g = [d[LEADER][k] - d['OpenVLA-OFT_m'][k] for k in range(7)]
    delta = sum(g) / 7 / (g[1] - g[3])
    print('\n== 最近的并列点（OpenVLA-OFT vs OpenVLA-OFT_m）==')
    print('分差向量      :', [round(x, 1) for x in g])
    print(f'净转移量      : {delta*100:.2f} pp  (从 {SHORT[1]} 转给 {SHORT[3]})')
    w = [1 / 7] * 7
    w[1] -= delta
    w[3] += delta
    print(f'并列时权重    : robot={w[1]*100:.2f}%  light={w[3]*100:.2f}%  其余各 {100/7:.2f}%')

    # 只抬高 light、其余按比例缩减：lambda = 3/11
    lam = (sum(g) / 7) / (sum(g) / 7 - g[3])
    print(f'等比例缩减路径: lambda={lam:.4f} (=3/11), light 权重={((1-lam)/7+lam)*100:.2f}%')

    print('\n== 表 3：逐次剔除一个类别后重新等权 ==')
    for drop in range(7):
        idx = [k for k in range(7) if k != drop]
        rank = sorted(((mean([v[k] for k in idx]), nm) for nm, v in data), reverse=True)
        top = rank[0][1]
        cand = sorted((rho(d[top], d[nm], idx), nm) for nm, _ in data if nm != top)
        print(f'剔除 {SHORT[drop]:6s} leader={top:15s} mean={rank[0][0]:6.2f} '
              f'最近竞争者={cand[0][1]:15s} rho={cand[0][0]*100:.2f} pp')


if __name__ == '__main__':
    main()
