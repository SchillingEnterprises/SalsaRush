/** Accessible, dependency-free mobile navigation. */
document.addEventListener("DOMContentLoaded", () => {
  const button = document.querySelector(".menu-toggle");
  const navigation = document.querySelector("#primary-nav");
  if (!button || !navigation) return;

  const closeNavigation = ({ restoreFocus = false } = {}) => {
    button.setAttribute("aria-expanded", "false");
    navigation.classList.remove("is-open");
    if (restoreFocus) button.focus();
  };

  button.addEventListener("click", () => {
    const expanded = button.getAttribute("aria-expanded") === "true";
    button.setAttribute("aria-expanded", String(!expanded));
    navigation.classList.toggle("is-open", !expanded);
  });
  // One delegated listener covers current and future navigation links.
  navigation.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest("a")) {
      closeNavigation();
    }
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && navigation.classList.contains("is-open")) {
      closeNavigation({ restoreFocus: true });
    }
  });
});
