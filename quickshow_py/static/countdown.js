// Any element like <span class="countdown" data-seconds="540"> counts down, then reloads the page
document.querySelectorAll('.countdown[data-seconds]').forEach(function (el) {
  let left = Number(el.dataset.seconds);
  function tick() {
    const m = String(Math.floor(left / 60)).padStart(2, '0');
    const s = String(left % 60).padStart(2, '0');
    el.textContent = m + ':' + s;
    el.classList.toggle('urgent', left < 60);
    if (left <= 0) { clearInterval(timer); location.reload(); }
    left -= 1;
  }
  const timer = setInterval(tick, 1000);
  tick();
});
