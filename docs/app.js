const target = new Date('2026-09-04T20:30:00+08:00').getTime();
const countdown = document.querySelector('#countdown');

function updateCountdown() {
  const distance = target - Date.now();
  if (distance <= 0) {
    countdown.textContent = '事件已发生';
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
