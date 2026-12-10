/* Word Solver — ad loader (fleet pattern).
   Adsterra website 6268044 (registered 10 Dec 2026, Approved) — the site's
   own invoke keys are pasted into ADS_CONFIG below exactly like sibling sites.
   page-top = 728x90 banner · page-bottom = 300x250 banner + Native banner ·
   results-after + page-mid = in-content 300x250 (sharing the site's one
   300x250 placement key, per CHAIN_OWED step 7).
   No popunder, no social bar — ever. Empty slots remove themselves. */
window.ADS_CONFIG = {
  slots: {
    "page-top": "<script>atOptions={'key':'48280d632a2f26c0193c0c3d90f68330','format':'iframe','height':90,'width':728,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/48280d632a2f26c0193c0c3d90f68330/invoke.js\"></script>",
    "page-bottom": "<script>atOptions={'key':'dba8680efc7e1675406824cea65133b6','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/dba8680efc7e1675406824cea65133b6/invoke.js\"></script><script async fetchpriority=\"high\" data-cfasync=\"false\" src=\"https://bauval.org/21/8618d4f7c1b49350ec117c579630de78/invoke.js\"></script><div id=\"container-8618d4f7c1b49350ec117c579630de78\"></div>",
    "results-after": "<script>atOptions={'key':'dba8680efc7e1675406824cea65133b6','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/dba8680efc7e1675406824cea65133b6/invoke.js\"></script>",
    "page-mid": "<script>atOptions={'key':'dba8680efc7e1675406824cea65133b6','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/dba8680efc7e1675406824cea65133b6/invoke.js\"></script>"
  },
  /* Smartlink (placement 32774507) — rendered in the footer as the labelled
     "Sponsored" link (see build.py foot()) and used by the genuine-download
     hook below. */
  smartlink: "https://araplhn.org/4/98104d3697a93da58edca17336293a6f"
};
/* Genuine-download Smartlink hook (the ScholarPath pattern): when a visitor
   clicks a REAL download on this site — the My Lists .txt export — the
   Smartlink opens ONCE per session in a new tab. The download itself is
   never blocked, delayed, replaced or faked, and this function never
   throws. It is INERT while ADS_CONFIG.smartlink above is empty: pasting
   the site's real Smartlink URL into that one constant is the only step
   that activates it (see CHAIN_OWED.md step 7). */
window.noteGenuineDownload = function () {
  try {
    var url = (window.ADS_CONFIG || {}).smartlink;
    if (!url) return false;
    if (window.sessionStorage.getItem("ws-smartlink-shown")) return false;
    window.sessionStorage.setItem("ws-smartlink-shown", "1");
    window.open(url, "_blank", "noopener");
    return true;
  } catch (e) { return false; }
};
(function () {
  var cfg = window.ADS_CONFIG || { slots: {} };
  function fill(slot) {
    var code = cfg.slots[slot.getAttribute("data-slot")];
    if (!code) return false;
    var label = document.createElement("div");
    label.className = "ad-label";
    label.textContent = "Advertisement";
    slot.appendChild(label);
    var box = document.createElement("div");
    box.innerHTML = code;
    slot.appendChild(box);
    /* Adsterra codes are script tags — re-run them so they execute */
    box.querySelectorAll("script").forEach(function (old) {
      var s = document.createElement("script");
      for (var i = 0; i < old.attributes.length; i++) {
        s.setAttribute(old.attributes[i].name, old.attributes[i].value);
      }
      s.textContent = old.textContent;
      old.replaceWith(s);
    });
    slot.classList.add("filled");
    return true;
  }
  function run() {
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (slot) {
      if (!fill(slot)) {
        /* No code yet: remove the empty slot so no blank box ever shows */
        setTimeout(function () { slot.remove(); }, 4500);
      }
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else { run(); }
})();
