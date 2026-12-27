for (const name of ["suroviny", "postup"]) {
  const section = document.querySelector("section." + name);
  const boxes = section ? [...section.querySelectorAll("input[type=checkbox]")] : [];
  if (!boxes.length) continue;
  const key = "recepty:" + name + ":" + location.pathname;
  // index keeps duplicate items (same text in two groups) apart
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

  section.querySelector(".reset")?.addEventListener("click", () => {
    boxes.forEach((b) => (b.checked = false));
    save();
  });
}
