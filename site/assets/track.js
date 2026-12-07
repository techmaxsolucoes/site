/* Event tracking for Umami.
   - Skips local/preview hosts so nothing is recorded during development.
   - Injects the tracker as a first-party request (/umami/script.js, proxied by Caddy).
   - Emits funnel events: page view → section seen → guide opened → WhatsApp click. */
(function () {
  var host = location.hostname;
  if (!host || host === 'localhost' || host === '127.0.0.1' || location.protocol === 'file:') return;

  var idMeta = document.querySelector('meta[name="umami-website-id"]');
  var srcMeta = document.querySelector('meta[name="umami-src"]');
  var id = idMeta ? idMeta.content.trim() : '';
  if (!id || id.indexOf('__') === 0) return;

  var script = document.createElement('script');
  script.defer = true;
  script.src = (srcMeta && srcMeta.content) || '/umami/script.js';
  script.setAttribute('data-website-id', id);
  script.setAttribute('data-do-not-track', 'false');
  document.head.appendChild(script);

  function ready(cb, tries) {
    tries = tries || 0;
    if (window.umami && typeof window.umami.track === 'function') return cb();
    if (tries > 40) return; // ~6s
    setTimeout(function () { ready(cb, tries + 1); }, 150);
  }

  function track(name, data) {
    try { window.umami.track(name, data); } catch (e) { /* never break the page */ }
  }

  ready(function () {
    // 1. WhatsApp clicks — the conversion event.
    document.querySelectorAll('a[href*="wa.me"]').forEach(function (a) {
      a.addEventListener('click', function () {
        var placement = a.getAttribute('data-track') || 'unknown';
        track('whatsapp', { placement: placement, page: location.pathname });
      });
    });

    // 2. Sections seen — tells you where people stop reading.
    var seen = {};
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          var id = entry.target.id;
          if (!entry.isIntersecting || !id || seen[id]) return;
          seen[id] = true;
          track('section', { id: id, page: location.pathname });
          io.unobserve(entry.target);
        });
      }, { threshold: 0.5 });
      document.querySelectorAll('section[id]').forEach(function (s) { io.observe(s); });
    }

    // 3. Scroll depth on any page.
    var deep = false;
    window.addEventListener('scroll', function () {
      if (deep) return;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      if (max <= 0) return;
      if (window.scrollY / max >= 0.75) {
        deep = true;
        track('scroll', { depth: 75, page: location.pathname });
      }
    }, { passive: true });

    // 4. Outbound clicks — which channel is the real exit.
    document.querySelectorAll('a[href^="http"]').forEach(function (a) {
      if (a.hostname === location.hostname) return;
      a.addEventListener('click', function () {
        var dest = a.hostname.replace(/^www\./, '');
        var known = {
          'discuss.frappe.io': 'forum',
          'www.linkedin.com': 'linkedin',
          'linkedin.com': 'linkedin',
          'github.com': 'github',
        }[dest] || dest;
        track('outbound', { to: known, page: location.pathname });
      });
    });

    // 5. FAQ opens — which question is the real objection.
    document.querySelectorAll('details').forEach(function (d) {
      d.addEventListener('toggle', function () {
        if (!d.open) return;
        var q = d.querySelector('summary');
        track('faq', { question: (q ? q.textContent : '').trim().slice(0, 80), page: location.pathname });
      });
    });

    // 6. Guide entry from the landing page.
    document.querySelectorAll('a[href$="/erpnext-nf-e/"], a[href$="/reforma-tributaria-erpnext/"], a[href$="/consultor-erpnext/"]').forEach(function (a) {
      a.addEventListener('click', function () {
        track('guide_open', { guide: a.getAttribute('href'), page: location.pathname });
      });
    });
  });
})();
