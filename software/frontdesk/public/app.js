const form = document.getElementById('booking');
const slots = document.getElementById('slots');
const notice = document.getElementById('notice');

async function api(url, options) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}

function say(message, kind = '') {
  notice.textContent = message;
  notice.className = kind;
}

async function loadSlots() {
  const day = form.day.value;
  if (!day) return;
  try {
    const times = await api(`/api/slots?day=${encodeURIComponent(day)}`);
    if (day !== form.day.value) return; // a newer date was picked meanwhile
    slots.replaceChildren(...times.map((time) => {
      const label = document.createElement('label');
      const input = Object.assign(document.createElement('input'), { type: 'radio', name: 'time', value: time, required: true });
      label.append(input, document.createElement('span'));
      label.lastChild.textContent = time;
      return label;
    }));
    if (!times.length) slots.textContent = 'Fully booked. Try another date.';
    say('');
  } catch (error) {
    slots.replaceChildren();
    say(error.message, 'error');
  }
}

form.day.addEventListener('change', loadSlots);

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  try {
    const booking = await api('/api/bookings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    await loadSlots();
    say(`Booked: ${booking.day} at ${booking.time}. Reference #${booking.id}.`, 'ok');
  } catch (error) {
    await loadSlots();
    say(error.message, 'error');
  }
});

const today = new Date().toISOString().slice(0, 10);
form.day.min = today;

api('/api/services').then((services) => {
  for (const [value, label] of Object.entries(services)) form.service.add(new Option(label, value));
}).catch(() => say('Could not reach the server.', 'error'));
