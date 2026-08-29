# 黄金事件雷达 · Gold Impact Radar

一个面向黄金交易者的精简重大事件日历。项目不照搬传统财经日历，而是用COMEX黄金期货分钟行情验证事件冲击；只有通过显著性检验，且发布后首个30分钟的中位波动达到同钟点常态 **2倍以上** 的事件类别，才进入最高级提醒名单。

## 在线网页

[打开 GitHub Pages 网页](https://futurekun.github.io/gold-impact-calendar/)

可直接发布的静态网页位于 [`docs/`](docs/)，GitHub Pages 从 `main` 分支的该目录提供服务。React/Vinext 源码位于 [`app/`](app/)。

## 核心事件白名单

| 事件 | 有效样本 | 发布后30分钟中位振幅 | 相对同钟点常态 | 显著性 |
| --- | ---: | ---: | ---: | ---: |
| FOMC 利率决议 | 82 | 0.73% | 5.14倍 | ≤ 0.00001 |
| 美国非农就业报告 | 124 | 0.85% | 3.25倍 | ≤ 0.00001 |
| 杰克逊霍尔年会美联储主席主旨演讲 | 10 | 0.89% | 3.17倍 | 精确 p = 0.000977 |
| FOMC 会议纪要 | 83 | 0.32% | 2.53倍 | ≤ 0.00001 |
| 美国消费者价格指数（CPI） | 125 | 0.62% | 2.20倍 | ≤ 0.00001 |

这是主日历的完整名单，不为“内容丰富”添加影响较弱的事件。研究中测试过但未达到2倍冲击门槛的类别保留在原始研究结果中，不进入网页提醒。

杰克逊霍尔类别只包括“在任美联储主席在堪萨斯城联储年度经济政策研讨会发表的主旨政策演讲”，不包括副主席、理事、地区联储主席、其他央行行长、采访或临时发言。主检验使用2016—2025年10个历史年份，主动排除触发本次研究的2026年观察；因年度样本较少，网页保留小样本提示并继续前瞻验证。事件清单、逐年观察、汇总结果和复现脚本分别见 [`research/data/jackson_hole_chair_speeches.json`](research/data/jackson_hole_chair_speeches.json)、[`research/results/jackson-hole-chair-observations.csv`](research/results/jackson-hole-chair-observations.csv)、[`research/results/jackson-hole-chair-category.json`](research/results/jackson-hole-chair-category.json) 和 [`research/validate_jackson_hole_category.py`](research/validate_jackson_hole_category.py)。

## 验证方法

1. 从官方来源锁定事件发布时间。
2. 计算发布后首个30分钟的高低振幅，并除以事件前收盘价。
3. 每个事件匹配相同纽约钟点、相同星期的24个非事件窗口。
4. 对事件级配对倍数执行单侧置换检验，并在预设类别间进行Benjamini–Hochberg FDR校正。
5. 只有 `q < 0.05` 且中位冲击倍数 `≥ 2.0` 的类别进入最高级提醒。

当前结果基于QGC#非复权COMEX黄金连续合约分钟数据，样本覆盖2016—2026年。该检验衡量异常波动，不预测涨跌方向。原始行情受数据供应商许可约束，仓库只发布可复核的聚合统计、事件级观察和复现脚本，详见 [`research/`](research/)。

## 本地运行

需要Node.js 22.13或更高版本：

```bash
npm install
npm run dev
```

生产构建：

```bash
npm run build
```

## 官方事件来源

- [Federal Reserve — FOMC calendars](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)
- [Federal Reserve — Monetary policy and minutes](https://www.federalreserve.gov/monetarypolicy.htm)
- [Federal Reserve — Speeches and testimony](https://www.federalreserve.gov/newsevents/speeches.htm)
- [BLS — Consumer Price Index schedule](https://www.bls.gov/schedule/news_release/cpi.htm)
- [BLS — Employment Situation schedule](https://www.bls.gov/schedule/news_release/empsit.htm)

## License

[MIT](LICENSE)

本项目仅用于市场研究与技术交流，不构成任何投资建议。
