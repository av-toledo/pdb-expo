/* ===== PDB Expo — spinning globe, hub: Manila =====
   Uses globe.gl (MIT, js/vendor). Nothing heavy downloads until the visitor is
   getting close to the section, and it pauses whenever it is off screen. */
(function () {
  var stage = document.getElementById('globe');
  if (!stage) return;
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var touch = window.matchMedia('(pointer: coarse)').matches;

  var HUB = { lat: 14.5995, lng: 120.9842, name: 'MANILA' };
  var CITIES = [
    [34.05, -118.24], [40.71, -74.01], [45.50, -73.57], [19.43, -99.13], // N. America
    [-23.56, -46.64],                                                    // S. America
    [51.51, -0.13], [52.52, 13.41], [48.86, 2.35], [52.37, 4.90],        // Europe
    [25.20, 55.27], [-26.20, 28.05],                                     // Middle East, Africa
    [25.03, 121.57], [35.68, 139.65], [37.57, 126.98], [39.90, 116.41],  // East Asia
    [22.32, 114.17], [1.35, 103.82], [13.76, 100.50], [3.14, 101.69],    // SE Asia
    [-33.87, 151.21], [-36.85, 174.76]                                   // Oceania
  ].map(function (c) { return { lat: c[0], lng: c[1] }; });

  function pick() { return CITIES[Math.floor(Math.random() * CITIES.length)]; }
  function arc(a, b) { return { startLat: a.lat, startLng: a.lng, endLat: b.lat, endLng: b.lng }; }
  // most routes fly into Manila, a few link other cities
  function routes() {
    var pool = CITIES.slice().sort(function () { return Math.random() - 0.5; });
    var out = pool.slice(0, 7).map(function (c) { return arc(c, HUB); });
    while (out.length < 9) { var a = pick(), b = pick(); if (a !== b) out.push(arc(a, b)); }
    return out;
  }

  var LANG = document.documentElement.lang;
  var BASE = LANG === 'en' ? '' : '../';   // translated pages sit one folder down
  var START = { lat: 14, lng: still ? HUB.lng : HUB.lng + 14, altitude: 1.95 };
  var world = null, timer = null, visible = false;

  function build() {
    world = new window.Globe(stage, { animateIn: false })
      .width(stage.clientWidth).height(stage.clientHeight)
      .backgroundColor('rgba(0,0,0,0)')
      .globeImageUrl(BASE + 'assets/globe/earth.webp?v=1')
      .bumpImageUrl(BASE + 'assets/globe/earth-bump.jpg?v=1')
      .showAtmosphere(true).atmosphereColor('#4fc3ff').atmosphereAltitude(0.26)
      .pointsData(CITIES.concat(HUB))
      .pointColor(function (d) { return d === HUB ? '#ffffff' : '#ff4356'; })
      .pointAltitude(0.015)
      .pointRadius(function (d) { return d === HUB ? 1.0 : 0.42; })
      .htmlElementsData([HUB]).htmlAltitude(0.015)
      .htmlElement(function () {
        var el = document.createElement('div');
        el.className = 'hub-pin';
        el.innerHTML = '<i></i><i></i><i></i><b>' + ({ 'zh-Hans': '马尼拉', 'zh-Hant': '馬尼拉', ja: 'マニラ' }[LANG] || HUB.name) + '</b>';
        return el;
      })
      // fade the marker out when Manila turns to the far side
      .htmlElementVisibilityModifier(function (el, on) { el.classList.toggle('off', !on); })
      .arcsData(routes())
      .arcColor(function () { return ['rgba(255,255,255,0.05)', 'rgba(255,255,255,0.95)', 'rgba(255,90,110,0.9)']; })
      .arcDashLength(0.4).arcDashGap(0.6).arcDashAnimateTime(still ? 0 : 2400).arcStroke(0.45)
      .pointOfView(START, 0);

    world.renderer().setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    var c = world.controls();
    c.enableZoom = false; c.enablePan = false;   // the wheel and pinch keep scrolling the page
    c.enableDamping = true; c.dampingFactor = 0.06;   // glides to a stop after a flick
    c.rotateSpeed = touch ? 0.9 : 0.6;
    c.autoRotate = !still; c.autoRotateSpeed = 0.55;
    // touch: sideways swipes turn the globe, up/down swipes still scroll the page
    c.domElement.style.touchAction = 'pan-y';

    var idle = null;
    c.addEventListener('start', function () {
      clearTimeout(idle);
      c.autoRotate = false;
      stage.classList.add('grabbing');
      stage.parentElement.classList.add('used');     // hides the hint
    });
    c.addEventListener('end', function () {
      stage.classList.remove('grabbing');
      clearTimeout(idle);
      if (!still) idle = setTimeout(function () { c.autoRotate = true; }, 2500);
    });
    if ('ResizeObserver' in window) {
      new ResizeObserver(function () {
        world.width(stage.clientWidth).height(stage.clientHeight);
      }).observe(stage);
    }
    stage.classList.add('ready');
    run(visible);
  }

  function run(on) {
    visible = on;
    if (!world) return;
    if (on) { world.pointOfView(START, 0); world.resumeAnimation(); }   // always open on Manila
    else world.pauseAnimation();
    clearInterval(timer);
    if (on && !still) timer = setInterval(function () { world.arcsData(routes()); }, 4800);
  }

  function load() {
    var s = document.createElement('script');
    s.src = BASE + 'js/vendor/globe.gl.min.js?v=1';
    s.onload = function () { try { build(); } catch (e) { fail(); } };
    s.onerror = fail;
    document.head.appendChild(s);
  }
  // no WebGL or blocked script: drop the globe, keep the text
  function fail() { stage.closest('.globe-sec').classList.add('no-globe'); }

  if (!('IntersectionObserver' in window)) { load(); visible = true; return; }
  var near = new IntersectionObserver(function (e) {
    if (e.some(function (x) { return x.isIntersecting; })) { near.disconnect(); load(); }
  }, { rootMargin: '700px 0px' });
  near.observe(stage);
  new IntersectionObserver(function (e) { run(e[e.length - 1].isIntersecting); }).observe(stage);
})();
