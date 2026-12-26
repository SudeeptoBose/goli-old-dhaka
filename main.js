import { makeCloud, loadChunk, loadRick } from './cloud.js';
import { WALK, LOOKS, INFO } from './walk.js';

const $ = i => document.getElementById(i), clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 700px), (pointer: coarse)').matches, test = new URLSearchParams(location.search).has('test');
const canvas = $('view'), cloud = makeCloud(canvas);

const LAST = WALK.length - 1;
// which words belong to which stretch
const SAYS = [...document.querySelectorAll('[data-at]')].map(el => { const [a, b] = el.dataset.at.split(' ').map(Number); return { el, a, b }; });
const END = SAYS[SAYS.length - 1].el; // a label that would land on the closing words stays hidden
const PINS = [
  { p: [2, 6, 30], name: 'আহসান মঞ্জিল', note: 'Ahsan Manzil', u: 16 },
  { p: [388, 161, 22], name: 'শাঁখারী বাজার', note: 'Shakhari Bazar, where you walked', u: 1.8 },
  { p: [-399, 441, 24], name: 'আর্মেনীয় গির্জা', note: 'Armenian Church', look: 'church' },
  { p: [210, -170, 2], name: 'বুড়িগঙ্গা', note: 'the Buriganga', look: 'river' },
];
for (const place of PINS) {
  const el = place.el = document.createElement('button'), i = document.createElement('i'), s = document.createElement('span'), b = document.createElement('b'); el.type = 'button'; el.className = 'pin'; b.textContent = place.name; b.lang = 'bn'; s.append(b, place.note); el.append(i, s); $('pins').append(el);
  const chip = document.createElement('button'); chip.type = 'button'; chip.className = 'chip'; chip.textContent = place.note.replace(/, .*|^the /g, ''); $('places').append(chip);
  for (const k of [el, chip]) k.addEventListener('click', e => { visit(place); if (e.detail === 0) S.focus = 1; });
}

const SUN = [-.86, -.44, .27].map(v => v / Math.hypot(.86, .44, .27));
const S = { u: 0, time: 0, share: 1, sweep: still ? 9 : 0, m: new Float32Array(16), sun: SUN, turn: 0, turnV: 0, nod: 0, peek: [0, 0], near: .12, back: 3000, dot: 1.22, edl: 2.3, streetN: 1, cityN: 1, power: 1, wave: 0, cart: null, fly: null, here: null, trip: false, far: 0, paper: [.078, .055, .071], air: 0, veil: .8, ax: [] };
// A smooth curve through the stops that never swings past them, so the walk can't dip under the street between two of them.
const lean = (a, b, c) => { const p = b - a, q = c - b; return p * q <= 0 ? 0 : Math.sign(p) * Math.min(Math.abs(p + q) / 2, 3 * Math.abs(p), 3 * Math.abs(q)); };
const at = u => { u = clamp(u, 0, LAST - 1e-4); const i = Math.floor(u), f = u - i, g = k => WALK[clamp(i + k, 0, LAST)], [a, b, c, d] = [g(-1), g(0), g(1), g(2)]; return b.map((v, k) => { const s = lean(a[k], v, c[k]), e = lean(v, c[k], d[k]), D = c[k] - v; return v + f * (s + f * (3 * D - 2 * s - e + f * (s + e - 2 * D))); }); };

let W = 1, H = 1, pr = 1;
function resize() { W = canvas.clientWidth; H = canvas.clientHeight; pr = Math.min(devicePixelRatio || 1, small ? 1.5 : 1.75); cloud.size(Math.round(W * pr), Math.round(H * pr)); }
const goal = () => clamp(scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight)) * LAST;

function camera(v, bob) {
  const asp = W / H, ang = (asp < 1 ? mix(74, 60, clamp((asp - .45) / .55)) : 56) * Math.PI / 180, F = 1 / Math.tan(ang / 2), eye = [v[0], v[1], v[2] + bob], f = [v[3] - v[0], v[4] - v[1], v[5] - v[2]];
  const yaw = Math.atan2(f[0], f[1]) + S.turn + S.peek[0], pitch = clamp(Math.atan2(f[2], Math.hypot(f[0], f[1])) + S.nod + S.peek[1], -1.2, 1.2), cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  const fw = [sy * cp, cy * cp, sp], x = [cy, -sy, 0], up = [-sy * sp, -cy * sp, cp], fx = F / asp, A = (S.back + S.near) / (S.back - S.near), B = -2 * S.back * S.near / (S.back - S.near), m = S.m, d = q => q[0] * eye[0] + q[1] * eye[1] + q[2] * eye[2];
  for (let i = 0; i < 3; i++) { m[i * 4] = x[i] * fx; m[i * 4 + 1] = up[i] * F; m[i * 4 + 2] = fw[i] * A; m[i * 4 + 3] = fw[i]; }
  m[12] = -d(x) * fx; m[13] = -d(up) * F; m[14] = -d(fw) * A + B; m[15] = -d(fw); Object.assign(S, { eye, ax: [x, up, fw], fx, focal: F, pr });
}
const project = p => { const m = S.m, w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; return [(m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w * .5 + .5, .5 - (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w * .5, w]; };

// Looking around: the view leans a little towards the pointer, and dragging turns your head.
let ptr = null, drag = null;
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') ptr = [e.clientX / W * 2 - 1, e.clientY / H * 2 - 1]; if (!drag) return; S.turnV = -(e.clientX - drag[0]) * .0032; S.turn = clamp(S.turn + S.turnV, -2.4, 2.4); if (e.pointerType === 'mouse') S.nod = clamp(S.nod + (e.clientY - drag[1]) * .0026, -.7, .8); drag = [e.clientX, e.clientY]; });
canvas.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; canvas.classList.add('held'); });
for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => { drag = null; canvas.classList.remove('held'); });
document.documentElement.addEventListener('pointerleave', () => ptr = null);

// Walk for me: the page scrolls itself at a stroll. Any wheel, touch or key takes over.
let auto = false, autoY = 0; const setAuto = v => { auto = v; for (const b of document.querySelectorAll('.go')) b.textContent = v ? 'Stop here' : b.dataset.go; };
for (const b of document.querySelectorAll('.go')) { b.dataset.go = b.textContent; b.addEventListener('click', () => { if (!auto && S.u > LAST - .3) { scrollTo({ top: 0, behavior: 'instant' }); S.u = 0; if (!still) S.sweep = 0; } autoY = scrollY; setAuto(!auto); }); }
for (const k of ['wheel', 'touchmove']) addEventListener(k, () => auto && setAuto(false), { passive: true });
addEventListener('keydown', e => { if (auto && ['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End', 'Escape'].includes(e.key)) setAuto(false); });

// Flying: a place on the overview takes you straight there, and the button brings you back up.
// You travel over the roofs first and only then come down, because the lane is too narrow to enter from the side.
const END_U = LAST - 1e-4, toPose = v => { const x = v[3] - v[0], y = v[4] - v[1]; return [v[0], v[1], v[2], Math.atan2(x, y), Math.atan2(v[5] - v[2], Math.hypot(x, y))]; };
const toLine = ([x, y, z, yaw, pitch]) => [x, y, z, x + Math.sin(yaw) * Math.cos(pitch) * 20, y + Math.cos(yaw) * Math.cos(pitch) * 20, z + Math.sin(pitch) * 20];
const putScroll = u => scrollTo({ top: u / LAST * (document.documentElement.scrollHeight - innerHeight), behavior: 'instant' });
const back = $('back'); back.addEventListener('click', e => { fly(null); if (e.detail === 0) S.focus = 2; });
function visit(place) { if (!S.fly) fly(place); }
function fly(place) {
  if (auto) setAuto(false); const from = S.here ? LOOKS[S.here.look] : at(S.u), to = place ? (place.look ? LOOKS[place.look] : at(place.u)) : at(END_U);
  S.fly = { place, a: toPose(from), b: toPose(to), ua: S.here ? END_U : S.u, ub: place && !place.look ? place.u : END_U, t: 0, speed: still ? 1e3 : 1 / 4.6 }; S.here = null; back.hidden = true;
}
function land() {
  const { place, ub } = S.fly; S.fly = null; S.here = place && place.look ? place : null; S.trip = !!place; S.u = ub; S.turn = S.nod = 0; putScroll(ub); S.y = scrollY; back.hidden = !place;
  if (S.focus) { (place ? back : PINS[0].el).focus({ preventScroll: true }); S.focus = 0; }
}
function flight(dt) {
  const f = S.fly; f.t = Math.min(1, f.t + dt * f.speed); const { a, b } = f, down = b[2] < a[2], t = down ? f.t : 1 - f.t, [hi, lo] = down ? [a, b] : [b, a], over = ease(0, .7, t), fall = ease(.42, 1, t), turn = ease(.1, .8, t), spin = Math.atan2(Math.sin(lo[3] - hi[3]), Math.cos(lo[3] - hi[3]));
  return { v: toLine([mix(hi[0], lo[0], over), mix(hi[1], lo[1], over), mix(hi[2], lo[2], fall), hi[3] + spin * turn, mix(hi[4], lo[4], ease(.55, 1, t)) - .22 * Math.sin(Math.PI * t)]), k: ease(.25, .9, f.t) };
}
addEventListener('wheel', () => { if (S.fly) S.fly.speed = Math.max(S.fly.speed, .8); }, { passive: true });

// The hour and the power at one point of the walk.
function hour(u) {
  // late sun at the start, dusk by the tea stall, night in the corridor
  const o = { day: 1 - ease(.6, 4.6, u), night: ease(4.4, 8.2, u) - .72 * ease(10.4, 12, u) + .55 * ease(14.0, 15.8, u) - .3 * ease(16.6, 17.8, u) };
  // two flickers, then the power is gone; it comes back in a ring once you are above the roofs
  const c = u - 5.72; o.power = c < 0 ? 1 : c < .05 ? .25 : c < .1 ? .9 : c < .14 ? .1 : c < .18 ? .6 : 0; o.wave = u < 11.45 ? -30 : 1500 * Math.pow(clamp((u - 11.45) / 2.6), 2.1) + (u - 11.45) * 40;
  o.expo = mix(mix(2.7, 2.2, ease(1, 4.4, u)), 3.6, ease(5.7, 7.6, u)) * mix(1, .72, ease(11.4, 13, u)) * mix(1, 1.45, ease(16.6, 17.8, u));
  o.far = u < 9.5 ? (small ? .3 : .45) : 1; o.shut = 1 - ease(10.6, 11.6, u); return o;
}

let ready = false;
export function step(dt) {
  S.time += still ? 0 : dt;
  if (auto) { const span = document.documentElement.scrollHeight - innerHeight; autoY += dt * span / LAST / 4.2; scrollTo({ top: autoY, behavior: 'instant' }); if (autoY >= span) setAuto(false); }
  if (S.here && Math.abs(scrollY - S.y) > 30) fly(null); // scrolling away from a place takes you back to the map
  const held = S.fly || S.here, g = held ? S.u : ready ? goal() : 0, was = S.u; S.u = still ? g : mix(S.u, g, 1 - Math.exp(-dt * 4.5)); if (Math.abs(S.u - g) < 1e-4) S.u = g; const u = S.u;
  if (ready && S.sweep < 9) S.sweep += dt * 1.6; S.air = still ? 1 : ease(1.5, 5, S.sweep);
  if (!drag) { S.turn *= Math.exp(-dt * (Math.abs(u - was) > 2e-4 ? 1.4 : .12)); S.nod *= Math.exp(-dt * (Math.abs(u - was) > 2e-4 ? 1.4 : .12)); }
  const q = 1 - Math.exp(-dt * 2.2); S.peek[0] = mix(S.peek[0], ptr && !still ? ptr[0] * .13 : 0, q); S.peek[1] = mix(S.peek[1], ptr && !still ? -ptr[1] * .07 : 0, q);
  const way = S.fly && flight(dt), hu = way ? (way.k > .5 ? S.fly.ub : S.fly.ua) : u;
  if (way) { const a = hour(S.fly.ua), b = hour(S.fly.ub); for (const k in a) S[k] = mix(a[k], b[k], way.k); S.wave = Math.max(a.wave, b.wave); } else Object.assign(S, hour(u));
  S.cart = hu < 5 && cloud.sets.rick.length ? [413 + (hu - 2.25) * 15, 0, -Math.PI / 2, (hu * 15) / .35] : null;
  if (S.cart) { const x = S.cart[0], yc = x < 393 ? mix(162, 160, clamp((x - 371) / 22)) : x < 411 ? mix(160, 158, (x - 393) / 18) : mix(158, 157, clamp((x - 411) / 21)); S.cart[1] = yc + mix(.05, .72, ease(384, 404, x)); S.cart[2] = -Math.PI / 2 - .07; }
  S.ground = [.40, .34, .29].map((c, i) => mix(mix([.17, .115, .115][i], [.062, .05, .066][i], S.night), c, S.day)); // what shows between points when you look down
  const v = way ? way.v : S.here ? LOOKS[S.here.look] : at(u), foot = !held && u < 11 ? 1 - ease(10.2, 11, u) : 0; camera(v, still ? 0 : Math.sin(u * 13 * 2.3) * .018 * foot);
  S.near = v[2] < 5 ? .12 : .6; if (S.az === undefined || S.sweep < .02) S.az = Math.atan2(S.ax[2][1], S.ax[2][0]) + 3.14159 - .9;
  if (way && S.fly.t === 1) land();
  let show = 0; for (const s of SAYS) { const on = !way && (S.here ? s.el.dataset.place === S.here.look : u >= s.a && u <= s.b); s.el.classList.toggle('off', !on); if (on) show = 1; } S.veil = mix(S.veil, show * .84, 1 - Math.exp(-dt * 5));
  const o = held ? 0 : ease(17.3, 17.9, u); if (S.trip && !held && u > 17.3) { S.trip = false; back.hidden = true; }
  for (const p of PINS) { p.el.classList.toggle('on', o > .5); if (!o) p.el.style.opacity = 0; else { const [x, y] = project(p.p); if (!p.w) p.w = p.el.offsetWidth; p.el.classList.toggle('left', x * W + p.w > W - 8); p.el.style.transform = `translate(${(x * W).toFixed(1)}px,${(y * H).toFixed(1)}px)`; const r = END.getBoundingClientRect(), l = p.el.classList.contains('left') ? x * W - p.w : x * W; p.el.style.opacity = l < r.right + 12 && l + p.w > r.left && y * H > r.top - 12 ? 0 : o; if (p.el.style.opacity === '0') p.el.classList.remove('on'); } }
}

if (!cloud) { $('none').hidden = false; canvas.remove(); window.lane?.stop(); }
else {
  new ResizeObserver(resize).observe(canvas); resize();
  let then = 0, slow = 0, fast = 0;
  const frame = now => { const dt = Math.min(.05, (now - then) / 1000 || .016), real = now - then; then = now; step(dt); cloud.draw(S);
    // draw fewer points on a machine that can't keep up
    if (ready && real < 300) { if (real > 24) { slow++; fast = 0; } else { fast++; slow = Math.max(0, slow - .5); } if (slow > 20) { S.share = Math.max(.25, S.share * .85); slow = 0; } if (fast > 600 && S.share < 1) { S.share = Math.min(1, S.share * 1.1); fast = 0; } }
    requestAnimationFrame(frame); };
  (async () => {
    const info = INFO; S.streetN = info.ns; S.cityN = info.nc;
    const first = await loadChunk('street-0', p => window.lane?.progress(p)); cloud.add('street', first); ready = true; window.lane?.finish();
    if (test) window.lab = { S, step, cloud, draw: () => cloud.draw(S), set(u) { S.u = u; const e = document.documentElement; scrollTo(0, u / LAST * (e.scrollHeight - innerHeight)); } }; else requestAnimationFrame(frame);
    // phones stop at about half of the points
    const rest = [['rick'], ['street', 1], ['city', 0], ['street', 2], ...(small ? [['city', 1]] : [['street', 3], ['city', 1], ['street', 4], ['city', 2], ['street', 5], ['city', 3]])].filter(([n, k]) => n === 'rick' || k < info[n]);
    for (const [n, k] of rest) { try { cloud.add(n, n === 'rick' ? await loadRick() : await loadChunk(`${n}-${k}`)); } catch (e) { console.error(e); } }
    document.documentElement.dataset.ready = '1';
  })().catch(e => { console.error(e); window.lane?.fail(); });
}
