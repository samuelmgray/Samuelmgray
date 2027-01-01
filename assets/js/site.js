/* Shared site behaviour for samuelmgray.com.
   Age confirmation, analytics, sticky buy button, promotions, and social-link fallbacks.
   Failures here must never block navigation, age confirmation, or signup. */
(function () {
  var AGE_KEY = "smgAgeOk";
  var UTM_KEY = "smgUtm";

  function cfg() {
    return window.SMG || {};
  }

  function days() {
    var n = Number(cfg().ageGateDays || 30);
    return n > 0 ? n : 30;
  }

  function readAge() {
    try {
      var raw = localStorage.getItem(AGE_KEY);
      if (!raw) return false;
      var data = JSON.parse(raw);
      return data && data.until && Date.now() < data.until;
    } catch (err) {
      try { return sessionStorage.getItem("ageVerified") === "true"; } catch (e2) { return false; }
    }
  }

  function writeAge() {
    var until = Date.now() + days() * 24 * 60 * 60 * 1000;
    try {
      localStorage.setItem(AGE_KEY, JSON.stringify({ until: until }));
    } catch (err) {
      try { sessionStorage.setItem("ageVerified", "true"); } catch (e2) {}
    }
  }

  function track(name, data) {
    try {
      window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
      window.va("event", { name: name, data: data || {} });
    } catch (err) {}
  }

  function captureUtm() {
    try {
      var params = new URLSearchParams(location.search);
      var keys = ["utm_source", "utm_medium", "utm_campaign", "utm_content"];
      var found = {};
      var any = false;
      keys.forEach(function (k) {
        var v = (params.get(k) || "").toLowerCase().trim();
        if (v) { found[k] = v.slice(0, 80); any = true; }
      });
      if (any) sessionStorage.setItem(UTM_KEY, JSON.stringify(found));
    } catch (err) {}
  }

  function utm() {
    try { return JSON.parse(sessionStorage.getItem(UTM_KEY) || "{}") || {}; }
    catch (err) { return {}; }
  }

  function source() {
    return utm().utm_source || "";
  }

  function hideGate(gate) {
    if (!gate) return;
    gate.classList.add("hidden");
    gate.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
  }

  function showGate(gate) {
    if (!gate) return;
    gate.classList.remove("hidden");
    gate.removeAttribute("aria-hidden");
    document.body.style.overflow = "hidden";
    var dest = document.getElementById("ageGateDest");
    if (dest) {
      var title = (document.body.getAttribute("data-destination") || document.title || "").split("—")[0].trim();
      dest.textContent = title ? "You are opening: " + title : "";
    }
    var enter = gate.querySelector(".btn-enter");
    if (enter) enter.focus();
    track("age_gate_view", { path: location.pathname, source: source() });
  }

  function trapFocus(gate, event) {
    if (!gate || gate.classList.contains("hidden") || event.key !== "Tab") return;
    var nodes = gate.querySelectorAll("button, a[href]");
    if (!nodes.length) return;
    var first = nodes[0];
    var last = nodes[nodes.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  window.enterSite = function () {
    writeAge();
    hideGate(document.getElementById("ageGate"));
    track("age_gate_enter", { path: location.pathname, source: source() });
    var main = document.querySelector("main, .hero, h1");
    if (main && main.focus) {
      if (!main.hasAttribute("tabindex")) main.setAttribute("tabindex", "-1");
      try { main.focus(); } catch (err) {}
    }
  };

  window.leaveSite = function () {
    window.location.href = "https://www.google.com";
  };

  window.toggleMenu = window.toggleMenu || function () {
    var links = document.getElementById("navLinks");
    if (links) links.classList.toggle("open");
  };

  function setupAgeGate() {
    var gate = document.getElementById("ageGate");
    if (!gate) return;
    gate.setAttribute("role", "dialog");
    gate.setAttribute("aria-modal", "true");
    gate.setAttribute("aria-labelledby", "ageGateTitle");
    if (readAge()) hideGate(gate);
    else showGate(gate);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") return;
      trapFocus(gate, e);
    });
  }

  function setupAmazonTracking() {
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href*='amazon.com']");
      if (!a) return;
      var slug = a.getAttribute("data-book") || document.body.getAttribute("data-book") || "";
      var placement = a.getAttribute("data-placement") || "link";
      track("amazon_click", {
        slug: slug,
        placement: placement,
        source: source(),
        path: location.pathname
      });
    });
  }

  function setupStickyBuy() {
    var bar = document.getElementById("stickyBuy");
    var main = document.getElementById("mainBuy");
    if (!bar || !main) return;
    var footer = document.querySelector("footer");
    var signup = document.querySelector(".signup, #newsletter");
    function update() {
      var mainBox = main.getBoundingClientRect();
      var pastMain = mainBox.bottom < 0;
      var hide = false;
      if (footer && footer.getBoundingClientRect().top < window.innerHeight - 8) hide = true;
      if (signup) {
        var s = signup.getBoundingClientRect();
        if (s.top < window.innerHeight && s.bottom > 0) hide = true;
      }
      var show = pastMain && !hide;
      bar.hidden = !show;
      bar.setAttribute("aria-hidden", show ? "false" : "true");
      document.body.classList.toggle("has-sticky-buy", show);
    }
    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
  }

  function setupPromo() {
    var promo = cfg().promotion;
    var nodes = document.querySelectorAll("[data-promo]");
    if (!nodes.length) return;
    var now = Date.now();
    var active = false;
    if (promo && promo.start && promo.end) {
      var start = Date.parse(promo.start);
      var end = Date.parse(promo.end);
      active = !isNaN(start) && !isNaN(end) && now >= start && now <= end;
    }
    nodes.forEach(function (el) {
      el.hidden = !active;
    });
  }

  function setupLinksFallback() {
    if (!document.body.hasAttribute("data-links-page")) return;
    var params = new URLSearchParams(location.search);
    var book = (params.get("book") || "").trim();
    if (!book) return;
    var known = (cfg().bookSlugs || []).indexOf(book) !== -1;
    if (!known) return;
    params.delete("book");
    var qs = params.toString();
    location.replace("/go/" + book + (qs ? "?" + qs : ""));
  }

  function setupStoryEnd() {
    var end = document.getElementById("storyEnd");
    if (!end || !("IntersectionObserver" in window)) return;
    var seen = false;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting && !seen) {
          seen = true;
          track("free_story_end", {
            slug: document.body.getAttribute("data-book") || "",
            source: source()
          });
        }
      });
    }, { threshold: 0.4 });
    io.observe(end);
  }

  function setupSignup() {
    document.querySelectorAll(".signup").forEach(function (box) {
      box.addEventListener("submit", function () {
        track("newsletter_submit", {
          location: box.getAttribute("data-signup-location") || "",
          source: source()
        });
      }, true);
    });
  }

  captureUtm();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      setupAgeGate();
      setupAmazonTracking();
      setupStickyBuy();
      setupPromo();
      setupLinksFallback();
      setupStoryEnd();
      setupSignup();
    });
  } else {
    setupAgeGate();
    setupAmazonTracking();
    setupStickyBuy();
    setupPromo();
    setupLinksFallback();
    setupStoryEnd();
    setupSignup();
  }
})();
