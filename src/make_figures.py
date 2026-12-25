#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 README 用的两张 SVG 图（纯标准库，无需 matplotlib）。

    figures/rho.svg          —— 使首位失去唯一第一名所需的最小权重转移量
    figures/uncertainty.svg  —— rho 的抽样分布（二项噪声，n=200/500/1000）

用法:
    python src/make_figures.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from uncertainty import stats, load as load_u  # noqa: E402

OUT = os.path.join(HERE, '..', 'figures')
FONT = 'Helvetica Neue, Helvetica, Arial, PingFang SC, Microsoft YaHei, sans-serif'
BLUE, RED, GRAY, INK, MUTED = '#4a7ebb', '#c0392b', '#c8c8c8', '#222222', '#8a8a8a'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="{FONT}">\n'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>\n' + body + '</svg>\n')


def text(x, y, s, size=13, fill=INK, anchor='start', weight='normal'):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>\n')


def fig_rho():
    rows = [('WorldVLA', float('inf')), ('OpenVLA', float('inf')),
            ('RIPT-VLA', 85.71), ('NORA', 57.88), ('pi0', 50.52),
            ('UniVLA', 39.00), ('pi0-fast', 32.41), ('OpenVLA-OFT_w', 32.01),
            ('OpenVLA-OFT_m', 10.56)]
    W, H = 900, 592
    L, R, T, B = 175, 55, 108, 62
    pw, ph = W - L - R, H - T - B
    xmax = 90.0
    rh = ph / len(rows)
    s = []
    s.append(f'<defs><pattern id="hatch" width="9" height="9" patternTransform="rotate(45)" '
             f'patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="9" '
             f'stroke="#e8e8e8" stroke-width="3"/></pattern></defs>\n')
    s.append(text(L - 20, 36, '使 OpenVLA-OFT 失去唯一首位所需的最小权重转移量 ρ', 21, INK, 'start', 'bold'))
    s.append(text(L - 20, 62, '等权基线（7 类各 1/7）下，最近竞争者只需 10.56 个百分点就能追平；'
                              '第二名反而要 85.71', 13.5, MUTED))
    s.append(text(L - 20, 82, '数据：LIBERO-Plus（CVPR 2026）Table 2，10 个配置 × 7 类扰动成功率', 13.5, MUTED))
    # 网格线
    for gx in range(0, int(xmax) + 1, 15):
        x = L + pw * gx / xmax
        s.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{T+ph}" stroke="#eeeeee"/>\n')
        s.append(text(x, T + ph + 20, f'{gx}', 11.5, MUTED, 'middle'))
    s.append(f'<line x1="{L}" y1="{T}" x2="{L}" y2="{T+ph}" stroke="#999" stroke-width="1"/>\n')
    for i, (name, v) in enumerate(rows):
        y = T + i * rh + rh * 0.16
        bh = rh * 0.62
        s.append(text(L - 14, y + bh * 0.72, name, 13.5,
                      INK if v != float('inf') else MUTED, 'end',
                      'bold' if name == 'OpenVLA-OFT_m' else 'normal'))
        if v == float('inf'):
            s.append(f'<rect x="{L}" y="{y:.1f}" width="{pw*0.995:.1f}" height="{bh:.1f}" '
                     f'fill="url(#hatch)"/>\n')
            s.append(f'<rect x="{L+6}" y="{y+2:.1f}" width="332" height="{bh-4:.1f}" fill="#ffffff" opacity="0.86"/>\n')
            s.append(text(L + 12, y + bh * 0.72, '任意非负权重下都无法追平（分项全面被支配）',
                          12.5, '#6b6b6b'))
        else:
            bw = pw * v / xmax
            s.append(f'<rect x="{L}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
                     f'fill="{RED if name=="OpenVLA-OFT_m" else BLUE}" rx="2"/>\n')
            s.append(text(L + bw + 8, y + bh * 0.72, f'{v:.2f}', 12.5,
                          RED if name == 'OpenVLA-OFT_m' else '#3d3d3d',
                          'start', 'bold' if name == 'OpenVLA-OFT_m' else 'normal'))
    s.append(text(L - 20, H - 14,
                  '横轴 ρ 为百分点（需净转移的权重）。红色为最近竞争者。'
                  'ρ 只要求总分相等，不要求二者此时仍居首位。', 12, MUTED))
    return svg(W, H, ''.join(s))


def fig_uncertainty():
    names, M = load_u()
    res = [stats(names, M, n, 4000) for n in (200, 500, 1000)]
    W, H = 760, 455
    L, R, T, B = 92, 48, 96, 78
    pw, ph = W - L - R, H - T - B
    ymax = 30.0
    s = []
    s.append(text(L - 24, 40, 'ρ 的抽样分布：点估计 10.56 只是分布上的一个点', 20, INK, 'start', 'bold'))
    s.append(text(L - 24, 66,
                  '给每个分项成功率加上二项抽样噪声（假设各类 rollout 数 n），重复抽样 4000 次；'
                  '圆点为中位数，竖线为 95% 区间', 12.5, MUTED))
    for gy in range(0, int(ymax) + 1, 5):
        y = T + ph - ph * gy / ymax
        s.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L+pw}" y2="{y:.1f}" stroke="#eeeeee"/>\n')
        s.append(text(L - 12, y + 4, f'{gy}', 11.5, MUTED, 'end'))
    s.append(text(L - 60, T - 14, 'pp', 11.5, MUTED))
    # 点估计参考线
    y0 = T + ph - ph * 10.56 / ymax
    s.append(f'<line x1="{L}" y1="{y0:.1f}" x2="{L+pw}" y2="{y0:.1f}" stroke="{RED}" '
             f'stroke-dasharray="6 4" stroke-width="1.5"/>\n')
    s.append(text(L + pw - 4, y0 - 7, '点估计 10.56', 12, RED, 'end', 'bold'))
    step = pw / len(res)
    for i, r in enumerate(res):
        cx = L + step * (i + 0.5)
        yl = T + ph - ph * min(r['rho_lo'], ymax) / ymax
        yh = T + ph - ph * min(r['rho_hi'], ymax) / ymax
        ym = T + ph - ph * min(r['rho_med'], ymax) / ymax
        s.append(f'<line x1="{cx:.1f}" y1="{yl:.1f}" x2="{cx:.1f}" y2="{yh:.1f}" '
                 f'stroke="{BLUE}" stroke-width="3" stroke-linecap="round"/>\n')
        s.append(f'<circle cx="{cx:.1f}" cy="{ym:.1f}" r="6" fill="#ffffff" stroke="{BLUE}" '
                 f'stroke-width="2.5"/>\n')
        s.append(text(cx + 40, yh + 4, f'{r["rho_hi"]:.1f}', 11.5, '#3d3d3d'))
        s.append(text(cx + 40, yl + 4, f'{r["rho_lo"]:.1f}', 11.5, '#3d3d3d'))
        s.append(text(cx - 40, ym + 4, f'{r["rho_med"]:.1f}', 12, BLUE, 'end', 'bold'))
        s.append(text(cx, T + ph + 26, f'n = {r["n"]}', 13.5, INK, 'middle', 'bold'))
        s.append(text(cx, T + ph + 46, f'首位概率 {r["p_leader"]:.0f}%', 12, MUTED, 'middle'))
    s.append(f'<line x1="{L}" y1="{T}" x2="{L}" y2="{T+ph}" stroke="#999"/>\n')
    s.append(text(L - 24, H - 14,
                  'n ≤ 500 时，"第一名"本身就不是一个稳定事实：间距与 rho 的抽样波动同量级。',
                  12, MUTED))
    return svg(W, H, ''.join(s))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (('rho.svg', fig_rho), ('uncertainty.svg', fig_uncertainty)):
        p = os.path.join(OUT, name)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(fn())
        print('wrote', os.path.abspath(p))
