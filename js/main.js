// ===== PDB Expo — nav interactions =====
(function () {
  // The old GitHub address forwards to the real one.
  if (location.hostname === 'av-toledo.github.io') {
    location.replace('https://pdbexpo.com' + location.pathname.replace(/^\/pdb-expo/, '') + location.search + location.hash);
    return;
  }

  var hamburger = document.getElementById('hamburger');
  var navLinks  = document.getElementById('navLinks');

  if (hamburger && navLinks) {
    hamburger.addEventListener('click', function () {
      var open = navLinks.classList.toggle('open');
      hamburger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // On mobile, tapping a dropdown parent expands it instead of navigating.
  var menus = document.querySelectorAll('.has-menu > .navlink');
  menus.forEach(function (label) {
    label.addEventListener('click', function (e) {
      if (window.matchMedia('(max-width: 1024px)').matches) {
        e.preventDefault();
        label.parentElement.classList.toggle('open');
      }
    });
  });

  // Close mobile menu after choosing a link.
  navLinks && navLinks.querySelectorAll('a').forEach(function (a) {
    a.addEventListener('click', function () {
      navLinks.classList.remove('open');
      hamburger && hamburger.setAttribute('aria-expanded', 'false');
    });
  });

  // Language menu: close it on an outside click or Escape.
  var lang = document.querySelector('details.lang');
  if (lang) {
    document.addEventListener('click', function (e) { if (!lang.contains(e.target)) lang.open = false; });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') lang.open = false; });
  }

  // Home page countdown. The dates carry Manila's UTC offset, so every visitor
  // sees the same time left. During the event it says so; afterwards it goes away.
  var cd = document.getElementById('countdown');
  if (cd) {
    var start = Date.parse(cd.dataset.start), end = Date.parse(cd.dataset.end), cells = {};
    cd.querySelectorAll('[data-u]').forEach(function (el) { cells[el.dataset.u] = el; });
    var tick = function () {
      var now = Date.now(), left = Math.ceil((start - now) / 1000);
      if (left <= 0) {
        cd.querySelector('.cd-label').hidden = cd.querySelector('.cd-units').hidden = true;
        cd.querySelector('.cd-live').hidden = false;
        cd.hidden = now >= end;
        if (!cd.hidden) setTimeout(tick, 60000);
        return;
      }
      var v = { d: Math.floor(left / 86400), h: Math.floor(left / 3600) % 24, m: Math.floor(left / 60) % 60, s: left % 60 };
      Object.keys(v).forEach(function (k) {
        var t = k !== 'd' && v[k] < 10 ? '0' + v[k] : String(v[k]);
        if (cells[k].textContent !== t) cells[k].textContent = t;
      });
      setTimeout(tick, (start - now) % 1000 || 1000);   // wake as the next second begins
    };
    tick();
  }

  // contact.html?topic=championship picks that subject in the form
  var topic = new URLSearchParams(location.search).get('topic');
  var subj = topic && document.querySelector('#c-subj option[value="' + topic + '"]');
  if (subj) subj.selected = true;

  // Forms: there is no server behind them, so they open the visitor's own email app
  // with everything filled in, addressed to the organizer.
  document.querySelectorAll('form[data-mail]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!f.reportValidity()) return;
      var lines = [];
      f.querySelectorAll('input, select, textarea').forEach(function (el) {
        var label = f.querySelector('label[for="' + el.id + '"]');
        if (el.value.trim()) lines.push((label ? label.textContent.trim() : el.id) + ': ' + el.value.trim());
      });
      var note = f.querySelector('.form-note');
      if (note) { note.hidden = false; note.scrollIntoView({ block: 'nearest' }); }
      location.href = 'mailto:admin@pdbexpo.com?subject=' + encodeURIComponent(f.dataset.mail) +
        '&body=' + encodeURIComponent(lines.join('\r\n'));
    });
  });
})();
