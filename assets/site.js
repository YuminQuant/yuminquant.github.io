(() => {
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.getElementById("navigation");
  const header = document.querySelector(".site-header");
  const setOpen = (open) => {
    toggle.setAttribute("aria-expanded", String(open));
    toggle.textContent = open ? "Close" : "Menu";
  };

  toggle.hidden = false;
  toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", () => setOpen(false));
  document.addEventListener("click", event => {
    if (!header.contains(event.target)) setOpen(false);
  });
  header.addEventListener("focusout", event => {
    if (!header.contains(event.relatedTarget)) setOpen(false);
  });
  header.addEventListener("keydown", event => {
    if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
      setOpen(false);
      toggle.focus();
    }
  });

  // Build the checklist from the actual slots so filling one removes its entry.
  const slots = [...document.querySelectorAll(".content-placeholder[id]")];
  if (slots.length) {
    const guide = document.createElement("details");
    guide.className = "wrap fill-guide";
    const summary = document.createElement("summary");
    summary.textContent = "To add on this page (" + slots.length + ")";
    guide.append(summary);
    const list = document.createElement("ul");
    for (const slot of slots) {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = "#" + slot.id;
      link.textContent = slot.querySelector("h2, h3").textContent;
      item.append(link);
      list.append(item);
    }
    guide.append(list);
    document.querySelector(".footer").prepend(guide);
  }
})();
