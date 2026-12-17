"use strict";
const el = id => document.getElementById(id);
const entries = [...document.querySelectorAll(".episode")];
const audio = el("audio");
el("filters").hidden = false;
function filter() {
  const words = el("query").value.toLocaleLowerCase().trim().split(/\s+/);
  const year = el("year").value;
  let count = 0;
  for (const item of entries) {
    const searchable = item.textContent.toLocaleLowerCase();
    item.hidden = Boolean(year && item.dataset.year !== year) || !words.every(word => searchable.includes(word));
    if (!item.hidden) count++;
  }
  el("results").textContent = count + (count === 1 ? " episode" : " episodes");
  el("empty").hidden = count !== 0;
}
el("query").addEventListener("input", filter);
el("year").addEventListener("change", filter);
el("clear").addEventListener("click", () => {
  el("query").value = el("year").value = "";
  filter();
  el("query").focus();
});
audio.addEventListener("error", () => { el("audio-error").hidden = false; });
el("episodes").addEventListener("click", event => {
  const link = event.target.closest(".listen");
  if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  el("audio-error").hidden = true;
  audio.src = link.href;
  el("media-link").href = link.href;
  el("now-playing").textContent = "Episode " + link.dataset.episode + " · " + link.dataset.title;
  audio.focus();
  audio.play().catch(() => { el("audio-error").hidden = false; });
});
