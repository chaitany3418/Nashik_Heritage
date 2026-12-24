/* =====================================================================
   Nashik Heritage Explorer — Core Frontend Interactions
   ===================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  // 1. Lucide Icons
  if (window.lucide) {
    lucide.createIcons();
  }

  // 2. AOS Scroll Animations
  if (window.AOS) {
    AOS.init({
      duration: 750,
      easing: "ease-out-cubic",
      once: true,
      offset: 60,
    });
  }

  // 3. Navbar scroll state & mobile drawer
  const nav = document.querySelector(".site-nav");
  const mobileToggle = document.getElementById("mobileNavToggle");
  const navLinks = document.getElementById("mainNavLinks");

  if (nav && !nav.classList.contains("solid")) {
    const updateNav = () => {
      nav.classList.toggle("scrolled", window.scrollY > 45);
    };
    updateNav();
    window.addEventListener("scroll", updateNav, { passive: true });
  }

  if (mobileToggle && navLinks) {
    mobileToggle.addEventListener("click", () => {
      navLinks.classList.toggle("open");
    });
  }

  // 4. GSAP Hero reveal & subtle parallax
  if (window.gsap) {
    const heroItems = document.querySelectorAll(".gsap-hero");
    if (heroItems.length) {
      gsap.from(heroItems, {
        y: 34,
        opacity: 0,
        duration: 0.9,
        stagger: 0.12,
        ease: "power3.out",
        clearProps: "transform",
      });
    }
    const heroBg = document.querySelector(".hero-bg");
    if (heroBg && window.ScrollTrigger) {
      gsap.registerPlugin(ScrollTrigger);
      gsap.to(heroBg, {
        yPercent: 14,
        ease: "none",
        scrollTrigger: {
          trigger: ".hero-lux",
          start: "top top",
          end: "bottom top",
          scrub: true,
        },
      });
    }
  }

  // 5. Animated Stat Counters
  const counters = document.querySelectorAll("[data-counter]");
  if (counters.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const el = entry.target;
          const target = parseInt(el.dataset.counter, 10) || 0;
          let current = 0;
          const step = Math.max(1, Math.ceil(target / 35));
          const timer = setInterval(() => {
            current += step;
            if (current >= target) {
              el.textContent = target + (el.dataset.suffix || "");
              clearInterval(timer);
            } else {
              el.textContent = current + (el.dataset.suffix || "");
            }
          }, 28);
          io.unobserve(el);
        });
      },
      { threshold: 0.35 }
    );
    counters.forEach((c) => io.observe(c));
  }

  // 6. Hide Skeleton Overlays smoothly after initial paint
  document.querySelectorAll("[data-skeleton-target]").forEach((skel) => {
    const targetId = skel.dataset.skeletonTarget;
    const target = document.getElementById(targetId);
    setTimeout(() => {
      skel.style.display = "none";
      if (target) target.style.display = "";
    }, 360);
  });

  // 7. Live Weather Badge (Homepage & Visitor Info)
  const weatherEl = document.getElementById("nashikWeatherBadge");
  if (weatherEl) {
    fetch("/api/weather")
      .then((r) => r.json())
      .then((d) => {
        weatherEl.innerHTML = `<i data-lucide="sun" style="width:15px;height:15px;color:#E6C88A"></i> ${d.city}: <strong>${d.temp_c}°C</strong> · ${d.condition}`;
        if (window.lucide) lucide.createIcons();
      })
      .catch(() => {});
  }

  // 8. AJAX Newsletter form
  const newsForm = document.getElementById("newsletterForm");
  if (newsForm) {
    newsForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const input = newsForm.querySelector("input[name='email']");
      const status = document.getElementById("newsletterStatus");
      try {
        const res = await fetch("/newsletter", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Requested-With": "XMLHttpRequest",
            "X-CSRFToken": newsForm.querySelector("input[name='csrf_token']")?.value || "",
          },
          body: JSON.stringify({ email: input.value }),
        });
        const data = await res.json();
        status.textContent = data.message;
        status.style.color = data.ok ? "#E6C88A" : "#fca5a5";
        if (data.ok) input.value = "";
      } catch {
        status.textContent = "Unable to subscribe right now. Please try again.";
        status.style.color = "#fca5a5";
      }
    });
  }

  // 9. Favourite toggle buttons (AJAX)
  document.querySelectorAll(".btn-fav-toggle").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.dataset.attractionId;
      try {
        const res = await fetch("/api/favourites/toggle", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ attraction_id: parseInt(id, 10) }),
        });
        if (res.status === 401 || res.redirected) {
          window.location.href = "/login?next=" + encodeURIComponent(window.location.pathname);
          return;
        }
        const data = await res.json();
        btn.classList.toggle("active", data.saved);
        const icon = btn.querySelector("svg, i");
        if (icon && data.saved) icon.style.fill = "#D6AD60";
        if (icon && !data.saved) icon.style.fill = "none";
        showToast(data.message || "Updated favourites");
      } catch {
        showToast("Please sign in to save favourites.");
      }
    });
  });

  // 10. AI Travel Assistant Widget
  const aiFab = document.getElementById("aiFabBtn");
  const aiPanel = document.getElementById("aiPanel");
  const aiClose = document.getElementById("aiCloseBtn");
  const aiForm = document.getElementById("aiForm");
  const aiInput = document.getElementById("aiInput");
  const aiMessages = document.getElementById("aiMessages");

  if (aiFab && aiPanel) {
    aiFab.addEventListener("click", () => aiPanel.classList.toggle("open"));
    aiClose?.addEventListener("click", () => aiPanel.classList.remove("open"));
    aiForm?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = aiInput.value.trim();
      if (!text) return;
      appendAiMsg(text, "user");
      aiInput.value = "";
      try {
        const res = await fetch("/api/ai-assistant", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text }),
        });
        const data = await res.json();
        appendAiMsg(data.reply, "bot");
      } catch {
        appendAiMsg("Sorry, I couldn't reach the heritage guide right now.", "bot");
      }
    });
  }

  function appendAiMsg(text, who) {
    if (!aiMessages) return;
    const div = document.createElement("div");
    div.className = `ai-msg ${who}`;
    div.textContent = text;
    aiMessages.appendChild(div);
    aiMessages.scrollTop = aiMessages.scrollHeight;
  }

  // 11. Auto-dismiss flash toasts
  setTimeout(() => {
    document.querySelectorAll(".auto-toast").forEach((t) => {
      t.style.opacity = "0";
      setTimeout(() => t.remove(), 400);
    });
  }, 4200);
});

window.showToast = function (msg) {
  let stack = document.querySelector(".toast-stack");
  if (!stack) {
    stack = document.createElement("div");
    stack.className = "toast-stack";
    document.body.appendChild(stack);
  }
  const el = document.createElement("div");
  el.style.cssText =
    "background:#101B2D;color:#fff;padding:0.75rem 1.15rem;border-radius:12px;border:1px solid rgba(214,173,96,0.45);box-shadow:0 12px 30px rgba(0,0,0,0.22);font-size:0.86rem;transition:opacity 0.35s;";
  el.textContent = msg;
  stack.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    setTimeout(() => el.remove(), 400);
  }, 3000);
};
