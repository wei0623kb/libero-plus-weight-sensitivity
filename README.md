# 权重一变，谁是第一？

[![tests](https://github.com/wei0623kb/libero-plus-weight-sensitivity/actions/workflows/tests.yml/badge.svg)](https://github.com/wei0623kb/libero-plus-weight-sensitivity/actions/workflows/tests.yml)

**LIBERO-Plus 榜单的排名稳定性分析（10 个配置 × 7 类扰动）**

纯标准库实现，三个脚本，一键复算。不重新训练模型，不跑机器人，只对已发表的汇总成功率做重算。

**全文（预印本 v1.1，7 页 PDF）**：[paper/arxiv-v1.pdf](paper/arxiv-v1.pdf)

**Status:** Public research manuscript v1.1. Not yet submitted to arXiv or a peer-reviewed venue. 测试：[`.github/workflows/tests.yml`](.github/workflows/tests.yml)（37 项，含间距归一化回归测试）。

---

## 一句话结论

等权总分第一名 `OpenVLA-OFT` 领先第二名 `RIPT-VLA` **1.16 个百分点**，但**最先能取代它的不是第二名，而是等权第三名**：

- 只需把 **10.56 个百分点**的权重从「机器人初始状态」转给「光照」，`OpenVLA-OFT_m` 就能追平；
- 而 `RIPT-VLA` 在七类扰动上被逐项支配（分差 1.2 / 0.7 / 1.9 / 0.3 / 1.7 / 2.3 / 0.0），**任何非负权重都无法严格反超**；
- 再往下，如果把「机器人初始状态」这一类整个剔除，追平门槛塌到 **0.53 个百分点**；
- 但若给每类成功率加上抽样噪声（每类 500 次 rollout、按二项标准误作正态近似），4 000 次模拟中只有 **84.2%** 由它保持独占首位；`ρ` 在该条件下的 95% 分位区间是 **[0.87, 24.53]**——点估计 10.56 只是分布上的一个点。

> 结论：排行榜的「第一名」和「最容易被替换的那一个」是两个不同的对象。只报总分会掩盖这件事。而在离散权重网格上，独占首位的组合中最典型（中位）的领先幅度只有 **0.92 个百分点**——比首位自身 1.16 个百分点的领先还小。头部不是「第一名遥遥领先」，而是一群配置挤在 1 个百分点以内。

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

| N | m | 组合总数 | OFT 独占首位 | 占比 | 并列 | 中位间距 / pp | ≤0.1 pp（全部独占） | 其中 OFT | OFT 且 >0.1 pp |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0 | 8 008 | 5 548 | 69.28% | 16 | 0.920 | 306（3.83%） | 156（2.81%） | 5 392 |
| 10 | 1 | 84 | 82 | 97.62% | 0 | 1.030 | 3（3.57%） | 2（2.44%） | 80 |
| 20 | 0 | 230 230 | 171 870 | 74.65% | 231 | 0.920 | 8 687（3.78%） | 4 377（2.55%） | 167 493 |
| 20 | 1 | 27 132 | 23 739 | 87.49% | 22 | 0.955 | 1 042（3.84%） | 545（2.30%） | 23 194 |
| 30 | 0 | 1 947 792 | 1 490 859 | 76.54% | 1 266 | 0.920 | 74 516（3.83%） | 37 700（2.53%） | 1 453 159 |
| 30 | 1 | 475 020 | 403 709 | 84.99% | 310 | 0.940 | 18 351（3.87%） | 9 486（2.35%） | 394 223 |

间距单位是百分点，算法为 `(最高分 − 次高分) / (10N)`——成功率放大了 10 倍、权重放大了 N 倍，两个因子都要除。**不同权重网格下，约 3.6%～3.9% 的独占首位组合，其领先幅度未超过原始数据的 0.1 个百分点舍入上界**；只看 OFT 自身则约 2.3%～2.8%。多数排名结果对舍入误差稳健，但接近并列的那部分仍需更高精度数据才能判定。

更要紧的是中位间距：恒定在 **0.92 pp 左右**，几乎不随网格变细而下降。而首位对第二名的领先是 1.16 pp——**典型胜出幅度比首位自身的领先还小**。头部不是"第一名遥遥领先"，而是一群配置挤在 1 pp 以内。

> **修正记录（v1.1）**　本表旧版把间距除以 10 而非 10N，报出的中位间距 9.2～28.2 pp 整整高估了 N 倍，`≤0.1 pp` 一列也因阈值写成 `margin <= 1`（实际是 0.1/N pp）而从 306/8 687/74 516 缩成 23/435/2 445。错误由外部复算指出，`src/grid.py` 已修，`tests/test_grid.py` 现在会锁住归一化与阈值。
>
> 连带结论：v0 研究稿表 2 的「超出误差界」列（5 392 / 80 / 167 493 / 23 194 / 394 223，N=30 行对应 m=1）其实是**可复现**的，它就等于「OFT 独占首位且间距 > 0.1 pp」；README 早前"该列复现不出来"的说法作废，原因是我方单位换算错误，不是原稿错误。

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

单类标准误（±2~3.5 pp）远大于 1.16 pp 的首位分差；但因为七类平均，均值的标准误要除以 √7，首位在 n ≥ 500 时仍然较稳。**ρ 的条件分位区间比点估计宽一个数量级**，这是比「10.56」更该被报告的信息。

读这张表的三条限定：误差是**基于二项标准误的正态近似**，不是精确二项抽样；假设各类、各配置独立，独立性会改变方差估计的方向取决于相关性；`ρ` 只在首位不变的模拟中统计，是**条件分布**——「84.2%」是模拟频率，不是「有 84.2% 的把握」。

---

## 论文

`paper/arxiv-v1.pdf` 是 arXiv 版全文（7 页，中文正文 + 英文摘要），源文件为 `paper/arxiv-v1.html`，`paper/build_pdf.py` 用本机 Chrome 无头打印重新生成 PDF：

```
python paper/build_pdf.py
python paper/build_pdf.py --url https://github.com/wei0623kb/libero-plus-weight-sensitivity
```

相对研究稿 v0，v1.1 做了四处实质修改：

1. **修掉间距归一化错误（v1.1 核心）。** 旧版把 `(最高分 − 次高分)` 除以 10 而非 10N，中位间距被高估 N 倍（9.2～28.2 pp），`≤0.1 pp` 的阈值也写成 `margin <= 1`（实为 0.1/N pp）。修正后中位间距 0.92 pp、界内比例为 3.6%～3.9%，结论从「舍入精度无关紧要」改为「多数排名稳健、薄层不稳健，且典型胜出幅度与舍入界同量级」。`tests/test_grid.py` 锁死这两处。
2. **表 2 重做。** 原列（超出误差界）在修正归一化后可完全复现（5 392 / 80 / 167 493 / 23 194 / 394 223），新版同时报中位间距、≤0.1 pp 的全部/仅 OFT、>0.1 pp 四档。
3. **抽样分析措辞收紧。** 2.4 与 5.3 明确三件事：正态近似而非精确二项、独立性假设的偏差方向取决于相关性、ρ 是条件分布；「84.2%」一律写成「模拟中保持独占的频率」。
4. **数据口径校正。** Total 列按 CVPR 2026 正式版改回 69.6（等权 71.40 与之不同源于任务数加权），十行 Total 全部对齐官方表 2 并由 `tests/test_data.py` 钉住；引用改为 GitHub 版本，去掉 arXiv 编号占位。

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
python src/uncertainty.py        # 正态近似噪声下首位频率与 ρ 条件分布
python src/make_figures.py       # 重新生成两张 SVG
python -m unittest discover -s tests   # 37 项测试（含间距归一化回归）
```

Python ≥ 3.8，**无第三方依赖**（不需要 numpy / matplotlib，测试只用 `unittest`）。各脚本的输出见 `results/`。

## 数据来源与边界

- **数据**：Fei et al., *LIBERO-Plus: A Progressive Robustness Benchmark for Visual-Language-Action Models*, CVPR 2026，正文 Table 2 的 70 个成功率（10 个配置 × 7 类扰动），见 `data/libero_plus_table2.csv`。**版本**：CVPR 2026 正式版 PDF（[openaccess 链接](https://openaccess.thecvf.com/content/CVPR2026/papers/Fei_LIBERO-Plus_A_Progressive_Robustness_Benchmark_for_Visual-Language-Action_Models_CVPR_2026_paper.pdf)），逐格核对日期 2026-12-25；`tests/test_data.py` 把十行 Total 都钉在期望值上，论文改版时 CI 会红。仅做重算，不修改数值，不重新训练、不执行机器人试验。数据版权归原作者。
- 本仓库只收录可完全复现的数值：任一格都能由上述脚本重新算出。
- **0.1 个百分点是舍入界，不是置信区间**。原表每位小数四舍五入，加权分差的误差上界为 0.1 pp；`uncertainty.py` 给的是抽样波动，两者含义不同。真正需要小心的是：中位领先间距本身只有 0.92 pp，与舍入界和抽样标准误在同一个量级。
- **七类扰动并不互斥**。原论文报告了共同发生时的负交互（compositionality gap），加权和无法识别这种交互；把 `w` 读成「重要性」需要额外的工程论证。
- **等权只是一种权重约定**。原表 Total 列给出 69.6（按任务数加权，非七类算术平均），等权给出 71.40，排名一致但分数不同——说明「等权」并不比 Total 更中立，ρ 也因此依赖起点 `u`。
- **不确定性模型是简化的**：误差取基于二项标准误的正态近似（非精确二项抽样），并假设各类、各配置独立；独立性假设会改变方差估计，方向取决于配置间相关性，本文未校正。ρ 只在首位不变的模拟中统计，是**条件分布**。这些数字只能读作「该模型下的模拟频率」，不是概率的置信区间。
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

**本仓库与预印本的引用**（arXiv 编号待正式投稿后补，暂用 GitHub 链接）：

```bibtex
@misc{yang2026liberoweight,
  author       = {Yang, Zexin},
  title        = {Weight Sensitivity and Rank Stability of the LIBERO-Plus VLA Leaderboard},
  year         = {2026},
  howpublished = {GitHub},
  url          = {https://github.com/wei0623kb/libero-plus-weight-sensitivity}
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
├── results/                       # 上述脚本的原始输出（含 grid_table.txt 汇总）
├── tests/                         # 37 项单元测试（数据 / 分析 / 网格 / 抽样）
├── .github/workflows/tests.yml    # CI：三档 Python × 单测 + 结果文件一致性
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
