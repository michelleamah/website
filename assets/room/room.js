/* The room, phases 1 and 2.
 *
 * Everything positional in here is read from regions.json, which
 * build_room.py measured off the drawing code itself. If an object
 * moves in art/iso2.py, you re-run that build and this file needs no
 * edit at all - the hit area, the hover ring, the toggle layers and the
 * alarm clock's digit slots all move with it. The only things
 * hard-coded below are words.
 */
(function () {
  'use strict';

  var BASE = 'assets/room/';
  var HINT_KEY = 'room.hinted.v1';
  var TIMES = ['morning', 'afternoon', 'sunset', 'night'];

  /* Some objects are the handle for a switch that is not named after
     them: the desk clock moves the hour. */
  var KEY = { desk_clock: 'time' };
  function keyOf(id) { return KEY[id] || id; }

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
    },
    /* The desk clock's is built rather than listed: the time it reads
       belongs to the art, which draws the hands, so it comes through
       the data with the rest of the hour. Only the words are here. */
    desk_clock: {
      morning:   ['Desk clock', 'click for the afternoon'],
      afternoon: ['Desk clock', 'click for the evening'],
      sunset:    ['Desk clock', 'click for the night'],
      night:     ['Desk clock', 'click for the morning']
    }
  };

  /* What a screen reader is told when a switch is thrown. */
  var told = {
    lamp: { 'true': 'The floor lamp is on.',
            'false': 'The floor lamp is off.' },
    curtain_r: { open: 'The curtains are open.',
                 closed: 'The curtains are drawn.' },
    curtain_l: { open: 'The curtains are open.',
                 closed: 'The curtains are drawn.' },
    desk_clock: { morning: 'Morning. The room is cool and bright.',
                  afternoon: 'Afternoon. Clear sky, flat light.',
                  sunset: 'Sunset. The lamp and the fairy lights are on.',
                  night: 'Night. Stars out, the room lit from inside.' }
  };

  /* What a toggle flips to. */
  var NEXT = {
    lamp: function (v) { return !v; },
    curtain_r: function (v) { return v === 'open' ? 'closed' : 'open'; },
    curtain_l: function (v) { return v === 'open' ? 'closed' : 'open'; },
    time: function (v) {
      return TIMES[(TIMES.indexOf(v) + 1) % TIMES.length];
    }
  };

  var stage = document.getElementById('stage');
  var say = document.getElementById('say');
  var tip = document.getElementById('tip');
  var hello = document.getElementById('hello');
  var data, state, scale = 1, active = null, pinned = null;
  var rings = {}, buttons = {}, layers = {}, fx = {};
  var roomImg, overImg, starfields = [], digits, tid = null, fading = 0;
  var reduce = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)');

  function still() { return reduce && reduce.matches; }
  function store(fn) { try { return fn(); } catch (e) { return null; } }
  function hour() { return data.times[state.time]; }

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

  /* The hour the room opens at is the visitor's own. Clicking the desk
     clock takes it from them after that. */
  function hourNow() {
    var h = new Date().getHours();
    if (h >= 20 || h < 5) { return 'night'; }
    if (h < 11) { return 'morning'; }
    if (h < 17) { return 'afternoon'; }
    return 'sunset';
  }

  function build(d) {
    data = d;
    state = Object.assign({}, d.state);
    state.time = hourNow();
    state.lamp = lampFor(state.time);

    roomImg = new Image();
    roomImg.className = 'room';
    roomImg.src = BASE + hour().base;
    roomImg.alt = 'An isometric pixel bedroom: a desk with a computer, ' +
      'a bed, a sofa, a bookshelf, plants, and a cat sitting on the rug.';
    roomImg.width = d.canvas.w;
    roomImg.height = d.canvas.h;
    stage.appendChild(roomImg);

    /* The second copy of the room, used only while the hour is
       changing: the new room fades in over the old one in six steps. */
    overImg = new Image();
    overImg.className = 'over';
    overImg.alt = '';
    stage.appendChild(overImg);

    /* Two fields of stars, on cycles half a beat apart, so the sky
       twinkles instead of pulsing as one lamp. */
    starfields = [1, 2].map(function (n) {
      var img = new Image();
      img.className = 'layer stars stars' + n;
      img.alt = '';
      stage.appendChild(img);
      return img;
    });

    /* One image per switch. The source changes with the hour; whether
       it shows at all is down to the switch. */
    Object.keys(d.times[state.time].layers).forEach(function (name) {
      var img = new Image();
      img.className = 'layer';
      img.alt = '';
      layers[name] = img;
      stage.appendChild(img);
    });

    /* The alarm clock's digits, drawn rather than baked, because they
       are the visitor's own time. One pixel of canvas is one pixel of
       room, so nothing here has to know about the display scale. */
    digits = document.createElement('canvas');
    digits.className = 'digits';
    digits.width = d.canvas.w;
    digits.height = d.canvas.h;
    stage.appendChild(digits);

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
    paintHour(false);
    firstVisit();

    window.addEventListener('resize', layout);
    stage.addEventListener('pointermove', onMove);
    stage.addEventListener('pointerleave', onLeave);
    stage.addEventListener('click', onClick);
    document.addEventListener('visibilitychange', function () {
      document.body.classList.toggle('still', document.hidden);
      tick();
    });
  }

  /* The desk clock's hint leads with the time its hands are drawn at.
     That time comes from the hour's own data, because the art draws the
     hands and so owns what they say. */
  function copyFor(id) {
    var c = COPY[id] && COPY[id][String(state[keyOf(id)])];
    if (!c || id !== 'desk_clock') { return c; }
    var T = data && hour();
    return T && T.face ? [c[0], T.face + ' - ' + c[1]] : c;
  }

  function labelFor(o) {
    var c = copyFor(o.id);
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
    digits.style.width = (W * scale) + 'px';
    digits.style.height = (H * scale) + 'px';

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

    placeLayers();
    rescale();          /* any click reaction still in the air */
  }

  /* Sized and placed from the JSON, not from naturalWidth: this runs
     before the images have finished loading, and a not-yet-loaded image
     measures zero. */
  function place(img, L) {
    img.style.left = (L.x * scale) + 'px';
    img.style.top = (L.y * scale) + 'px';
    img.style.width = (L.w * scale) + 'px';
    img.style.height = (L.h * scale) + 'px';
  }

  function placeLayers() {
    if (!data) { return; }
    var T = hour();
    Object.keys(layers).forEach(function (name) {
      if (T.layers[name]) { place(layers[name], T.layers[name]); }
    });
    starfields.forEach(function (img, n) {
      if (T.stars && T.stars[n]) { place(img, T.stars[n]); }
    });
  }

  /* -------------------------------------------------- hours of the day */

  /* Morning and afternoon have light enough of their own. */
  function lampFor(t) { return t === 'sunset' || t === 'night'; }

  function paintHour(animate) {
    var T = hour();

    /* The switches move first, under the dissolve. Their pictures are
       opaque patches of the new hour, so a curtain that is drawn stays
       drawn right through the change instead of flicking open. */
    Object.keys(layers).forEach(function (name) {
      if (T.layers[name]) { layers[name].src = BASE + T.layers[name].src; }
    });
    /* Nothing uses the backdrop until something is clicked, and by then
       a 24KB fetch would be standing between the click and the hop. */
    new Image().src = BASE + T.backdrop;
    starfields.forEach(function (img, n) {
      var F = T.stars && T.stars[n];
      img.classList.toggle('on', !!F);
      if (F) { img.src = BASE + F.src; }
    });
    placeLayers();
    paintLayers();
    paintClock();

    if (!animate || still()) {
      roomImg.src = BASE + T.base;
      overImg.classList.remove('on');
      return;
    }
    /* A stepped dissolve, not a blur: six frames of the new room coming
       up over the old one, which is as close to a pixel crossfade as
       two images can get without a dither mask. */
    overImg.src = BASE + T.base;
    overImg.classList.add('on');
    overImg.style.animation = 'none';
    void overImg.offsetWidth;
    overImg.style.animation = 'dissolve 1s steps(6, end) forwards';

    /* Settling the new room underneath cannot hang on the animation
       ending. A tab in the background throttles its animations and may
       not end one for minutes, and the room would sit on the old
       picture that whole time. So: whichever of the two arrives first,
       and a token so that a faster second click still wins. */
    var mine = ++fading;
    function settle() {
      if (mine !== fading) { return; }
      roomImg.src = BASE + T.base;
      overImg.classList.remove('on');
    }
    overImg.onanimationend = settle;
    setTimeout(settle, 1050);
  }

  /* ---------------------------------------------------- the alarm clock */

  /* 12 or 24 hour, as the visitor's own locale has it. */
  var H12 = (function () {
    try {
      return /[ap]\.?\s?m/i.test(
        new Date(2020, 0, 1, 13, 0).toLocaleTimeString());
    } catch (e) { return false; }
  }());

  function timeText() {
    var d = new Date(), h = d.getHours(), m = d.getMinutes();
    if (H12) { h = h % 12 || 12; }
    return (h < 10 ? (H12 ? ' ' : '0') + h : '' + h) +
      ':' + (m < 10 ? '0' + m : '' + m);
  }

  /* The digits, into the slots the art measured, with the art's own
     glyph grid. ox/oy let the same drawing go either onto the canvas
     over the whole room or into a little one that hops with the clock. */
  function drawDigits(ctx, ox, oy) {
    var C = data.clock;
    if (!C) { return; }
    ctx.fillStyle = hour().ink;
    var txt = timeText();
    C.slots.forEach(function (slot, n) {
      var p = slot.at[0];
      if (!p) { return; }
      if (slot.kind === 'colon') {
        ctx.fillRect(p[0] - ox, p[1] - oy + C.colon[0], 1, C.colon[2]);
        ctx.fillRect(p[0] - ox, p[1] - oy + C.colon[1], 1, C.colon[2]);
        return;
      }
      var g = C.glyphs[txt.charAt(n)];
      if (!g) { return; }
      slot.at.forEach(function (q, col) {
        for (var row = 0; row < g.length; row++) {
          if (g[row].charAt(col) === '#') {
            ctx.fillRect(q[0] - ox, q[1] - oy + C.top + row * C.rowh,
                         1, C.rowh);
          }
        }
      });
    });
  }

  function paintClock() {
    var ctx = digits.getContext('2d');
    ctx.clearRect(0, 0, digits.width, digits.height);
    drawDigits(ctx, 0, 0);
  }

  /* One timer on the minute boundary, not a frame loop, and none at all
     while the tab is hidden. A number that changes once a minute is not
     motion, so reduced motion leaves this alone. */
  function tick() {
    if (tid) { clearTimeout(tid); tid = null; }
    if (document.hidden || !data) { return; }
    paintClock();
    tid = setTimeout(tick, 60000 - (Date.now() % 60000) + 50);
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

  /* Everything in a click reaction is laid out in scaled pixels, and a
     reaction outlives the frame it was built in. Resize the window
     during those 300ms and the old scale is baked into the element.
     So the room pixels are recorded on the element and re-applied by
     rescale(), which layout() calls. */
  function placePx(el, x, y, w, h) {
    el.dataset.px = [x, y, w, h].join(' ');
    el.style.left = (x * scale) + 'px';
    el.style.top = (y * scale) + 'px';
    el.style.width = (w * scale) + 'px';
    el.style.height = (h * scale) + 'px';
    return el;
  }

  function rescale() {
    var all = stage.querySelectorAll('[data-px]');
    for (var i = 0; i < all.length; i++) {
      var el = all[i], p = el.dataset.px.split(' ');
      el.style.left = (p[0] * scale) + 'px';
      el.style.top = (p[1] * scale) + 'px';
      el.style.width = (p[2] * scale) + 'px';
      el.style.height = (p[3] * scale) + 'px';
      /* The keyframes measure the hop and the heart's rise in room
         pixels, so they need the new scale too. */
      if (el.style.getPropertyValue('--s')) {
        el.style.setProperty('--s', scale);
      }
    }
  }

  /* One image inside an .fx box, in room pixels. */
  function plate(src, ox, oy, w, h) {
    var img = new Image();
    img.className = 'fx-px';
    img.src = src;
    img.alt = '';
    return placePx(img, ox, oy, w, h);
  }

  function sprite(id, x0, y0) {
    var o = find(id);
    return plate(BASE + hour().sprites + o.sprite,
                 o.x - x0, o.y - y0, o.w, o.h);
  }

  /* The hop, or the squish for anything too big to jump. The room is one
     flat picture, so the object cannot be lifted out of it - instead
     this rebuilds its neighbourhood from the backdrop and the sprites
     and animates the one copy of it. */
  function react(o) {
    if (document.hidden || still()) { return; }
    if (fx[o.id]) { fx[o.id].remove(); }   /* clicking again restarts it */

    var pad = data.pad;
    var x0 = o.x - pad.x, y0 = o.y - pad.t;
    var box = document.createElement('div');
    box.className = 'fx';
    placePx(box, x0, y0, o.w + pad.x * 2, o.h + pad.t + pad.b);

    box.appendChild(plate(BASE + hour().backdrop, -x0, -y0,
                          data.canvas.w, data.canvas.h));
    o.behind.forEach(function (id) { box.appendChild(sprite(id, x0, y0)); });

    /* A box rather than the sprite itself, because some objects carry
       something drawn on top of them - the alarm clock its digits - and
       whatever is painted on a thing has to move when the thing does. */
    var me = document.createElement('div');
    me.className = 'fx-me';
    placePx(me, o.x - x0, o.y - y0, o.w, o.h);
    me.style.setProperty('--s', scale);
    me.style.setProperty('--sqx', (o.w + 2) / o.w);
    me.style.setProperty('--sqy', (o.h - 1) / o.h);
    me.style.animation = (o.motion === 'hop' ? 'hop 300ms' : 'squish 320ms')
      + ' steps(1, end) forwards';
    me.appendChild(plate(BASE + hour().sprites + o.sprite, 0, 0, o.w, o.h));
    if (o.id === 'alarm_clock' && data.clock) {
      var c = document.createElement('canvas');
      c.className = 'fx-px';
      c.width = o.w;
      c.height = o.h;
      placePx(c, 0, 0, o.w, o.h);
      drawDigits(c.getContext('2d'), o.x, o.y);
      me.appendChild(c);
    }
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
    placePx(img, px, py - H.h, H.w, H.h);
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

    var c = copyFor(id);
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
    var k = keyOf(o.id);
    if (!o.action || !NEXT[k]) { return; }
    state[k] = NEXT[k](state[k]);
    if (k === 'time') {
      /* The hour decides whether the lamp is on, the way it decides
         everything else about the light. Clicking the lamp afterwards
         still wins, until the hour moves again. */
      state.lamp = lampFor(state.time);
      paintHour(true);
    } else {
      paintLayers();
    }
    Object.keys(buttons).forEach(function (id) {
      buttons[id].setAttribute('aria-label', labelFor(find(id)));
    });
    say.textContent = told[o.id] ? told[o.id][String(state[k])] : '';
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
    tick();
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
