(() => {
  const boxes = [...document.querySelectorAll(".suroviny input[type=checkbox]")];
  if (!boxes.length) return;
  const key = "recepty:" + location.pathname;
  // index keeps duplicate ingredients (same text in two groups) apart
  const id = (box, i) => i + "|" + box.nextElementSibling.textContent.trim();

  let saved = [];
  try {
    saved = JSON.parse(localStorage.getItem(key)) || [];
  } catch {}

  const save = () => {
    const checked = boxes.flatMap((b, i) => (b.checked ? [id(b, i)] : []));
    try {
      if (checked.length) localStorage.setItem(key, JSON.stringify(checked));
      else localStorage.removeItem(key);
    } catch {}
  };

  boxes.forEach((b, i) => {
    b.checked = saved.includes(id(b, i));
    b.addEventListener("change", save);
  });

  document.querySelector(".suroviny .reset")?.addEventListener("click", () => {
    boxes.forEach((b) => (b.checked = false));
    save();
  });
})();
