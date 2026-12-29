// ===== PDB Expo — nav interactions =====
(function () {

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
    cd.classList.add('on');   // shown only once this script runs, so it never sits there blank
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

  // Country lists (the championship waitlist): every country, named in the page's language.
  // The email says the English name, so the organizer can read every entry.
  document.querySelectorAll('select[data-countries]').forEach(function (sel) {
    if (!window.Intl || !Intl.DisplayNames) {   // very old browsers: let the visitor type it
      var box = document.createElement('input');
      box.type = 'text'; box.id = sel.id; box.required = true; box.autocomplete = 'country-name';
      sel.replaceWith(box);
      return;
    }
    var lang = document.documentElement.lang || 'en';
    var local = new Intl.DisplayNames([lang], { type: 'region' }), en = new Intl.DisplayNames(['en'], { type: 'region' });
    ('AD AE AF AG AI AL AM AO AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BW BY BZ ' +
     'CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR ' +
     'GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GT GU GW GY HK HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP ' +
     'KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS ' +
     'MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS ' +
     'RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TG TH TJ TK TL TM TN TO TR TT TV TW TZ ' +
     'UA UG US UY UZ VA VC VE VG VI VN VU WF WS XK YE YT ZA ZM ZW').split(' ')
      .map(function (c) { return [local.of(c), en.of(c)]; })
      .sort(function (a, b) { return a[0].localeCompare(b[0], lang); })
      .forEach(function (n) { sel.add(new Option(n[0], n[1])); });
  });

  // While the Championship page is being reworked, pdbexpo.com hides it; the GitHub preview
  // still shows it. css/styles.css hides its menu and footer link (html.live, set in each
  // page's head); any other link to it opens the contact form on "Championship Updates".
  if (document.documentElement.classList.contains('live')) {
    document.querySelectorAll('a[href^="championships.html"]').forEach(function (a) {
      if (a.closest('.nav-links, .foot-links')) return;   // those stay as they are, hidden by the css
      a.href = 'contact.html?topic=championship#sponsor-inquiry';
    });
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
        if (el.type === 'radio') {           // one line per group: its question and the chosen answer
          if (!el.checked) return;
          label = el.closest('fieldset').querySelector('legend');
        }
        if (el.value.trim()) lines.push((label ? label.textContent.trim() : el.id) + ': ' + el.value.trim());
      });
      var note = f.querySelector('.form-note');
      if (note) { note.hidden = false; note.scrollIntoView({ block: 'nearest' }); }
      location.href = 'mailto:admin@pdbexpo.com?subject=' + encodeURIComponent(f.dataset.mail) +
        '&body=' + encodeURIComponent(lines.join('\r\n'));
    });
  });
})();
