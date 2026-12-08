/* The room, phase 1.
 *
 * Everything positional in here is read from regions.json, which
 * build_room.py measured off the drawing code itself. If an object
 * moves in art/iso2.py, you re-run that build and this file needs no
 * edit at all - the hit area, the hover ring and the toggle layers all
 * move with it. The only things hard-coded below are words.
 */
(function () {
  'use strict';

  var BASE = 'assets/room/';
  var HINT_KEY = 'room.hinted.v1';

  /* State-dependent copy. Not geometry - geometry comes from the JSON. */
  var COPY = {
    lamp: {
      'true':  ['Floor lamp', 'click to switch it off'],
      'false': ['Floor lamp', 'click to switch it on']
    },
    curtain_r: {
      'open':   ['Curtains', 'click to draw them'],
      'closed': ['Curtains', 'click to open them']
    },
    curtain_l: {
      'open':   ['Curtains', 'click to draw them'],
      'closed': ['Curtains', 'click to open them']
    }
  };

  /* What a screen reader is told when a switch is thrown. */
  var told = {
    lamp: { 'true': 'The floor lamp is on.',
            'false': 'The floor lamp is off.' },
    curtain_r: { open: 'The curtains are open.',
                 closed: 'The curtains are drawn.' },
    curtain_l: { open: 'The curtains are open.',
                 closed: 'The curtains are drawn.' }
  };

  /* What a toggle flips to. */
  var NEXT = {
    lamp: function (v) { return !v; },
    curtain_r: function (v) { return v === 'open' ? 'closed' : 'open'; },
    curtain_l: function (v) { return v === 'open' ? 'closed' : 'open'; }
  };

  var stage = document.getElementById('stage');
  var say = document.getElementById('say');
  var tip = document.getElementById('tip');
  var hello = document.getElementById('hello');
  var data, state, scale = 1, active = null, pinned = null;
  var rings = {}, buttons = {}, layers = {}, fx = {};
  var reduce = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)');

  function store(fn) { try { return fn(); } catch (e) { return null; } }

  /* ------------------------------------------------------------ setup */

  /* regions.js sets this. It is the same bytes as regions.json, shipped
     as a script so the page needs no fetch and so works from a file://
     path and inside a sandbox that blocks XHR. The fetch is kept as the
     fallback for anyone loading the page without that script. */
  if (window.ROOM_DATA) {
    build(window.ROOM_DATA);
  } else {
    fetch(BASE + 'regions.json')
      .then(function (r) { return r.json(); })
      .then(build)
      .catch(function () {
        stage.textContent = 'The room could not be loaded.';
      });
  }

  function build(d) {
    data = d;
    state = Object.assign({}, d.state);

    var room = new Image();
    room.className = 'room';
    room.src = BASE + d.base;
    room.alt = 'An isometric pixel bedroom: a desk with a computer, a ' +
      'bed, a sofa, a bookshelf, plants, and a cat sitting on the rug.';
    room.width = d.canvas.w;
    room.height = d.canvas.h;
    stage.appendChild(room);

    Object.keys(d.layers).forEach(function (name) {
      var L = d.layers[name];
      var img = new Image();
      img.className = 'layer';
      img.src = BASE + L.src;
      img.alt = '';
      img.width = L.w;
      img.height = L.h;
      img.dataset.x = L.x;
      img.dataset.y = L.y;
      layers[name] = img;
      stage.appendChild(img);
    });

    d.objects.forEach(function (o) {
      var ring = new Image();
      ring.className = 'ring';
      ring.src = BASE + o.outline.src;
      ring.alt = '';
      rings[o.id] = ring;
      stage.appendChild(ring);

      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'hit';
      b.dataset.id = o.id;
      b.setAttribute('aria-label', labelFor(o));
      if (!o.action) { b.setAttribute('aria-disabled', 'true'); }
      b.addEventListener('focus', function () { show(o.id, true); });
      b.addEventListener('blur', function () { hide(o.id); });
      /* The keyboard path. A real button already turns Enter and Space
         into a click, so this is the same reaction the mouse gets; the
         heart pops from the top of the object, there being no cursor to
         pop it from. */
      b.addEventListener('click', function () {
        poke(o, o.x + o.w / 2, o.y);
      });
      buttons[o.id] = b;
      stage.appendChild(b);
    });

    stage.appendChild(tip);
    stage.appendChild(hello);

    layout();
    paintLayers();
    firstVisit();

    window.addEventListener('resize', layout);
    stage.addEventListener('pointermove', onMove);
    stage.addEventListener('pointerleave', onLeave);
    stage.addEventListener('click', onClick);
    document.addEventListener('visibilitychange', function () {
      document.body.classList.toggle('still', document.hidden);
    });
  }

  function labelFor(o) {
    var c = COPY[o.id] && COPY[o.id][String(state[o.id])];
    var label = c ? c[0] : o.label;
    var hint = c ? c[1] : o.hint;
    return hint ? label + ': ' + hint : label;
  }

  /* ----------------------------------------------------------- layout */

  function layout() {
    var W = data.canvas.w, H = data.canvas.h;
    var availW = Math.max(240, window.innerWidth - 32);
    var availH = Math.max(240, window.innerHeight - 170);
    var fit = Math.min(availW / W, availH / H);
    /* Whole-number scaling whenever there is room for it, so the pixels
       stay square. Below 1:1 there is no whole number to pick, so the
       page falls back to fitting the width and lets the browser do it. */
    scale = fit >= 1 ? Math.min(2, Math.floor(fit)) : fit;

    stage.style.width = (W * scale) + 'px';
    stage.style.height = (H * scale) + 'px';

    data.objects.forEach(function (o) {
      var ring = rings[o.id];
      ring.style.left = (o.outline.x * scale) + 'px';
      ring.style.top = (o.outline.y * scale) + 'px';
      ring.style.width = ((o.w + 2) * scale) + 'px';
      ring.style.height = ((o.h + 2) * scale) + 'px';

      /* The button sits on the object's box, grown to a 44px tap target
         around its centre when the object is smaller than that. */
      var w = Math.max(44, o.w * scale);
      var h = Math.max(44, o.h * scale);
      var b = buttons[o.id];
      b.style.left = ((o.x + o.w / 2) * scale - w / 2) + 'px';
      b.style.top = ((o.y + o.h / 2) * scale - h / 2) + 'px';
      b.style.width = w + 'px';
      b.style.height = h + 'px';
    });

    Object.keys(layers).forEach(function (name) {
      var img = layers[name];
      img.style.left = (img.dataset.x * scale) + 'px';
      img.style.top = (img.dataset.y * scale) + 'px';
      /* Sized from the JSON, not from naturalWidth: layout() runs
         before the images have finished loading, and a not-yet-loaded
         image measures zero. */
      img.style.width = (data.layers[name].w * scale) + 'px';
      img.style.height = (data.layers[name].h * scale) + 'px';
    });
  }

  /* -------------------------------------------------------- hit tests */

  function hits(o, x, y) {
    var lx = x - o.x, ly = y - o.y;
    if (lx < 0 || ly < 0 || lx >= o.w || ly >= o.h) { return false; }
    var runs = o.rle[ly];
    for (var i = 0; i < runs.length; i += 2) {
      if (lx >= runs[i] && lx < runs[i] + runs[i + 1]) { return true; }
    }
    return false;
  }

  /* Painter's order: the thing drawn last is the thing in front, so the
     search runs backwards and stops at the first object whose own
     pixels are under the pointer. */
  function at(x, y, slack) {
    for (var i = data.objects.length - 1; i >= 0; i--) {
      var o = data.objects[i];
      if (hits(o, x, y)) { return o; }
      if (slack) {
        for (var r = 2; r <= slack; r += 2) {
          if (hits(o, x + r, y) || hits(o, x - r, y) ||
              hits(o, x, y + r) || hits(o, x, y - r)) { return o; }
        }
      }
    }
    return null;
  }

  function roomPoint(e) {
    var r = stage.getBoundingClientRect();
    return [Math.floor((e.clientX - r.left) / scale),
            Math.floor((e.clientY - r.top) / scale)];
  }

  function onMove(e) {
    var p = roomPoint(e);
    var o = at(p[0], p[1], e.pointerType === 'touch' ? 8 : 0);
    stage.classList.toggle('pointing', !!o);
    if (o && active === o.id) { return; }
    if (active) { hide(active); }
    if (o) { show(o.id, false); }
  }

  function onLeave() {
    stage.classList.remove('pointing');
    if (active) { hide(active); }
  }

  function onClick(e) {
    /* Enter or Space on a focused button fires a click with no pointer
       behind it, which bubbles up to here. That one is the button's own
       to handle - letting it through as well would run the switch twice
       and cancel itself out. */
    if (!e.detail) { return; }
    var p = roomPoint(e);
    var o = at(p[0], p[1], e.pointerType === 'touch' ? 8 : 0);
    if (!o) { return; }
    /* No focus() here. Browsers treat a programmatic focus as keyboard
       focus and draw the focus ring, so clicking the lamp with a mouse
       would box it in a rectangle that a mouse user never asked for.
       The keyboard path reaches the same button through Tab. */
    show(o.id, false);
    poke(o, p[0], p[1]);
  }

  /* --------------------------------------------------- the click reply */

  /* Everything a click does, in one place: the object reacts, a heart
     pops where the click landed, and whatever the object is actually for
     happens. The reaction is decoration laid over the top, so it never
     stands between a second click and the switch. */
  function poke(o, px, py) {
    react(o);
    pop(px, py, o.id === 'cat' ? 3 : 1);
    activate(o);
  }

  /* One image inside an .fx box, in room pixels. */
  function plate(src, ox, oy, w, h) {
    var img = new Image();
    img.className = 'fx-px';
    img.src = src;
    img.alt = '';
    img.style.left = (ox * scale) + 'px';
    img.style.top = (oy * scale) + 'px';
    img.style.width = (w * scale) + 'px';
    img.style.height = (h * scale) + 'px';
    return img;
  }

  function sprite(id, x0, y0) {
    var o = find(id);
    return plate(BASE + o.sprite, o.x - x0, o.y - y0, o.w, o.h);
  }

  /* The hop, or the squish for anything too big to jump. The room is one
     flat picture, so the object cannot be lifted out of it - instead
     this rebuilds its neighbourhood from the backdrop and the sprites
     and animates the one copy of it. */
  function react(o) {
    if (document.hidden || (reduce && reduce.matches)) { return; }
    if (fx[o.id]) { fx[o.id].remove(); }   /* clicking again restarts it */

    var pad = data.pad;
    var x0 = o.x - pad.x, y0 = o.y - pad.t;
    var box = document.createElement('div');
    box.className = 'fx';
    box.style.left = (x0 * scale) + 'px';
    box.style.top = (y0 * scale) + 'px';
    box.style.width = ((o.w + pad.x * 2) * scale) + 'px';
    box.style.height = ((o.h + pad.t + pad.b) * scale) + 'px';

    box.appendChild(plate(BASE + data.backdrop, -x0, -y0,
                          data.canvas.w, data.canvas.h));
    o.behind.forEach(function (id) { box.appendChild(sprite(id, x0, y0)); });

    var me = sprite(o.id, x0, y0);
    me.className = 'fx-px fx-me';
    me.style.setProperty('--s', scale);
    me.style.setProperty('--sqx', (o.w + 2) / o.w);
    me.style.setProperty('--sqy', (o.h - 1) / o.h);
    me.style.animation = (o.motion === 'hop' ? 'hop 300ms' : 'squish 320ms')
      + ' steps(1, end) forwards';
    box.appendChild(me);

    o.front.forEach(function (id) { box.appendChild(sprite(id, x0, y0)); });

    fx[o.id] = box;
    stage.appendChild(box);
    me.addEventListener('animationend', function () {
      if (fx[o.id] === box) { delete fx[o.id]; }
      box.remove();
    });
  }

  /* n hearts from the click point. Cream gets three, because she is the
     cat. They are staggered so they read as a little burst rather than
     one thick heart. */
  function pop(px, py, n) {
    var names = Object.keys(data.hearts);
    if (!names.length) { return; }
    for (var i = 0; i < n; i++) {
      heart(px + (i - (n - 1) / 2) * 6, py - i * 2,
            names[(Math.random() * names.length) | 0], i * 110);
    }
  }

  function heart(px, py, name, delay) {
    var H = data.hearts[name];
    var img = new Image();
    img.className = 'heart';
    img.src = BASE + H.src;
    img.alt = '';
    img.style.left = (px * scale) + 'px';
    img.style.top = ((py - H.h) * scale) + 'px';
    img.style.width = (H.w * scale) + 'px';
    img.style.height = (H.h * scale) + 'px';
    img.style.setProperty('--s', scale);
    img.style.animationDelay = delay + 'ms';
    stage.appendChild(img);
    img.addEventListener('animationend', function () { img.remove(); });
  }

  /* --------------------------------------------------- hover and tips */

  function find(id) {
    return data.objects.filter(function (o) { return o.id === id; })[0];
  }

  function show(id, fromFocus) {
    var o = find(id);
    if (!o) { return; }
    Object.keys(rings).forEach(function (k) {
      if (k !== id) { rings[k].classList.remove('on'); }
    });
    active = id;
    pinned = fromFocus ? id : pinned;
    rings[id].classList.add('on');

    var c = COPY[id] && COPY[id][String(state[id])];
    tip.innerHTML = '';
    var b = document.createElement('b');
    b.textContent = c ? c[0] : o.label;
    tip.appendChild(b);
    var hint = c ? c[1] : o.hint;
    if (hint) {
      var sp = document.createElement('span');
      sp.textContent = hint;
      tip.appendChild(sp);
    }
    tip.classList.add('on');

    /* Above the object, nudged back inside the stage if that would hang
       it off an edge. */
    var tw = tip.offsetWidth, th = tip.offsetHeight;
    var cx = (o.x + o.w / 2) * scale;
    var left = Math.max(4, Math.min(cx - tw / 2,
                                    data.canvas.w * scale - tw - 4));
    var top = o.y * scale - th - 8;
    if (top < 4) { top = (o.y + o.h) * scale + 8; }
    tip.style.left = left + 'px';
    tip.style.top = top + 'px';
    dismissHint();
  }

  function hide(id) {
    if (pinned === id && document.activeElement === buttons[id]) { return; }
    if (rings[id]) { rings[id].classList.remove('on'); }
    if (active === id) { active = null; }
    if (pinned === id) { pinned = null; }
    tip.classList.remove('on');
  }

  /* -------------------------------------------------------- the knobs */

  function activate(o) {
    if (!o.action || !NEXT[o.id]) { return; }
    state[o.id] = NEXT[o.id](state[o.id]);
    paintLayers();
    buttons[o.id].setAttribute('aria-label', labelFor(o));
    say.textContent = told[o.id] ? told[o.id][String(state[o.id])] : '';
    show(o.id, pinned === o.id);
    dismissHint();
  }

  /* A layer is on exactly when its switch has left the value the base
     picture was drawn in. The names carry that: "lamp-off" is the layer
     for lamp === false, "curtain_r-closed" for curtain_r === 'closed'. */
  function paintLayers() {
    Object.keys(layers).forEach(function (name) {
      var cut = name.lastIndexOf('-');
      var key = name.slice(0, cut), want = name.slice(cut + 1);
      var now = String(state[key]);
      layers[name].classList.toggle('on', now === want ||
        (want === 'off' && now === 'false'));
    });
  }

  /* --------------------------------------------------- the first hint */

  function firstVisit() {
    if (store(function () { return localStorage.getItem(HINT_KEY); })) {
      return;
    }
    hello.hidden = false;
    setTimeout(dismissHint, 6000);
  }

  function dismissHint() {
    if (hello.hidden || hello.classList.contains('gone')) { return; }
    hello.classList.add('gone');
    store(function () { return localStorage.setItem(HINT_KEY, '1'); });
    setTimeout(function () { hello.hidden = true; }, 500);
  }
}());
