(() => {
  if (!("IntersectionObserver" in window) ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    return;
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(({ isIntersecting, target }) => {
      if (!isIntersecting) return;
      target.classList.remove("pending");
      target.classList.add("visible");
      observer.unobserve(target);
    });
  }, { threshold: 0.08 });

  for (const section of document.querySelectorAll("[data-reveal]")) {
    if (section.getBoundingClientRect().top < window.innerHeight) continue;
    section.classList.add("pending");
    observer.observe(section);
  }
})();
