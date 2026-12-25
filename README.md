# 权重一变，谁是第一？

**LIBERO-Plus 榜单的排名稳定性分析（10 个配置 × 7 类扰动）**

纯标准库实现，三个脚本，一键复算。不重新训练模型，不跑机器人，只对已发表的汇总成功率做重算。

**全文（预印本 v1，7 页 PDF）**：[paper/arxiv-v1.pdf](paper/arxiv-v1.pdf)　·　**状态**：已按 arXiv 格式定稿并公开为预印本；arXiv 平台提交尚未进行，编号待补。

---

## 一句话结论

等权总分第一名 `OpenVLA-OFT` 领先第二名 `RIPT-VLA` **1.16 个百分点**，但**最先能取代它的不是第二名，而是等权第三名**：

- 只需把 **10.56 个百分点**的权重从「机器人初始状态」转给「光照」，`OpenVLA-OFT_m` 就能追平；
- 而 `RIPT-VLA` 在七类扰动上被逐项支配（分差 1.2 / 0.7 / 1.9 / 0.3 / 1.7 / 2.3 / 0.0），**任何非负权重都无法严格反超**；
- 再往下，如果把「机器人初始状态」这一类整个剔除，追平门槛塌到 **0.53 个百分点**；
- 但若给每类成功率加上抽样噪声（每类 500 次 rollout），「第一名」这个事实只有约 **84%** 的把握，`ρ` 的 95% 区间是 **[0.87, 24.53]**——点估计 10.56 只是分布上的一个点。

> 结论：排行榜的「第一名」和「最容易被替换的那一个」是两个不同的对象。只报总分会掩盖这件事。

---

## 结果一：谁能取代第一名，要付多少权重

![ρ](figures/rho.svg)

| 配置 | 等权均值 | 最低分 | 最大后悔值 | 追平门槛 ρ |
|---|---:|---:|---:|---:|
| **OpenVLA-OFT** | **71.40** | 31.9 | **14.3** | — |
| RIPT-VLA | 70.24 | 31.2 | 15.0 | 85.71 |
| OpenVLA-OFT_m | 69.90 | 21.7 | 24.5 | **10.56** |
| π0-fast | 62.47 | 21.6 | 24.6 | 32.41 |
| OpenVLA-OFT_w | 58.54 | 10.4 | 54.7 | 32.01 |
| π0 | 56.13 | 6.0 | 51.3 | 50.52 |
| UniVLA | 45.81 | 1.8 | 63.3 | 39.00 |
| NORA | 40.50 | 2.2 | 66.2 | 57.88 |
| WorldVLA | 25.61 | 0.1 | 76.5 | 不可达 |
| OpenVLA | 16.27 | 0.8 | 84.6 | 不可达 |

均值为 %，最低分与 ρ 为百分点。ρ = 使该配置与首位加权总分相等所需转移的最少权重（不要求此时二者仍居首位）。

**最近的并列点**：分差向量 `(0.8, 10.2, −1.5, −4.0, 2.3, −2.8, 5.5)`，均值 1.50。从初始状态转给光照，分差变为 `1.50 − 14.2δ`，归零得 δ = 0.10563。此时「初始状态」权重降到 3.72%，「光照」升到 24.85%，其余五类各 14.29%。

**另一条路径**：只抬高光照、其余按比例缩减时，λ = 3/11，光照权重需到 **37.66%**——比定向转移的 24.85% 高，因为等比例缩减保留了更多初始状态权重。

## 结果二：逐类剔除后的门槛

| 剔除项 | 视角 | 初始状态 | 指令 | 光照 | 背景 | 噪声 | 布局 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ρ（百分点） | 11.38 | **0.53** | 14.08 | 19.68 | 9.62 | 15.61 | 5.87 |

七次剔除都保留同一首位和同一最近竞争者。剔除「初始状态」后，两者六项均值只差 0.05 个百分点，小于 0.1 个百分点的舍入误差上界——**这个情形下的第一名并不稳固**。

## 结果三：权重取不同点位时，首位出现的频率

把总权重分成 N 份、每类至少 m 份，用隔板法穷举全部权重向量（组合数 `C(N−7m+6, 6)`，已逐个校验）：

| N | m | 组合总数 | OFT 独占首位 | 占比 | 并列 | 领先间距中位 | 间距 ≤ 0.1 pp |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0 | 8 008 | 5 548 | 69.28% | 16 | 9.2 pp | 23 |
| 10 | 1 | 84 | 82 | 97.62% | 0 | 10.3 pp | 0 |
| 20 | 0 | 230 230 | 171 870 | 74.65% | 231 | 18.4 pp | 435 |
| 20 | 1 | 27 132 | 23 739 | 87.49% | 22 | 19.1 pp | 47 |
| 30 | 0 | 1 947 792 | 1 490 859 | 76.54% | 1 266 | 27.6 pp | 2 445 |
| 30 | 1 | 475 020 | 403 709 | 84.99% | 310 | 28.2 pp | 625 |

最后一列是「首位领先次席不超过 0.1 个百分点舍入界」的组合数，也就是仅凭表中精度无法保证领先的情形：N = 20 时 435/230 230（**0.19%**），N = 30 时 2 445/1 946 526（0.13%）。**舍入精度几乎从不影响首位归属**，"这张表算得准不准"不是问题所在。

N = 20、m = 0 时，第二名的 `OpenVLA-OFT_m` 拿到 51 269 种（22.27%），占其余配置全部独占首位情形的 87.8%。要求每类至少占 5%（m = 1）后，OFT 的独占比例由 74.65% 升到 87.49%——差异只来自可选权重集合的变化，各配置的分项表现始终不变。

> 注意：网格占比只描述指定网格，不能当作真实环境中的成功概率；各行的 m 不同，跨行比较同时混入了步长与最低权重的变化。

## 结果四：如果把点估计当随机变量

![uncertainty](figures/uncertainty.svg)

假设每类成功率来自 n 次 rollout，二项标准误 `sqrt(p(100−p)/n)`，重复抽样 4 000 次：

| n（次/类） | 单类标准误 | OFT 独占首位概率 | 最近竞争者 | ρ 中位数 [95% 区间] |
|---:|---:|---:|---|---|
| 200 | ±3.51 pp | 68.5% | 63.2% 为 OFT_m | 8.36 [0.47, 27.86] |
| 500 | ±2.22 pp | 84.2% | 75.4% 为 OFT_m | 9.02 [0.87, 24.53] |
| 1000 | ±1.57 pp | 94.2% | 85.8% 为 OFT_m | 9.60 [1.42, 21.05] |

单类标准误（±2~3.5 pp）远大于 1.16 pp 的首位分差；但因为七类平均，均值的标准误要除以 √7，首位在 n ≥ 500 时仍然较稳。**ρ 的抽样区间比点估计宽一个数量级**，这是比「10.56」更该被报告的信息。

---

## 论文

`paper/arxiv-v1.pdf` 是 arXiv 版全文（7 页，中文正文 + 英文摘要），源文件为 `paper/arxiv-v1.html`，`paper/build_pdf.py` 用本机 Chrome 无头打印重新生成 PDF：

```
python paper/build_pdf.py
python paper/build_pdf.py --url https://github.com/wei0623kb/libero-plus-weight-sensitivity
```

相对研究稿 v0，arXiv 版做了三处实质修改：

1. **表 2 换掉了「超出误差界」一列。** 原列按文中判据（领先超过 0.1 个百分点）复现不出来，改报「领先间距中位数」与「间距落在舍入界内的组合数」，两项都可以由 `grid.py` 直接算出，结论反而更强：舍入精度几乎不影响首位归属，真正的不确定性来自抽样。
2. **新增 2.4 节与 5.3 节**，把二项抽样噪声模型写清楚，给出首位概率与 ρ 的 95% 区间，并在正文中声明两处假设偏差（独立抽样偏保守、正态近似在极端成功率处不准）。
3. **统一了数据和口径**：原表 Total 数值更正为 70.0（CVPR 正式版），并说明等权 71.40 与 70.0 的差异来自任务数加权；删去一处未能核实的数字。

---

## 方法

设 `x_ik` 为配置 i 在第 k 类的成功率（百分点），`w` 为权重单纯形上的点，`S_i(w) = Σ_k w_k x_ik`。

**排名稳定半径**（使等权首位 b 失去唯一第一的最小权重转移量）：

```
ρ = min_{j≠b}  min { ½ Σ_k |w_k − u_k|  :  Σ_k w_k (x_bk − x_jk) ≤ 0,  w ≥ 0,  Σ w = 1 }
```

令 `g_k = x_bk − x_jk`。转移 δ 权重时，分差最多缩小 `δ·(g_max − g_min)`，把权重从分差最大项转给最小项即可取到该上界；供给项一旦耗尽（最多 1/n）就换次大项，因此该过程给出最小转移量，无需通用 LP 求解器。测度取总变差距离的一半，避免重复计算转出量。

**最大后悔值**（事前固定一个配置、事后知道权重时的最大机会损失）：

```
R_i = max_w [ max_j S_j(w) − S_i(w) ] = max_k ( max_j x_jk − x_ik )
```

目标函数是各列差值的凸组合，在单纯形上必在某个顶点取到最大值，故可退化为逐列取最大——不需要遍历权重。

两组结论都能在一张 10×7 的表上算出，这正是七类分项成功率的价值：总分丢掉了它。

---

## 复现

```
python src/analyze.py            # 均值 / 后悔值 / ρ / 逐类剔除 / 最近的并列点
python src/grid.py 20 1          # 指定 N 与最低份数；all 跑常用几组（N=30,m=0 约数分钟）
python src/uncertainty.py        # 二项噪声下首位概率与 ρ 分布
python src/make_figures.py       # 重新生成两张 SVG
```

Python ≥ 3.8，**无第三方依赖**（不需要 numpy / matplotlib）。各脚本的输出见 `results/`。

## 数据来源与边界

- **数据**：Fei et al., *LIBERO-Plus: A Progressive Robustness Benchmark for Visual-Language-Action Models*, CVPR 2026，正文 Table 2 的 70 个成功率（10 个配置 × 7 类扰动），见 `data/libero_plus_table2.csv`。仅做重算，不修改数值，不重新训练、不执行机器人试验。数据版权归原作者。
- 本仓库只收录可完全复现的数值：任一格都能由上述脚本重新算出。
- **0.1 个百分点是舍入界，不是置信区间**。原表每位小数四舍五入，加权分差的误差上界为 0.1 pp；`uncertainty.py` 给的是抽样波动，两者含义不同。
- **七类扰动并不互斥**。原论文报告了共同发生时的负交互（compositionality gap），加权和无法识别这种交互；把 `w` 读成「重要性」需要额外的工程论证。
- **等权只是一种权重约定**。原表 Total 列（按任务数加权）给出 70.0，等权给出 71.40，排名一致但分数不同——说明「等权」并不比 Total 更中立，ρ 也因此依赖起点 `u`。
- **不确定性模型是简化的**：假设各类独立二项抽样。真实评测通常在同一批任务上跑所有模型（配对），分差方差更小，因此上表的首位概率偏保守。
- 榜单时效：表中 10 个配置是 2025 年的结果，同一基准头部现已到 87.8%（NowWAM 等）。本仓库的价值在方法，不在某个具体排名。

## 引用

```bibtex
@inproceedings{fei2026liberoplus,
  title     = {LIBERO-Plus: A Progressive Robustness Benchmark for Vision-Language-Action Models},
  author    = {Fei, Senyu and Wang, Siyin and Shi, Junhao and others},
  booktitle = {Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)},
  year      = {2026}
}
```

相关方向：*Success Rates Are Not Model Properties: Controlled Diagnostics for VLA Evaluation*（arXiv:2611.38676）从评测协议角度质疑成功率作为模型属性的地位，与本仓库的问题意识相邻；权重稳定性与最小最大后悔准则的经典处理见文献 [8][9]。

**论文引用**（发布后请把修改稿编号填上）：

```bibtex
@misc{liberoplus_weight_2026,
  title  = {具身操作模型评测中的扰动权重与排名稳定性：基于 LIBERO-Plus 的视觉语言动作模型选型分析},
  note   = {Preprint, arXiv:XXXX.XXXXX},
  year   = {2026}
}
```

## 文件结构

```
.
├── data/libero_plus_table2.csv    # 10 个配置 × 7 类扰动 + 原表 Total
├── src/
│   ├── analyze.py                 # 均值、后悔值、ρ、逐类剔除
│   ├── grid.py                     # 离散权重网格穷举
│   ├── uncertainty.py             # 二项噪声下的首位概率与 ρ 分布
│   └── make_figures.py            # 生成 figures/*.svg（纯标准库画 SVG）
├── figures/rho.svg
├── figures/uncertainty.svg
├── results/                       # 上述脚本的原始输出
└── paper/
    ├── arxiv-v1.pdf               # arXiv 版全文（7 页）
    ├── arxiv-v1.html              # 排版源文件（A4 打印样式）
    └── build_pdf.py               # 用 Chrome 无头模式重新生成 PDF
```

## English Summary

Ranking a set of VLA configurations by their equal-weight mean over seven perturbation categories hides a second question: *would a different weighting pick a different model?* Using the 70 published success rates of LIBERO-Plus (CVPR 2026, Table 2), we compute the minimum weight transfer (half total-variation distance from the uniform vector) that removes the leader's unique first place, and the minimax regret of fixing a configuration in advance. `OpenVLA-OFT` leads at 71.40%, 1.16 pp ahead of the runner-up, yet the third-ranked `OpenVLA-OFT_m` needs only 10.56 pp moved from robot initial states to lighting to tie; the runner-up is componentwise dominated and can never strictly overtake. A binomial noise model shows the lead itself is only ~84% probable at 500 rollouts per category, with a ρ interval of [0.87, 24.53] pp. Everything is reproducible with the standard library alone.

A typeset preprint (Chinese body, English abstract) is included at [`paper/arxiv-v1.pdf`](paper/arxiv-v1.pdf).

## License

代码 MIT。`data/` 中的数值来自上述论文，版权与引用权归原作者，本仓库仅作分析与复现用途。
