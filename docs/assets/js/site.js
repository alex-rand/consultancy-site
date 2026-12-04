// Small behaviours for the site. No outside scripts are loaded.
// 1. The menu button on phones.  2. The tick-box filter on the Projects page.
// 3. The contact form, which is not connected yet and says so.

document.documentElement.classList.add("js");

// 1. Menu button (only visible on narrow screens)
const toggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".site-nav");
if (toggle && nav) {
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(open));
  });
}

// 2. Projects filter: ticking one or more focus areas hides the other projects.
const filter = document.querySelector("[data-filter]");
if (filter) {
  const boxes = [...filter.querySelectorAll("input[type=checkbox]")];
  const cards = [...document.querySelectorAll("[data-area]")];
  const count = document.querySelector("[data-count]");
  const update = () => {
    const wanted = boxes.filter((b) => b.checked).map((b) => b.value);
    let shown = 0;
    for (const card of cards) {
      const match = wanted.length === 0 || wanted.includes(card.dataset.area);
      card.hidden = !match;
      if (match) shown += 1;
    }
    if (count) {
      count.textContent =
        shown === 0
          ? "No projects match those focus areas. Untick a box to see more."
          : `Showing ${shown} of ${cards.length} projects.`;
    }
  };
  boxes.forEach((b) => b.addEventListener("change", update));
  update();
}

// 3. Contact form: nothing is sent anywhere. Tell the visitor plainly.
const form = document.querySelector("[data-contact-form]");
if (form) {
  const result = document.querySelector("[data-form-result]");
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (result) {
      result.hidden = false;
      result.focus();
    }
  });
}
