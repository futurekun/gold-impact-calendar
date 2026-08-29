const events = [
  {
    date: '2026-09-04T20:30:00+08:00',
    displayDate: '09月04日 · 20:30',
    code: 'NFP',
    title: '美国非农就业报告',
    multiple: '3.25×',
  },
  {
    date: '2026-09-11T20:30:00+08:00',
    displayDate: '09月11日 · 20:30',
    code: 'CPI',
    title: '美国消费者价格指数',
    multiple: '2.20×',
  },
  {
    date: '2026-09-17T02:00:00+08:00',
    displayDate: '09月17日 · 02:00',
    code: 'FOMC',
    title: 'FOMC 利率决议',
    multiple: '5.14×',
  },
  {
    date: '2026-10-08T02:00:00+08:00',
    displayDate: '10月08日 · 02:00',
    code: 'MINUTES',
    title: 'FOMC 会议纪要',
    multiple: '2.53×',
  },
];

const countdown = document.querySelector('#countdown');
const nextCode = document.querySelector('#next-code');
const nextTitle = document.querySelector('#next-title');
const nextDate = document.querySelector('#next-date');
const nextMultiple = document.querySelector('#next-multiple');

function updateCountdown() {
  const now = Date.now();
  const event = events.find((item) => new Date(item.date).getTime() > now) ?? events[events.length - 1];
  const distance = new Date(event.date).getTime() - now;

  nextCode.textContent = event.code;
  nextTitle.textContent = event.title;
  nextDate.textContent = event.displayDate;
  nextMultiple.textContent = event.multiple;

  if (distance <= 0) {
    countdown.textContent = '等待官方日历更新';
    return;
  }

  const totalMinutes = Math.floor(distance / 60000);
  const days = Math.floor(totalMinutes / 1440);
  const hours = Math.floor((totalMinutes % 1440) / 60);
  const minutes = totalMinutes % 60;
  countdown.textContent = days > 0
    ? `${days}天 ${hours}小时 ${minutes}分钟`
    : `${hours}小时 ${minutes}分钟`;
}

updateCountdown();
window.setInterval(updateCountdown, 60000);
