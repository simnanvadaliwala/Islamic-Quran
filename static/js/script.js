/* ==========================================================================
   Quran & Hadith – Islamic Knowledge Portal
   Frontend interactivity: Dark/Light theme toggle & progressive enhancements
   ========================================================================== */

(function () {
  "use strict";

  const root = document.documentElement;
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

  function updateThemeIcon(theme) {
    const icon = document.getElementById("themeToggleIcon");
    const label = document.getElementById("themeToggleLabel");
    if (!icon) return;
    if (theme === "dark") {
      icon.classList.remove("bi-moon-stars");
      icon.classList.add("bi-sun");
      if (label && label.dataset.lightLabel) {
        label.textContent = label.dataset.lightLabel;
      }
    } else {
      icon.classList.remove("bi-sun");
      icon.classList.add("bi-moon-stars");
      if (label && label.dataset.darkLabel) {
        label.textContent = label.dataset.darkLabel;
      }
    }
  }

  function applyTheme(theme) {
    const safeTheme = theme === "dark" ? "dark" : "light";
    root.setAttribute("data-theme", safeTheme);
    root.setAttribute("data-bs-theme", safeTheme);
    updateThemeIcon(safeTheme);
    try {
      localStorage.setItem("portal_theme", safeTheme);
    } catch (_) {
      // Ignore storage errors in restricted browsing modes
    }
  }

  async function persistTheme(theme) {
    try {
      await fetch("/set-theme", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify({ theme }),
      });
    } catch (_) {
      // Client-side theme remains active even if request fails
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    const initialTheme = root.getAttribute("data-theme") || "light";
    updateThemeIcon(initialTheme);

    const toggleBtn = document.getElementById("themeToggleBtn");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", function () {
        const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
        const next = current === "dark" ? "light" : "dark";
        applyTheme(next);
        persistTheme(next);
      });
    }

    // Bootstrap client-side form validation styling
    document.querySelectorAll(".needs-validation").forEach(function (form) {
      form.addEventListener("submit", function (event) {
        if (!form.checkValidity()) {
          event.preventDefault();
          event.stopPropagation();
        }
        form.classList.add("was-validated");
      });
    });
  });
})();
