// The shared Farama script supplies the campaign content and dismissal logic.
// Celshast owns its placement relative to the documentation header and sidebar.
export function setupFundraiserBanner() {
  const header = document.querySelector(".farama-header");
  if (!header || !document.querySelector(".page")) return;

  const previousTop = header.style.getPropertyValue("top");
  const previousPriority = header.style.getPropertyPriority("top");
  let activeBanner = null;
  let resizeObserver = null;
  let frame = null;

  function updateHeader() {
    frame = null;
    if (!activeBanner) return;
    // Fixed mobile headers follow the visible part of the notice. Absolute
    // desktop headers keep their document position as the page scrolls.
    const offset =
      getComputedStyle(header).position === "fixed"
        ? Math.max(0, activeBanner.getBoundingClientRect().bottom)
        : activeBanner.offsetHeight;
    header.style.setProperty("top", `${offset}px`);
  }

  function scheduleUpdate() {
    if (activeBanner && frame === null) {
      frame = requestAnimationFrame(updateHeader);
    }
  }

  function restoreHeader() {
    resizeObserver?.disconnect();
    resizeObserver = null;
    window.removeEventListener("resize", scheduleUpdate);
    window.removeEventListener("scroll", scheduleUpdate);
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
    if (previousTop) {
      header.style.setProperty("top", previousTop, previousPriority);
    } else {
      header.style.removeProperty("top");
    }
  }

  function syncBanner() {
    const banner = document.getElementById("farama-december-fundraiser");
    if (banner !== activeBanner) {
      restoreHeader();
      activeBanner = banner;
      if (banner) {
        banner.classList.add("celshast-fundraiser-banner");
        header.before(banner);
        if (typeof ResizeObserver !== "undefined") {
          resizeObserver = new ResizeObserver(scheduleUpdate);
          resizeObserver.observe(banner);
        }
        window.addEventListener("resize", scheduleUpdate);
        window.addEventListener("scroll", scheduleUpdate, { passive: true });
      }
    }
    scheduleUpdate();
  }

  // The campaign script can arrive after DOMContentLoaded. Also watch hidden
  // so the header is measured again when the remote stylesheet reveals it.
  new MutationObserver(syncBanner).observe(document.body, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ["hidden"],
  });
  syncBanner();
}
