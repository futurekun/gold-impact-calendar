# 黄金事件雷达 · Gold Impact Radar

一个面向黄金交易者的开源重大事件日历。项目不按“市场印象”给事件贴标签，而是使用黄金期货分钟行情验证事件发生后的异常波动；只有通过多次样本检验的事件类别，才会进入最高级提醒名单。

## 在线网页

[打开 GitHub Pages 网页](https://futurekun.github.io/gold-impact-calendar/)

可直接发布的静态网页位于 [`docs/`](docs/)，GitHub Pages 从 `main` 分支的该目录提供服务。React/Vinext 源码位于 [`app/`](app/)。

## 首版内容

- 北京时间展示下一批 FOMC、美国 CPI 和非农就业报告
- 每项事件链接至美联储或美国劳工统计局的官方日历
- 明确区分“研究候选”与“已通过价格验证”
- 展示 2026 年杰克逊霍尔美联储主席演讲的验证案例
- 响应式网页，适配桌面和手机

## 首个单次冲击检验

2026-08-28 22:00（北京时间），杰克逊霍尔美联储主席主旨演讲：

| 指标 | 结果 |
| --- | ---: |
| 事件后 15 分钟收益 | -1.18% |
| 30 分钟最大下探 | -1.46% |
| 30 分钟高低振幅 | 2.03% |
| 2016-01-04 至 2026-08-27 同钟点样本数 | 2,456 |
| 长期基准振幅中位数 | 0.219% |
| 中位数 bootstrap 95% CI | 0.212%—0.228% |
| 本次振幅 / 长期中位数 | 9.25 倍 |
| 单侧经验 p 值（+1 修正） | 0.000407 |

价格标的为上海黄金期货主力连续合约。主检验指标预先限定为事件后 30 分钟高低振幅，并与相同北京时间窗口比较。1 年、3 年、5 年、全样本及同星期子样本中均无对照窗口超过本次。

这只能说明 **2026 年这一次演讲的事件时点存在统计显著的价格冲击**，不能说明“杰克逊霍尔演讲”这一事件类别已经通过检验。类别结论至少需要多个历史年份的事件样本和样本外验证；批量筛选事件时还必须进行 FDR 多重检验校正。

原始行情受数据供应商许可约束，本仓库仅发布可复核的聚合统计，不重新分发原始分钟行情。可复现脚本和聚合结果位于 [`research/`](research/)。

## 验证方法

1. 从官方来源锁定事件发布时间。
2. 计算黄金价格在事件后 5、15、30 和 60 分钟的收益及区间振幅。
3. 与此前同一交易时段的历史波动分布比较。
4. 排除同一时刻存在其他重大数据发布的重叠样本。
5. 对同一事件类别完成多次历史样本、样本外和 FDR 校正后，决定是否正式收录。

一次事件验证只能证明该次事件引发了异常波动，不能直接证明整个事件类别始终有效。

## 本地运行

需要 Node.js 22.13 或更高版本：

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
- [BLS — Consumer Price Index schedule](https://www.bls.gov/schedule/news_release/cpi.htm)
- [BLS — Employment Situation schedule](https://www.bls.gov/schedule/news_release/empsit.htm)
- [Federal Reserve — 2026 Jackson Hole keynote](https://www.federalreserve.gov/newsevents/speech/warsh20260828a.htm)

## License

[MIT](LICENSE)

本项目仅用于市场研究与技术交流，不构成任何投资建议。
