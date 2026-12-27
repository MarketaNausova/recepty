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

const wakeToggle = document.querySelector("#nezhasinat");
if (wakeToggle && "wakeLock" in navigator) {
  wakeToggle.closest("label").hidden = false;
  let lock = null;

  const acquire = async () => {
    try {
      lock = await navigator.wakeLock.request("screen");
      lock.addEventListener("release", () => (lock = null));
    } catch {
      wakeToggle.checked = false;
    }
  };

  wakeToggle.addEventListener("change", () => (wakeToggle.checked ? acquire() : lock?.release()));

  // the browser drops the lock whenever the page is hidden (tab switch, screen off)
  document.addEventListener("visibilitychange", () => {
    if (wakeToggle.checked && !lock && document.visibilityState === "visible") acquire();
  });
}
