/* Interactive Heritage Section Tabs & Timeline Reveal */
document.addEventListener("DOMContentLoaded", () => {
  const tabs = document.querySelectorAll("[data-heritage-tab]");
  const panels = document.querySelectorAll("[data-heritage-panel]");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.heritageTab;
      tabs.forEach((t) => t.classList.toggle("active", t === tab));
      panels.forEach((p) => {
        const match = target === "all" || p.dataset.heritagePanel === target;
        p.style.display = match ? "" : "none";
      });
    });
  });
});
