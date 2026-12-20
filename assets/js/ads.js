/* Word Solver — ad loader. Imad ads order 20 Dec 2026: exactly ONE Native
   banner per page, near the tool/result. No leader/box banners, no
   Smartlink, no popunder, no social bar. Native key preserved from the
   site's registered Adsterra placement 32774504 (website 6268044). */
window.ADS_CONFIG = {
  slots: {
    "native": "<script async fetchpriority=\"high\" data-cfasync=\"false\" src=\"https://bauval.org/21/8618d4f7c1b49350ec117c579630de78/invoke.js\"></script><div id=\"container-8618d4f7c1b49350ec117c579630de78\"></div>"
  },
  smartlink: ""
};
/* Kept for extras.js compatibility; Smartlink removed 20 Dec 2026, always inert. */
window.noteGenuineDownload = function () { return false; };

(function () {
  function run() {
    /* Remove any legacy non-Native slot; keep only the first Native. */
    var natives = [];
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (el) {
      if (el.getAttribute("data-slot") === "native") natives.push(el);
      else el.remove();
    });
    natives.slice(1).forEach(function (el) { el.remove(); });
    var slot = natives[0];
    if (!slot) {
      slot = document.createElement("div");
      slot.className = "ad-slot"; slot.setAttribute("data-slot", "native");
      var tool = document.querySelector(".tool-shell,.tool,[data-results]");
      var main = document.querySelector("main");
      if (tool) tool.insertAdjacentElement("afterend", slot);
      else if (main) main.appendChild(slot);
      else return;
    }
    if (getComputedStyle(slot).display === "none") { slot.remove(); return; }
    var label = document.createElement("div");
    label.className = "ad-label"; label.textContent = "Advertisement";
    var body = document.createElement("div");
    body.className = "ad-body"; body.innerHTML = window.ADS_CONFIG.slots["native"];
    slot.appendChild(label); slot.appendChild(body);
    var tries = 0;
    var t = setInterval(function () {
      var c = slot.querySelector("[id^='container-']");
      var filled = (c && c.childElementCount > 0 && c.offsetHeight > 0) ||
        Array.prototype.some.call(slot.querySelectorAll("iframe"), function (f) { return f.offsetHeight > 0; });
      if (filled) { slot.classList.add("filled"); clearInterval(t); }
      else if (++tries >= 40) { clearInterval(t); slot.remove(); } /* 20s */
    }, 500);
    Array.prototype.slice.call(body.querySelectorAll("script")).forEach(function (old) {
      var s = document.createElement("script");
      for (var i = 0; i < old.attributes.length; i++)
        s.setAttribute(old.attributes[i].name, old.attributes[i].value);
      if (old.textContent) s.textContent = old.textContent;
      old.replaceWith(s);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run);
  else run();
})();
