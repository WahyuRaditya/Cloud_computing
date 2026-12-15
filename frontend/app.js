const form = document.getElementById("reservation-form");
const listEl = document.getElementById("reservations-list");
const statusEl = document.getElementById("status-msg");

async function loadReservations() {
  const res = await fetch("/api/reservations");
  const data = await res.json();
  if (!Array.isArray(data) || data.length === 0) {
    listEl.innerHTML = "<p>Belum ada reservasi.</p>";
    return;
  }
  listEl.innerHTML = data.map((r) => `
    <div class="item">
      <strong>#${r.id} - ${r.guest_name}</strong> (Kamar ${r.room_number})<br/>
      <small>${r.check_in} s.d. ${r.check_out}</small>
    </div>
  `).join("");
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  statusEl.textContent = "Menyimpan...";
  const payload = {
    guest_name: document.getElementById("guest_name").value,
    room_number: document.getElementById("room_number").value,
    check_in: document.getElementById("check_in").value,
    check_out: document.getElementById("check_out").value,
  };
  const res = await fetch("/api/reservations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    statusEl.textContent = "Reservasi berhasil disimpan!";
    form.reset();
    loadReservations();
  } else {
    statusEl.textContent = "Gagal menyimpan reservasi.";
  }
});

loadReservations();
