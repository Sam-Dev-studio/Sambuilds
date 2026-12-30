const form = document.getElementById('login');
const rows = document.getElementById('rows');
const notice = document.getElementById('notice');

// The token stays in memory only; it is never stored in the browser.
async function api(path, method = 'GET') {
  const res = await fetch(path, { method, headers: { Authorization: `Bearer ${form.token.value}` } });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}

async function load() {
  try {
    const bookings = await api('/api/bookings');
    rows.replaceChildren(...bookings.map((b) => {
      const tr = document.createElement('tr');
      // textContent keeps user-supplied names from being read as HTML.
      for (const value of [b.day, b.time, b.service, b.name, b.email]) tr.insertCell().textContent = value;
      const button = document.createElement('button');
      button.textContent = 'Cancel';
      button.className = 'quiet';
      button.addEventListener('click', async () => {
        try { await api(`/api/bookings/${b.id}`, 'DELETE'); await load(); }
        catch (error) { notice.textContent = error.message; }
      });
      tr.insertCell().append(button);
      return tr;
    }));
    notice.textContent = `${bookings.length} booking(s).`;
  } catch (error) {
    rows.replaceChildren();
    notice.textContent = error.message;
  }
}

form.addEventListener('submit', (event) => { event.preventDefault(); load(); });
