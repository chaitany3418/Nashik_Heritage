/* Gallery Masonry Lightbox with Zoom & Prev/Next Navigation */
(function () {
  const modal = document.getElementById("galleryLightbox");
  if (!modal) return;

  const imgEl = document.getElementById("lightboxImg");
  const titleEl = document.getElementById("lightboxTitle");
  const capEl = document.getElementById("lightboxCaption");
  const videoWrap = document.getElementById("lightboxVideoWrap");
  const items = Array.from(document.querySelectorAll(".gallery-trigger"));
  let currentIndex = 0;

  function showItem(idx) {
    if (!items.length) return;
    currentIndex = (idx + items.length) % items.length;
    const el = items[currentIndex];
    const type = el.dataset.type;
    titleEl.textContent = el.dataset.title || "";
    capEl.textContent = `${el.dataset.caption || ""} · ${el.dataset.location || ""}`;
    imgEl.classList.remove("zoomed");

    if (type === "video") {
      imgEl.style.display = "none";
      videoWrap.style.display = "block";
      videoWrap.innerHTML = `<iframe src="${el.dataset.url}" title="${el.dataset.title}" style="width:100%;aspect-ratio:16/9;border:0;border-radius:12px;" allowfullscreen></iframe>`;
    } else {
      videoWrap.style.display = "none";
      videoWrap.innerHTML = "";
      imgEl.style.display = "block";
      imgEl.src = el.dataset.url;
      imgEl.alt = el.dataset.title || "";
    }
    modal.classList.add("open");
  }

  function closeModal() {
    modal.classList.remove("open");
    videoWrap.innerHTML = "";
  }

  items.forEach((el, idx) => el.addEventListener("click", () => showItem(idx)));
  document.getElementById("lightboxClose")?.addEventListener("click", closeModal);
  document.getElementById("lightboxPrev")?.addEventListener("click", () => showItem(currentIndex - 1));
  document.getElementById("lightboxNext")?.addEventListener("click", () => showItem(currentIndex + 1));
  imgEl?.addEventListener("click", () => imgEl.classList.toggle("zoomed"));

  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });

  document.addEventListener("keydown", (e) => {
    if (!modal.classList.contains("open")) return;
    if (e.key === "Escape") closeModal();
    if (e.key === "ArrowLeft") showItem(currentIndex - 1);
    if (e.key === "ArrowRight") showItem(currentIndex + 1);
  });
})();
