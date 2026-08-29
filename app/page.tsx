'use client';

import { useEffect, useMemo, useState } from 'react';
import {
  Activity,
  CheckCircle2,
  Clock3,
  ExternalLink,
  FlaskConical,
  ShieldCheck,
} from 'lucide-react';

const events = [
  {
    id: 'nfp-2026-09',
    date: '2026-09-04T20:30:00+08:00',
    displayDate: '09月04日 · 20:30',
    day: '04',
    month: 'SEP',
    time: '20:30',
    title: '美国非农就业报告',
    code: 'NFP',
    multiple: '3.25×',
    note: '就业、失业率与工资的预期差会迅速改变美联储利率定价。',
    source: 'https://www.bls.gov/schedule/news_release/empsit.htm',
  },
  {
    id: 'cpi-2026-09',
    date: '2026-09-11T20:30:00+08:00',
    displayDate: '09月11日 · 20:30',
    day: '11',
    month: 'SEP',
    time: '20:30',
    title: '美国消费者价格指数',
    code: 'CPI',
    multiple: '2.20×',
    note: '消费者通胀直接牵动降息预期、美元与美债收益率。',
    source: 'https://www.bls.gov/schedule/news_release/cpi.htm',
  },
  {
    id: 'fomc-2026-09',
    date: '2026-09-17T02:00:00+08:00',
    displayDate: '09月17日 · 02:00',
    day: '17',
    month: 'SEP',
    time: '02:00',
    title: 'FOMC 利率决议',
    code: 'FOMC',
    multiple: '5.14×',
    note: '决议、点阵图与30分钟后的主席发布会构成连续风险窗口。',
    source: 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm',
  },
  {
    id: 'fomc-minutes-2026-10',
    date: '2026-10-08T02:00:00+08:00',
    displayDate: '10月08日 · 02:00',
    day: '08',
    month: 'OCT',
    time: '02:00',
    title: 'FOMC 会议纪要',
    code: 'MINUTES',
    multiple: '2.53×',
    note: '会议细节与官员分歧可能改变市场对后续政策路径的判断。',
    source: 'https://www.federalreserve.gov/monetarypolicy.htm',
  },
];

const verifiedCategories = [
  {
    rank: '01',
    code: 'FOMC',
    title: 'FOMC 利率决议',
    multiple: 5.14,
    range: '0.73%',
    samples: 82,
    above: '100%',
    significance: 'FDR q ≤ 0.00001',
  },
  {
    rank: '02',
    code: 'NFP',
    title: '美国非农就业报告',
    multiple: 3.25,
    range: '0.85%',
    samples: 124,
    above: '99.2%',
    significance: 'FDR q ≤ 0.00001',
  },
  {
    rank: '03',
    code: 'JACKSON HOLE',
    title: '杰克逊霍尔主席主旨演讲',
    multiple: 3.17,
    range: '0.89%',
    samples: 10,
    above: '100%',
    significance: '精确 p = 0.00098 · 年度小样本',
  },
  {
    rank: '04',
    code: 'MINUTES',
    title: 'FOMC 会议纪要',
    multiple: 2.53,
    range: '0.32%',
    samples: 83,
    above: '92.8%',
    significance: 'FDR q ≤ 0.00001',
  },
  {
    rank: '05',
    code: 'CPI',
    title: '美国消费者价格指数',
    multiple: 2.2,
    range: '0.62%',
    samples: 125,
    above: '92.0%',
    significance: 'FDR q ≤ 0.00001',
  },
];

function formatCountdown(target: string, now: number | null) {
  if (now === null) return '正在校准北京时间';
  const distance = new Date(target).getTime() - now;
  if (distance <= 0) return '事件已发生';
  const totalMinutes = Math.floor(distance / 60000);
  const days = Math.floor(totalMinutes / 1440);
  const hours = Math.floor((totalMinutes % 1440) / 60);
  const minutes = totalMinutes % 60;
  return days > 0 ? `${days}天 ${hours}小时 ${minutes}分钟` : `${hours}小时 ${minutes}分钟`;
}

export default function Home() {
  const [now, setNow] = useState<number | null>(null);

  useEffect(() => {
    const tick = () => setNow(Date.now());
    tick();
    const timer = window.setInterval(tick, 60000);
    return () => window.clearInterval(timer);
  }, []);

  const nextEvent = useMemo(
    () => events.find((event) => now === null || new Date(event.date).getTime() > now) ?? events[events.length - 1],
    [now],
  );

  return (
    <main className="min-h-screen">
      <header className="site-header">
        <a className="brand" href="#top" aria-label="返回首页">
          <span className="brand-mark"><Activity size={18} /></span>
          <span>黄金事件雷达</span>
          <span className="brand-en">GOLD IMPACT RADAR</span>
        </a>
        <div className="source-state">
          <span className="live-dot" />
          仅五类核心事件 · 北京时间
        </div>
      </header>

      <div className="page-shell" id="top">
        <section className="hero-grid">
          <div className="hero-copy">
            <p className="eyebrow">少而重要，只提醒真正影响金价的事件</p>
            <h1>过滤噪声。<br /><span>只留重点。</span></h1>
            <p className="hero-description">
              不照搬传统财经日历。只有历史分钟数据证明事件后首个30分钟显著放大，且波动至少达到常态2倍，才进入提醒名单。
            </p>
            <div className="principle-row">
              <span><ShieldCheck size={16} /> 官方事件源</span>
              <span><FlaskConical size={16} /> 2016—2026 历史验证</span>
              <span><Clock3 size={16} /> Asia/Shanghai</span>
            </div>
          </div>

          <article className="next-card">
            <div className="next-card-top">
              <span className="label">NEXT RISK WINDOW</span>
              <span className="candidate-pill verified-pill"><CheckCircle2 size={12} /> 历史验证</span>
            </div>
            <div className="next-event-name">
              <span>{nextEvent.code}</span>
              <h2>{nextEvent.title}</h2>
            </div>
            <div className="countdown">{formatCountdown(nextEvent.date, now)}</div>
            <div className="next-meta">
              <div><span>北京时间</span><strong>{nextEvent.displayDate}</strong></div>
              <div><span>相对常态冲击</span><strong>{nextEvent.multiple}</strong></div>
            </div>
          </article>
        </section>

        <section className="section-block" aria-labelledby="upcoming-heading">
          <div className="section-heading">
            <div>
              <p className="section-index">01 / CORE CALENDAR</p>
              <h2 id="upcoming-heading">下一批核心事件</h2>
            </div>
            <p>只显示已进入最高级提醒白名单的事件</p>
          </div>

          <div className="event-list">
            {events.map((event, index) => (
              <article className="event-row" key={event.id}>
                <div className="event-date">
                  <span>{event.month}</span>
                  <strong>{event.day}</strong>
                </div>
                <div className="event-time">
                  <Clock3 size={15} />
                  <strong>{event.time}</strong>
                  <span>北京时间</span>
                </div>
                <div className="event-main">
                  <div className="event-title-line">
                    <span className="event-code">{event.code}</span>
                    <h3>{event.title}</h3>
                  </div>
                  <p>{event.note}</p>
                </div>
                <div className="event-status">
                  <span className="verified-status"><CheckCircle2 size={13} /> 已验证 · {event.multiple}</span>
                  <a href={event.source} target="_blank" rel="noreferrer">
                    官方来源 <ExternalLink size={14} />
                  </a>
                </div>
                <span className="row-number">{String(index + 1).padStart(2, '0')}</span>
              </article>
            ))}
          </div>
        </section>

        <section className="validated-section" aria-labelledby="evidence-heading">
          <div className="section-heading">
            <div>
              <p className="section-index">02 / VERIFIED IMPACT</p>
              <h2 id="evidence-heading">历史冲击强度</h2>
            </div>
            <p>COMEX黄金连续合约 · 发布后首个30分钟</p>
          </div>

          <div className="impact-ranking">
            {verifiedCategories.map((category) => (
              <article className="rank-card" key={category.code}>
                <div className="rank-top">
                  <span className="rank-number">{category.rank}</span>
                  <span className="significant-pill">{category.significance}</span>
                </div>
                <span className="rank-code">{category.code}</span>
                <h3>{category.title}</h3>
                <div className="rank-impact">
                  <strong>{category.multiple.toFixed(2)}×</strong>
                  <span>相对同钟点常态波动</span>
                </div>
                <div className="impact-bar" aria-hidden="true">
                  <i style={{ width: `${(category.multiple / 5.14) * 100}%` }} />
                </div>
                <dl className="rank-stats">
                  <div><dt>30分钟中位振幅</dt><dd>{category.range}</dd></div>
                  <div><dt>有效事件样本</dt><dd>{category.samples}</dd></div>
                  <div><dt>高于对照中位数</dt><dd>{category.above}</dd></div>
                </dl>
              </article>
            ))}
          </div>
          <p className="scope-note">
            主指标为发布后首个30分钟高低振幅；对照同纽约钟点和同星期窗口。未达到“显著性通过且中位冲击≥2倍”的事件不展示、不提醒。
            杰克逊霍尔类别严格限定为在任美联储主席的年会主旨演讲，主结果使用2016—2025年10个年度样本并排除触发研究的2026年观察。
          </p>
        </section>

        <section className="method-strip">
          <div>
            <p className="section-index">03 / ADMISSION RULE</p>
            <h2>最高级提醒只有一道窄门</h2>
          </div>
          <ol>
            <li><span>01</span>官方来源锁定准确发布时间</li>
            <li><span>02</span>统计发布后首个30分钟振幅</li>
            <li><span>03</span>与同钟点、同星期窗口配对检验</li>
            <li><span>04</span>FDR显著且冲击≥2倍才正式收录</li>
          </ol>
        </section>

        <footer>
          <span>开源研究项目 · 少而重要 · 结论可复现</span>
          <span>仅用于市场研究，不构成投资建议</span>
        </footer>
      </div>
    </main>
  );
}
