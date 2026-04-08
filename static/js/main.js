let readingsChart = null;

function showToast(message, kind = 'success') {
  let toastRegion = document.querySelector('.toast-region');
  if (!toastRegion) {
    toastRegion = document.createElement('div');
    toastRegion.className = 'toast-region';
    document.body.appendChild(toastRegion);
  }

  const toast = document.createElement('div');
  toast.className = `toast toast-${kind}`;
  toast.textContent = message;
  toastRegion.appendChild(toast);

  requestAnimationFrame(() => {
    toast.classList.add('is-visible');
  });

  window.setTimeout(() => {
    toast.classList.remove('is-visible');
    window.setTimeout(() => toast.remove(), 220);
  }, 2200);
}

function buildChart(readings) {
  const canvas = document.getElementById('readingsChart');
  if (!canvas || !Array.isArray(readings)) {
    return;
  }

  if (readingsChart) {
    readingsChart.destroy();
  }

  const labels = readings.map((item) => item.timestamp);
  const temperatures = readings.map((item) => Number(item.temperatura));
  const humidity = readings.map((item) => Number(item.umidade));

  readingsChart = new Chart(canvas, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Temperatura (°C)',
          data: temperatures,
          borderColor: '#0f6c5e',
          backgroundColor: 'rgba(15, 108, 94, 0.12)',
          tension: 0.35,
          fill: true,
        },
        {
          label: 'Umidade (%)',
          data: humidity,
          borderColor: '#9e3d2f',
          backgroundColor: 'rgba(158, 61, 47, 0.12)',
          tension: 0.35,
          fill: true,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          position: 'bottom',
        },
      },
      scales: {
        y: {
          beginAtZero: false,
        },
      },
    },
  });
}

async function refreshHome() {
  const response = await fetch('/api/leituras?limite=10');
  const readings = await response.json();
  const body = document.getElementById('latest-readings-body');
  const status = document.getElementById('last-update');
  if (!body || !status) {
    return;
  }

  body.innerHTML = readings.map((item) => `
    <tr>
      <td>${item.id}</td>
      <td>${item.temperatura} °C</td>
      <td>${item.umidade} %</td>
      <td>${item.pressao ?? '--'}</td>
      <td>${item.timestamp}</td>
    </tr>
  `).join('');
  status.textContent = `Atualizado em ${new Date().toLocaleTimeString()}`;
  buildChart(readings.slice().reverse());
}

async function deleteReading(button) {
  const id = button.dataset.id;
  const response = await fetch(`/leituras/${id}`, { method: 'DELETE' });
  if (response.ok) {
    showToast('Leitura excluída com sucesso.', 'success');
    button.closest('tr').remove();
  } else {
    showToast('Não foi possível excluir a leitura.', 'error');
  }
}

async function submitEdit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const id = form.dataset.readingId;
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  const response = await fetch(`/leituras/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (response.ok) {
    window.location.href = '/leituras';
  }
}

document.addEventListener('DOMContentLoaded', () => {
  if (window.__INITIAL_READINGS__) {
    buildChart(window.__INITIAL_READINGS__.slice().reverse());
  }

  const refreshBtn = document.getElementById('refreshBtn');
  if (refreshBtn) {
    refreshBtn.addEventListener('click', refreshHome);
  }

  document.querySelectorAll('.delete-reading').forEach((button) => {
    button.addEventListener('click', () => deleteReading(button));
  });

  const editForm = document.getElementById('edit-form');
  if (editForm) {
    editForm.addEventListener('submit', submitEdit);
  }
});
