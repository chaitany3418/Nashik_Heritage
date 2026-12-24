/* =====================================================================
   Interactive Travel Itinerary Planner
   Supports day-wise stops, reordering, budget & distance calculation,
   save/edit/delete via Flask REST API, print & PDF export.
   ===================================================================== */

(function () {
  const appEl = document.getElementById("itineraryApp");
  if (!appEl) return;

  const attractions = JSON.parse(appEl.dataset.attractions || "[]");
  const attrById = Object.fromEntries(attractions.map((a) => [a.id, a]));
  const isAuthenticated = appEl.dataset.authenticated === "true";

  const titleEl = document.getElementById("itinTitle");
  const destEl = document.getElementById("itinDest");
  const startEl = document.getElementById("itinStart");
  const endEl = document.getElementById("itinEnd");
  const travelersEl = document.getElementById("itinTravelers");
  const notesEl = document.getElementById("itinNotes");
  const daysContainer = document.getElementById("daysContainer");
  const totalBudgetEl = document.getElementById("totalBudgetVal");
  const totalDistEl = document.getElementById("totalDistVal");
  const totalStopsEl = document.getElementById("totalStopsVal");

  let currentEditId = null;
  let days = [
    { day_number: 1, theme: "Sacred Panchavati & Ancient Caves", stops: [] },
    { day_number: 2, theme: "Trimbakeshwar & Sunset Hills", stops: [] },
  ];

  // Set default dates
  const today = new Date();
  const nextWeek = new Date(today.getTime() + 7 * 86400000);
  const nextWeek2 = new Date(today.getTime() + 8 * 86400000);
  if (startEl && !startEl.value) startEl.value = nextWeek.toISOString().slice(0, 10);
  if (endEl && !endEl.value) endEl.value = nextWeek2.toISOString().slice(0, 10);

  function haversineKm(a, b) {
    if (!a || !b || a.latitude == null || b.latitude == null) return 8.0;
    const R = 6371;
    const toRad = (v) => (v * Math.PI) / 180;
    const dLat = toRad(b.latitude - a.latitude);
    const dLon = toRad(b.longitude - a.longitude);
    const h =
      Math.sin(dLat / 2) ** 2 +
      Math.cos(toRad(a.latitude)) * Math.cos(toRad(b.latitude)) * Math.sin(dLon / 2) ** 2;
    return Math.round(2 * R * Math.asin(Math.sqrt(h)) * 1.25 * 10) / 10;
  }

  function recalcTotals() {
    let costPerPerson = 0;
    let totalDist = 0;
    let stopCount = 0;
    let prevAttr = null;

    days.forEach((d) => {
      d.stops.forEach((s) => {
        stopCount += 1;
        costPerPerson += Number(s.estimated_cost || 0);
        const attr = attrById[s.attraction_id];
        if (prevAttr && attr) {
          totalDist += haversineKm(prevAttr, attr);
        }
        if (attr) prevAttr = attr;
      });
    });

    const travelers = Math.max(1, parseInt(travelersEl?.value || "1", 10));
    if (totalBudgetEl) totalBudgetEl.textContent = "₹" + Math.round(costPerPerson * travelers).toLocaleString("en-IN");
    if (totalDistEl) totalDistEl.textContent = totalDist.toFixed(1) + " km";
    if (totalStopsEl) totalStopsEl.textContent = String(stopCount);
  }

  function renderDays() {
    daysContainer.innerHTML = "";
    days.forEach((day, dIdx) => {
      const card = document.createElement("div");
      card.className = "lux-card mb-4 p-4";
      card.style.height = "auto";
      card.innerHTML = `
        <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">
          <div>
            <span class="timeline-year mb-1">Day ${day.day_number}</span>
            <input type="text" class="form-control form-control-sm fw-bold mt-1" value="${day.theme || ""}" data-theme-idx="${dIdx}" placeholder="Day theme..." style="min-width:240px;">
          </div>
          <div class="d-flex gap-2 no-print">
            <select class="form-select form-select-sm" data-add-select="${dIdx}" style="max-width:220px;">
              <option value="">+ Choose attraction...</option>
              ${attractions.map((a) => `<option value="${a.id}">${a.name} (${a.category})</option>`).join("")}
            </select>
            <button type="button" class="btn-navy btn-sm py-1 px-3" data-add-btn="${dIdx}">Add</button>
            ${days.length > 1 ? `<button type="button" class="btn-outline-navy btn-sm py-1 px-2" data-remove-day="${dIdx}" title="Remove day">✕</button>` : ""}
          </div>
        </div>
        <div class="timeline mb-0" data-stops-day="${dIdx}">
          ${
            day.stops.length === 0
              ? `<div class="text-muted small py-2">No stops added yet. Select an attraction above to build Day ${day.day_number}.</div>`
              : day.stops
                  .map(
                    (s, sIdx) => `
              <div class="timeline-item mb-3 p-3">
                <div class="d-flex flex-wrap justify-content-between align-items-start gap-2">
                  <div>
                    <strong>${s.title}</strong>
                    <span class="badge bg-light text-dark ms-2 border">${s.category || "Stop"}</span>
                    <div class="small text-muted mt-1">
                      Start: <input type="time" value="${s.start_time || "09:00"}" data-sfield="start_time" data-d="${dIdx}" data-s="${sIdx}" class="border rounded px-1">
                      · Duration: <input type="number" step="0.5" min="0.5" max="12" value="${s.duration_hrs || 2}" data-sfield="duration_hrs" data-d="${dIdx}" data-s="${sIdx}" class="border rounded px-1" style="width:58px;"> hrs
                      · Cost/person: ₹<input type="number" step="50" min="0" value="${s.estimated_cost || 0}" data-sfield="estimated_cost" data-d="${dIdx}" data-s="${sIdx}" class="border rounded px-1" style="width:72px;">
                    </div>
                    <input type="text" class="form-control form-control-sm mt-2" placeholder="Add personal travel note..." value="${s.notes || ""}" data-sfield="notes" data-d="${dIdx}" data-s="${sIdx}">
                  </div>
                  <div class="d-flex gap-1 no-print">
                    <button type="button" class="btn btn-sm btn-outline-secondary" data-move="up" data-d="${dIdx}" data-s="${sIdx}" ${sIdx === 0 ? "disabled" : ""}>↑</button>
                    <button type="button" class="btn btn-sm btn-outline-secondary" data-move="down" data-d="${dIdx}" data-s="${sIdx}" ${sIdx === day.stops.length - 1 ? "disabled" : ""}>↓</button>
                    <button type="button" class="btn btn-sm btn-outline-danger" data-del-stop="1" data-d="${dIdx}" data-s="${sIdx}">✕</button>
                  </div>
                </div>
              </div>`
                  )
                  .join("")
          }
        </div>
      `;
      daysContainer.appendChild(card);
    });

    // Bind events
    daysContainer.querySelectorAll("[data-theme-idx]").forEach((inp) => {
      inp.addEventListener("change", (e) => {
        days[parseInt(e.target.dataset.themeIdx, 10)].theme = e.target.value;
      });
    });

    daysContainer.querySelectorAll("[data-add-btn]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const dIdx = parseInt(btn.dataset.addBtn, 10);
        const sel = daysContainer.querySelector(`[data-add-select="${dIdx}"]`);
        const attrId = parseInt(sel.value, 10);
        if (!attrId || !attrById[attrId]) return;
        const a = attrById[attrId];
        days[dIdx].stops.push({
          attraction_id: a.id,
          title: a.name,
          category: a.category,
          start_time: "09:30",
          duration_hrs: a.recommended_duration_hrs || 2,
          estimated_cost: a.estimated_cost || 0,
          notes: "",
        });
        renderDays();
        recalcTotals();
      });
    });

    daysContainer.querySelectorAll("[data-remove-day]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const dIdx = parseInt(btn.dataset.removeDay, 10);
        days.splice(dIdx, 1);
        days.forEach((d, i) => (d.day_number = i + 1));
        renderDays();
        recalcTotals();
      });
    });

    daysContainer.querySelectorAll("[data-sfield]").forEach((inp) => {
      inp.addEventListener("change", (e) => {
        const d = parseInt(e.target.dataset.d, 10);
        const s = parseInt(e.target.dataset.s, 10);
        const f = e.target.dataset.sfield;
        days[d].stops[s][f] = f === "duration_hrs" || f === "estimated_cost" ? Number(e.target.value) : e.target.value;
        recalcTotals();
      });
    });

    daysContainer.querySelectorAll("[data-move]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const d = parseInt(btn.dataset.d, 10);
        const s = parseInt(btn.dataset.s, 10);
        const dir = btn.dataset.move === "up" ? -1 : 1;
        const target = s + dir;
        if (target < 0 || target >= days[d].stops.length) return;
        const arr = days[d].stops;
        [arr[s], arr[target]] = [arr[target], arr[s]];
        renderDays();
        recalcTotals();
      });
    });

    daysContainer.querySelectorAll("[data-del-stop]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const d = parseInt(btn.dataset.d, 10);
        const s = parseInt(btn.dataset.s, 10);
        days[d].stops.splice(s, 1);
        renderDays();
        recalcTotals();
      });
    });
  }

  document.getElementById("btnAddDay")?.addEventListener("click", () => {
    days.push({ day_number: days.length + 1, theme: `Day ${days.length + 1} Discoveries`, stops: [] });
    renderDays();
  });

  travelersEl?.addEventListener("change", recalcTotals);

  // Save itinerary to Flask REST API
  document.getElementById("btnSaveItinerary")?.addEventListener("click", async () => {
    if (!isAuthenticated) {
      window.location.href = "/login?next=/itinerary";
      return;
    }
    const payload = {
      title: (titleEl.value || "").trim() || "My Nashik Heritage Journey",
      destination_id: destEl.value ? parseInt(destEl.value, 10) : null,
      start_date: startEl.value,
      end_date: endEl.value,
      travelers_count: parseInt(travelersEl.value || "2", 10),
      notes: notesEl.value || "",
      days,
    };
    const url = currentEditId ? `/api/itineraries/${currentEditId}` : "/api/itineraries";
    const method = currentEditId ? "PUT" : "POST";
    try {
      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        window.showToast(data.error || "Could not save itinerary.");
        return;
      }
      window.showToast(data.message || "Itinerary saved!");
      setTimeout(() => window.location.reload(), 900);
    } catch {
      window.showToast("Network error saving itinerary.");
    }
  });

  // Delete saved itinerary
  document.querySelectorAll("[data-delete-itin]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (!confirm("Delete this saved itinerary?")) return;
      const id = btn.dataset.deleteItin;
      const res = await fetch(`/api/itineraries/${id}`, { method: "DELETE" });
      if (res.ok) {
        window.showToast("Itinerary deleted.");
        btn.closest(".saved-itin-card")?.remove();
      }
    });
  });

  // Load saved itinerary into planner
  document.querySelectorAll("[data-load-itin]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const data = JSON.parse(btn.dataset.loadItin);
      currentEditId = data.id;
      titleEl.value = data.title;
      startEl.value = data.start_date;
      endEl.value = data.end_date;
      travelersEl.value = data.travelers_count;
      notesEl.value = data.notes || "";
      days = data.days || [];
      renderDays();
      recalcTotals();
      window.scrollTo({ top: 180, behavior: "smooth" });
      window.showToast(`Loaded "${data.title}" for editing.`);
    });
  });

  // Print & PDF Download
  document.getElementById("btnPrintItin")?.addEventListener("click", () => window.print());
  document.getElementById("btnPdfItin")?.addEventListener("click", () => {
    if (!window.jspdf || !window.jspdf.jsPDF) {
      window.print();
      return;
    }
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();
    doc.setFont("helvetica", "bold");
    doc.setFontSize(18);
    doc.text(titleEl.value || "Nashik Heritage Itinerary", 16, 20);
    doc.setFont("helvetica", "normal");
    doc.setFontSize(11);
    doc.text(`Dates: ${startEl.value} to ${endEl.value}  |  Travelers: ${travelersEl.value}`, 16, 29);
    doc.text(`Est. Budget: ${totalBudgetEl.textContent}  |  Est. Distance: ${totalDistEl.textContent}`, 16, 36);

    let y = 48;
    days.forEach((d) => {
      if (y > 265) { doc.addPage(); y = 20; }
      doc.setFont("helvetica", "bold");
      doc.setFontSize(13);
      doc.text(`Day ${d.day_number}: ${d.theme || "Explore"}`, 16, y);
      y += 7;
      doc.setFont("helvetica", "normal");
      doc.setFontSize(10.5);
      d.stops.forEach((s) => {
        if (y > 272) { doc.addPage(); y = 20; }
        doc.text(`• ${s.start_time || "09:00"} — ${s.title} (${s.duration_hrs}h, Rs.${s.estimated_cost})`, 20, y);
        y += 6;
        if (s.notes) {
          doc.setTextColor(100);
          doc.text(`   Note: ${s.notes}`, 20, y);
          doc.setTextColor(0);
          y += 5;
        }
      });
      y += 5;
    });
    doc.save(`${(titleEl.value || "nashik-itinerary").toLowerCase().replace(/\s+/g, "-")}.pdf`);
  });

  // Initial seed suggestion
  if (attractions.length >= 2) {
    days[0].stops.push({
      attraction_id: attractions[0].id,
      title: attractions[0].name,
      category: attractions[0].category,
      start_time: "08:00",
      duration_hrs: attractions[0].recommended_duration_hrs || 2,
      estimated_cost: attractions[0].estimated_cost || 0,
      notes: "Arrive early for serene morning light.",
    });
  }
  renderDays();
  recalcTotals();
})();
