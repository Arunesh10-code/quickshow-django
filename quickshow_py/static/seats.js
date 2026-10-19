// Seat picking: toggles seats, keeps the hidden field and the total in sync
(function () {
  const map = document.querySelector('.seat-map');
  if (!map) return;
  const MAX = Number(map.dataset.max);
  const price = Number(map.dataset.price);
  const input = document.getElementById('seats-input');
  const label = document.getElementById('picked');
  const total = document.getElementById('total');
  const button = document.getElementById('continue');
  let picked = [];

  function render() {
    label.textContent = picked.length ? picked.join(', ') : 'No seats selected';
    total.textContent = 'Total ₹' + picked.length * price;
    input.value = picked.join(',');
    button.disabled = picked.length === 0;
  }

  map.addEventListener('click', function (e) {
    const seat = e.target.closest('.seat');
    if (!seat || seat.disabled) return;
    const id = seat.dataset.seat;
    if (picked.includes(id)) {
      picked = picked.filter((s) => s !== id);
      seat.classList.remove('on');
    } else {
      if (picked.length >= MAX) return alert('You can select up to ' + MAX + ' seats');
      picked.push(id);
      seat.classList.add('on');
    }
    render();
  });
  render();
})();
