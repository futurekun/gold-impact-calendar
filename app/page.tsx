'use client';

import { useEffect, useMemo, useState } from 'react';
import {
  Activity,
  ArrowDownRight,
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
    day: '04',
    month: 'SEP',
    time: '20:30',
    title: '美国非农就业报告',
    code: 'NFP',
    risk: '极高候选',
    note: '重点观察新增就业、失业率与工资增速相对预期的偏差。',
    source: 'https://www.bls.gov/schedule/news_release/empsit.htm',
    status: '待历史样本验证',
  },
  {
    id: 'cpi-2026-09',
    date: '2026-09-11T20:30:00+08:00',
    day: '11',
    month: 'SEP',
    time: '20:30',
    title: '美国消费者价格指数',
    code: 'CPI',
    risk: '极高候选',
    note: '核心通胀的预期差通常先传导至美元与美债收益率。',
    source: 'https://www.bls.gov/schedule/news_release/cpi.htm',
    status: '待历史样本验证',
  },
  {
    id: 'fomc-2026-09',
    date: '2026-09-17T02:00:00+08:00',
    day: '17',
    month: 'SEP',
    time: '02:00',
    title: 'FOMC 利率决议',
    code: 'FOMC',
    risk: '极高候选',
    note: '决议、点阵图与30分钟后的主席发布会构成连续风险窗口。',
    source: 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm',
    status: '待历史样本验证',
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
    () => events.find((event) => now === null || new Date(event.date).getTime() > now) ?? events[0],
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
          官方日历 · 北京时间
        </div>
      </header>

      <div className="page-shell" id="top">
        <section className="hero-grid">
          <div className="hero-copy">
            <p className="eyebrow">只提醒真正会让金价剧烈波动的事</p>
            <h1>重大事件，不靠印象。<br /><span>用价格证明。</span></h1>
            <p className="hero-description">
              聚合官方事件时间，并用黄金期货分钟行情逐项检验。通过异常波动验证，才进入最高级提醒名单。
            </p>
            <div className="principle-row">
              <span><ShieldCheck size={16} /> 官方事件源</span>
              <span><FlaskConical size={16} /> 事件研究验证</span>
              <span><Clock3 size={16} /> Asia/Shanghai</span>
            </div>
          </div>

          <article className="next-card">
            <div className="next-card-top">
              <span className="label">NEXT RISK WINDOW</span>
              <span className="candidate-pill">研究候选</span>
            </div>
            <div className="next-event-name">
              <span>{nextEvent.code}</span>
              <h2>{nextEvent.title}</h2>
            </div>
            <div className="countdown">{formatCountdown(nextEvent.date, now)}</div>
            <div className="next-meta">
              <div><span>北京时间</span><strong>09月04日 · 20:30</strong></div>
              <div><span>风险等级</span><strong>{nextEvent.risk}</strong></div>
            </div>
          </article>
        </section>

        <section className="section-block" aria-labelledby="upcoming-heading">
          <div className="section-heading">
            <div>
              <p className="section-index">01 / UPCOMING</p>
              <h2 id="upcoming-heading">下一批重大事件</h2>
            </div>
            <p>时间来自美联储与美国劳工统计局官方日历</p>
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
                  <span>{event.status}</span>
                  <a href={event.source} target="_blank" rel="noreferrer">
                    官方来源 <ExternalLink size={14} />
                  </a>
                </div>
                <span className="row-number">0{index + 1}</span>
              </article>
            ))}
          </div>
        </section>

        <section className="evidence-grid" aria-labelledby="evidence-heading">
          <article className="evidence-card">
            <div className="verified-stamp"><CheckCircle2 size={17} /> 单次冲击显著</div>
            <p className="section-index">02 / VERIFIED CASE</p>
            <h2 id="evidence-heading">杰克逊霍尔<br />美联储主席主旨演讲</h2>
            <p className="evidence-date">2026.08.28 · 22:00 北京时间</p>
            <div className="category-warning">
              事件类别尚未验证 <strong>n = 1</strong>
            </div>
            <a
              className="text-link"
              href="https://www.federalreserve.gov/newsevents/speech/warsh20260828a.htm"
              target="_blank"
              rel="noreferrer"
            >
              查看美联储正式讲稿 <ExternalLink size={14} />
            </a>
          </article>

          <article className="impact-card">
            <div className="impact-direction">
              <ArrowDownRight size={32} />
              <span>事件后15分钟</span>
              <strong>-1.18%</strong>
            </div>
            <div className="impact-stats">
              <div><span>30分钟最大下探</span><strong>-1.46%</strong></div>
              <div><span>30分钟高低振幅</span><strong>2.03%</strong></div>
              <div><span>长期基准中位数</span><strong>0.219%</strong></div>
              <div><span>单侧经验 p 值</span><strong>0.000407</strong></div>
            </div>
            <div className="significance-strip">
              <div><span>对照区间</span><strong>2016.01—2026.08</strong></div>
              <div><span>同钟点样本</span><strong>2,456</strong></div>
              <div><span>中位数 95% CI</span><strong>0.212%—0.228%</strong></div>
              <div><span>相对中位数</span><strong>9.25×</strong></div>
            </div>
            <div className="range-visual" aria-label="事件振幅为常态中位数的5.6倍">
              <div className="range-baseline"><span>常态</span><i /></div>
              <div className="range-event"><span>本次</span><i /></div>
            </div>
            <p className="data-note">
              预先指定主指标：22:00—22:30高低振幅 · 单侧经验检验（+1有限样本修正）
            </p>
            <p className="data-note">
              1年、3年、5年、全样本及同星期稳健性检验均无对照窗口超过本次；多事件筛选时必须另做FDR校正。
            </p>
          </article>
        </section>

        <section className="method-strip">
          <div>
            <p className="section-index">03 / ADMISSION RULE</p>
            <h2>什么事件有资格进入最高级提醒？</h2>
          </div>
          <ol>
            <li><span>01</span>锁定官方公布的事件时点</li>
            <li><span>02</span>计算5/15/30/60分钟金价反应</li>
            <li><span>03</span>与同钟点历史波动分布比较</li>
            <li><span>04</span>多次样本稳定异常后正式收录</li>
          </ol>
        </section>

        <footer>
          <span>开源研究项目 · 数据透明 · 结论可复现</span>
          <span>仅用于市场研究，不构成投资建议</span>
        </footer>
      </div>
    </main>
  );
}
