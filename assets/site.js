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
})();
