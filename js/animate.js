/* ===== PDB Expo — scroll & entrance animations =====
   No libraries. Content is only hidden while <html> has class "js" (set by a tiny
   inline script in each page's head, which removes it again if this file fails to
   load), so the pages stay readable without JavaScript. Styles: "Motion" in styles.css. */
(function () {
  var root = document.documentElement;
  window.__pdbAnim = true;
  if (!('IntersectionObserver' in window) ||
      window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    root.classList.remove('js');
    return;
  }
  var $$ = function (sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); };

  /* ---- Home headline: letters roll in one after another ---- */
  var title = document.querySelector('.h2-title');
  var phone = window.matchMedia('(max-width: 760px)').matches;   // a little quicker there
  if (title) {
    title.setAttribute('aria-label', title.textContent.replace(/\s+/g, ' ').trim());
    var n = 0;
    $$('.h2-title > span').forEach(function (line) {
      line.setAttribute('aria-hidden', 'true');
      splitLetters(line);
    });
    title.classList.add('lettered');
  }
  function splitLetters(node) {
    Array.prototype.slice.call(node.childNodes).forEach(function (c) {
      if (c.nodeType === 1) { splitLetters(c); return; }
      if (c.nodeType !== 3) return;
      var frag = document.createDocumentFragment();
      c.textContent.split(/(\s+)/).forEach(function (word) {
        if (!word) return;
        if (/^\s+$/.test(word)) { frag.appendChild(document.createTextNode(' ')); return; }
        var w = document.createElement('span'); w.className = 'w';
        word.split('').forEach(function (ch) {
          var s = document.createElement('span');
          s.className = 'ch'; s.textContent = ch;
          s.style.setProperty('--d', (phone ? 0.12 + 0.025 * n++ : 0.2 + 0.038 * n++).toFixed(3) + 's');
          w.appendChild(s);
        });
        frag.appendChild(w);
      });
      node.replaceChild(frag, c);
    });
  }

  /* ---- Closing band: the slogan lands word by word ---- */
  var slogan = document.querySelector('.growband h2');
  if (slogan) {
    slogan.innerHTML = slogan.innerHTML
      .replace(/(Connect\.|Learn\.|Compete\.)/g, '<span class="gw">$1</span>');
    slogan.querySelector('.accent').classList.add('gw');
  }

  /* ---- What reveals on scroll ---- */
  var wide = window.matchMedia('(min-width: 861px)').matches;
  function tag(sel, kind) {
    $$(sel).forEach(function (el) {
      if (el.closest('[data-r]') || el.querySelector('[data-r]')) return;
      el.setAttribute('data-r', kind);
    });
  }
  // phones and tablets: the four highlights slide in from alternating sides
  if (!wide) $$('.feat-row .feat').forEach(function (el, i) {
    el.setAttribute('data-r', i % 2 ? 'edge-right' : 'edge-left');
  });
  // cards arrive one after another
  tag('.feat-row .feat, .card3, .eventbar .ev, .ev-cta, .tiers > *, .champ-cards > *, .div-grid > *, .podium > *, ' +
      '.showcase-grid > *, .icon-row > *, .vm-grid > *, .dir-grid > *, .faq > *, .track, ' +
      '.contact-item', 'card');
  tag('.growband .gw', 'word');
  // photos slide in from the side they sit on
  $$('.split > .media').forEach(function (m) {
    m.setAttribute('data-r', !wide ? 'up' : (m.previousElementSibling ? 'right' : 'left'));
  });
  // headings sharpen into focus, text follows
  tag('.section-title, .split h2, .cta-inner h2, .globe-copy h2, .pillar-h', 'blur');
  tag('.section-sub, .split > div:not(.media) > *, .cta-inner p, .cta-inner > .btn, ' +
      '.cta-final > *, .fineprint, .floorplan, .trophy, .section > .container > .hero-cta, ' +
      '.globe-copy > *, .globe-stage', 'up');

  function reveal(el, delay) {
    if (el.classList.contains('in')) return;
    io.unobserve(el);
    el.style.setProperty('--d', (delay || 0).toFixed(2) + 's');
    el.classList.add('in');
  }
  // once finished, hand the element back so its own hover effects work untouched
  document.addEventListener('animationend', function (e) {
    var el = e.target;
    if (el.classList && el.classList.contains('in') && el.hasAttribute('data-r')) {
      el.removeAttribute('data-r');
      el.classList.remove('in');
      el.classList.add('seen');
      el.style.removeProperty('--d');
    }
  });

  // on the home page, whatever already shows below the hero waits for the headline
  var opening = !!title && window.scrollY < 40;
  var nextEdge = 0;   // earliest time the next sliding highlight may start
  var io = new IntersectionObserver(function (entries) {
    var order = new Map(), wait = opening ? (phone ? 1.4 : 2.2) : 0;
    opening = false;
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var p = en.target.parentElement, i = order.get(p) || 0;
      order.set(p, i + 1);
      var kind = en.target.getAttribute('data-r');
      if (/^edge/.test(kind)) {   // strictly one after another, however fast the scroll
        var now = performance.now() / 1000, start = Math.max(now + wait, nextEdge);
        nextEdge = start + 0.55;
        reveal(en.target, start - now);
        return;
      }
      var gap = kind === 'word' ? 0.22 : wait ? 0.18 : 0.1;
      reveal(en.target, wait + Math.min(i, 7) * gap);
    });
  }, { rootMargin: wide ? '0px 0px -3% 0px' : '0px 0px -10% 0px', threshold: 0.08 });
  $$('[data-r]').forEach(function (el) { io.observe(el); });

  // never leave anything hidden: keyboard focus and the very end of the page
  document.addEventListener('focusin', function (e) {
    var el = e.target.closest && e.target.closest('[data-r]');
    if (el) reveal(el, 0);
  });

  /* ---- Scroll-linked depth: hero photos drift slower than the page ---- */
  var hero = document.querySelector('.hero2, .page-hero');
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var y = Math.max(0, window.scrollY);
      if (hero && wide && y < hero.offsetHeight + 120) hero.style.setProperty('--sy', y + 'px');
      if (window.innerHeight + y >= root.scrollHeight - 4) {
        $$('[data-r]:not(.in)').forEach(function (el) {
          if (el.getBoundingClientRect().bottom > 0) reveal(el, 0);
        });
      }
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
})();
