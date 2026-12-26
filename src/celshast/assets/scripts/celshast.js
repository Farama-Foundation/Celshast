import { setupFundraiserBanner } from "./fundraiser.js";

function setupScrolling() {
  const toc = document.querySelector(".toc-scroll");
  let lastY = window.scrollY;
  let ticking = false;

  window.addEventListener("scroll", () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      ticking = false;
      const y = window.scrollY;
      document.documentElement.classList.toggle(
        "show-back-to-top",
        y >= 64 && y < lastY,
      );
      lastY = y;
      if (!toc) return;
      if (y <= 0) toc.scrollTop = 0;
      else if (
        Math.ceil(y + innerHeight) >= document.documentElement.scrollHeight
      )
        toc.scrollTop = toc.scrollHeight;
    });
  });
}

function setupTheme() {
  const buttons = document.querySelectorAll(".theme-toggle");
  function updateLabel() {
    for (const button of buttons) {
      button.title = `Change color theme (currently ${document.body.dataset.theme})`;
      button.setAttribute("aria-label", button.title);
    }
  }
  updateLabel();
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      const modes = dark
        ? ["auto", "light", "dark"]
        : ["auto", "dark", "light"];
      const current = modes.indexOf(document.body.dataset.theme);
      const next = modes[(current + 1) % modes.length];
      document.body.dataset.theme = next;
      updateLabel();
      try {
        localStorage.setItem("theme", next);
      } catch {
        // The current page still supports theme changes without storage.
      }
    });
  }
}

function setupProjectMenu() {
  const trigger = document.querySelector(".farama-header-menu__btn");
  const menu = document.getElementById("farama-menu");
  if (!menu || !trigger) return;
  trigger.addEventListener("click", () => {
    menu.showModal();
    trigger.setAttribute("aria-expanded", "true");
  });
  menu.querySelector("#farama-close-menu").addEventListener("click", () => {
    menu.close();
  });
  menu.addEventListener("close", () => {
    trigger.setAttribute("aria-expanded", "false");
    trigger.focus({ preventScroll: true });
  });
}

// Keep the label/checkbox fallback for visitors without JavaScript. Upgrade
// the visible opener to a native keyboard control once the page is ready.
function setupDrawer(selector, drawerId, background) {
  const label = document.querySelector(selector);
  const drawer = document.getElementById(drawerId);
  const closeButton = drawer?.querySelector(".drawer-close");
  if (!label?.control || !closeButton) return;
  const toggle = label.control;
  const trigger = document.createElement("button");
  trigger.type = "button";
  trigger.className = label.className;
  trigger.setAttribute("aria-controls", drawerId);
  trigger.append(...label.childNodes);
  label.replaceWith(trigger);

  const outside = document.querySelectorAll(background);
  function setOpen(open, restoreFocus = true) {
    toggle.checked = open;
    trigger.setAttribute("aria-expanded", String(open));
    if (open) {
      drawer.setAttribute("role", "dialog");
      drawer.setAttribute("aria-modal", "true");
      closeButton.focus({ preventScroll: true });
    } else {
      drawer.removeAttribute("role");
      drawer.removeAttribute("aria-modal");
    }
    outside.forEach((element) => (element.inert = open));
    if (!open && restoreFocus) trigger.focus({ preventScroll: true });
  }

  setOpen(false, false);
  trigger.addEventListener("click", () => setOpen(true));
  toggle.addEventListener("change", () => setOpen(toggle.checked));
  closeButton.addEventListener("click", () => setOpen(false));
  drawer.addEventListener("keydown", (event) => {
    if (toggle.checked && event.key === "Escape") setOpen(false);
  });
  drawer.addEventListener("click", (event) => {
    if (toggle.checked && event.target.closest("a[href]")) setOpen(false);
  });
  // A drawer becomes an ordinary sidebar when the viewport widens.
  window.addEventListener("resize", () => {
    if (toggle.checked && !trigger.getClientRects().length)
      setOpen(false, false);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  document.documentElement.classList.remove("no-js");
  setupFundraiserBanner();
  setupTheme();
  setupScrolling();
  setupProjectMenu();
  setupDrawer(
    ".nav-overlay-icon",
    "site-navigation",
    ".farama-header, .main-container",
  );
  setupDrawer(
    ".toc-overlay-icon",
    "page-contents",
    ".farama-header, .sidebar-drawer, .announcement, .farama-donate-banner, .content",
  );
});
