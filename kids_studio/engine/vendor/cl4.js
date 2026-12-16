'use strict';
/*
 * CL-4 — seeded procedural clouds and skies.
 *
 * One dependency-free core shared by Node and the browser. A short JSON
 * "recipe" (seed, palette, coverage, sun position, ...) fully determines
 * the picture: the same recipe renders byte-identical pixels everywhere.
 *
 * The cloud field is fractal value noise with domain warping. Lighting is
 * a cheap volumetric approximation: density is sampled a step toward the
 * sun, so thin edges facing the sun glow and thick cores stay in shadow.
 */

const PALETTES = {
  dawn:    { skyTop: [58, 74, 128],  skyMid: [150, 130, 160], horizon: [250, 183, 140], cloudLit: [255, 226, 205], cloudShadow: [105, 100, 140], sun: [255, 205, 150], stars: 0 },
  morning: { skyTop: [70, 130, 200], skyMid: [135, 185, 230], horizon: [225, 240, 250], cloudLit: [255, 255, 255], cloudShadow: [150, 170, 200], sun: [255, 246, 214], stars: 0 },
  noon:    { skyTop: [36, 104, 196], skyMid: [92, 164, 232],  horizon: [196, 230, 248], cloudLit: [255, 255, 255], cloudShadow: [138, 162, 196], sun: [255, 252, 230], stars: 0 },
  golden:  { skyTop: [64, 84, 150],  skyMid: [196, 130, 110], horizon: [255, 176, 96],  cloudLit: [255, 214, 170], cloudShadow: [110, 92, 128],  sun: [255, 190, 110], stars: 0 },
  dusk:    { skyTop: [34, 38, 84],   skyMid: [110, 76, 120],  horizon: [240, 120, 92],  cloudLit: [244, 170, 150], cloudShadow: [62, 58, 96],    sun: [255, 150, 100], stars: 0.35 },
  night:   { skyTop: [6, 10, 30],    skyMid: [18, 28, 58],    horizon: [44, 58, 96],    cloudLit: [150, 168, 205], cloudShadow: [26, 34, 58],    sun: [228, 236, 250], stars: 1 },
  storm:   { skyTop: [52, 60, 74],   skyMid: [96, 106, 120],  horizon: [168, 176, 182], cloudLit: [205, 212, 220], cloudShadow: [58, 64, 78],    sun: [220, 224, 226], stars: 0 },
  pastel:  { skyTop: [150, 170, 235], skyMid: [205, 190, 240], horizon: [255, 222, 228], cloudLit: [255, 250, 252], cloudShadow: [178, 168, 215], sun: [255, 240, 220], stars: 0 }
};

const PRESETS = {
  'cumulus-noon':  { seed: 'cumulus',   palette: 'noon',    coverage: 0.56, softness: 0.28, scale: 3.2, octaves: 5, warp: 0.55, layers: 2, sunX: 0.72, sunY: 0.22 },
  'dawn-drift':    { seed: 'first-light', palette: 'dawn',  coverage: 0.56, softness: 0.42, scale: 2.4, octaves: 5, warp: 0.8,  layers: 2, sunX: 0.24, sunY: 0.68 },
  'golden-hour':   { seed: 'golden',    palette: 'golden',  coverage: 0.5,  softness: 0.32, scale: 2.8, octaves: 6, warp: 0.65, layers: 2, sunX: 0.5,  sunY: 0.72 },
  'storm-front':   { seed: 'front',     palette: 'storm',   coverage: 0.78, softness: 0.2,  scale: 2.0, octaves: 6, warp: 1.1,  layers: 3, sunX: 0.85, sunY: 0.15 },
  'night-veil':    { seed: 'veil',      palette: 'night',   coverage: 0.54, softness: 0.5,  scale: 2.6, octaves: 5, warp: 0.7,  layers: 2, sunX: 0.78, sunY: 0.2 },
  'pastel-dream':  { seed: 'dream',     palette: 'pastel',  coverage: 0.6, softness: 0.55, scale: 2.2, octaves: 4, warp: 0.9,  layers: 2, sunX: 0.3,  sunY: 0.3 },
  'clear-morning': { seed: 'clear',     palette: 'morning', coverage: 0.32, softness: 0.36, scale: 3.6, octaves: 5, warp: 0.45, layers: 1, sunX: 0.62, sunY: 0.28 },
  'dusk-embers':   { seed: 'embers',    palette: 'dusk',    coverage: 0.55, softness: 0.3,  scale: 2.7, octaves: 6, warp: 0.75, layers: 3, sunX: 0.18, sunY: 0.8 }
};

const DEFAULTS = {
  seed: 'cl4', width: 640, height: 360, palette: 'noon',
  coverage: 0.45, softness: 0.32, scale: 3, octaves: 5,
  warp: 0.6, layers: 2, wind: 0, time: 0, sunX: 0.7, sunY: 0.25
};

function hashSeed(seed) {
  const s = String(seed);
  let h = 2166136261 >>> 0;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

/* Deterministic lattice hash -> [0, 1). Integer math only, so every
 * platform produces the same field for the same seed. */
function lattice(ix, iy, seed) {
  let h = (seed ^ Math.imul(ix | 0, 374761393) ^ Math.imul(iy | 0, 668265263)) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0;
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

function smooth(t) { return t * t * (3 - 2 * t); }
function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }
function lerp(a, b, t) { return a + (b - a) * t; }

function valueNoise(x, y, seed) {
  const ix = Math.floor(x), iy = Math.floor(y);
  const fx = x - ix, fy = y - iy;
  const sx = smooth(fx), sy = smooth(fy);
  const a = lattice(ix, iy, seed), b = lattice(ix + 1, iy, seed);
  const c = lattice(ix, iy + 1, seed), d = lattice(ix + 1, iy + 1, seed);
  return lerp(lerp(a, b, sx), lerp(c, d, sx), sy);
}

function fbm(x, y, octaves, seed) {
  let sum = 0, amp = 0.5, norm = 0, fx = x, fy = y;
  for (let o = 0; o < octaves; o++) {
    sum += amp * valueNoise(fx, fy, (seed + o * 1013904223) >>> 0);
    norm += amp;
    fx = fx * 2.03 + 11.7;
    fy = fy * 2.03 + 7.3;
    amp *= 0.5;
  }
  return sum / norm;
}

function numField(input, name, lo, hi, integer) {
  const v = input[name] === undefined ? DEFAULTS[name] : input[name];
  if (typeof v !== 'number' || !Number.isFinite(v)) {
    throw new Error(name + ' must be a number, got ' + JSON.stringify(v));
  }
  if (integer && !Number.isInteger(v)) throw new Error(name + ' must be an integer, got ' + v);
  if (v < lo || v > hi) throw new Error(name + ' must be between ' + lo + ' and ' + hi + ', got ' + v);
  return v;
}

/* Validate and fill defaults. Throws Error with a readable message. */
function normalizeRecipe(input) {
  if (input === undefined || input === null) input = {};
  if (typeof input !== 'object' || Array.isArray(input)) throw new Error('recipe must be an object');
  const known = Object.keys(DEFAULTS);
  for (const k of Object.keys(input)) {
    if (!known.includes(k)) throw new Error('unknown recipe field: ' + k + ' (known: ' + known.join(', ') + ')');
  }
  const r = {};
  r.seed = input.seed === undefined ? DEFAULTS.seed : input.seed;
  if (typeof r.seed !== 'string' && typeof r.seed !== 'number') throw new Error('seed must be a string or number');
  r.seed = String(r.seed);
  if (!r.seed) throw new Error('seed must not be empty');
  r.palette = input.palette === undefined ? DEFAULTS.palette : input.palette;
  if (!Object.prototype.hasOwnProperty.call(PALETTES, r.palette)) {
    throw new Error('palette must be one of: ' + Object.keys(PALETTES).join(', '));
  }
  r.width = numField(input, 'width', 1, 3840, true);
  r.height = numField(input, 'height', 1, 2160, true);
  r.coverage = numField(input, 'coverage', 0, 1);
  r.softness = numField(input, 'softness', 0.02, 1);
  r.scale = numField(input, 'scale', 0.4, 12);
  r.octaves = numField(input, 'octaves', 1, 8, true);
  r.warp = numField(input, 'warp', 0, 2.5);
  r.layers = numField(input, 'layers', 1, 3, true);
  r.wind = numField(input, 'wind', -100, 100);
  r.time = numField(input, 'time', -10000, 10000);
  r.sunX = numField(input, 'sunX', -0.25, 1.25);
  r.sunY = numField(input, 'sunY', -0.25, 1.25);
  return r;
}

function presetRecipe(name, overrides) {
  if (!Object.prototype.hasOwnProperty.call(PRESETS, name)) {
    throw new Error('unknown preset: ' + name + ' (known: ' + Object.keys(PRESETS).join(', ') + ')');
  }
  return normalizeRecipe(Object.assign({}, PRESETS[name], overrides || {}));
}

/*
 * Cloud density at normalised coordinates u (0..1 across), v (0..1 down).
 * Returns 0..1. Layers drift at different speeds with `time`, so advancing
 * time animates airflow instead of sliding one flat texture.
 */
function densityAt(recipe, u, v) {
  const r = recipe;
  const seed = hashSeed(r.seed);
  const aspect = r.width / r.height;
  const drift = r.wind + r.time * 0.03;
  let density = 0;
  for (let layer = 0; layer < r.layers; layer++) {
    const depth = 1 - layer * 0.28;                 // back layers are fainter
    const speed = 1 - layer * 0.45;                 // ... and drift slower
    const s = r.scale * (1 + layer * 0.55);
    let x = (u * aspect + drift * speed + layer * 13.1) * s;
    let y = (v + layer * 7.7) * s;
    if (r.warp > 0) {
      const wx = fbm(x * 0.6 + 31.4, y * 0.6 + 17.2, 3, (seed ^ 0x9e3779b9) >>> 0) - 0.5;
      const wy = fbm(x * 0.6 + 53.9, y * 0.6 + 41.6, 3, (seed ^ 0x85ebca6b) >>> 0) - 0.5;
      x += wx * r.warp * 2;
      y += wy * r.warp * 2;
    }
    let n = fbm(x, y, r.octaves, (seed + layer * 2246822519) >>> 0);
    // Billow: fold the field so puffs have rounded tops instead of wisps.
    n = 1 - Math.abs(2 * n - 1);
    n = Math.pow(n, 1.35);
    // Clouds live in a band: thinner at the zenith, denser near horizon.
    const band = 0.55 + 0.45 * smooth(clamp(v, 0, 1));
    const threshold = 1 - r.coverage * 0.82;
    const d = smooth(clamp((n * band - threshold) / (r.softness * 0.9), 0, 1));
    density = 1 - (1 - density) * (1 - d * depth);
  }
  return clamp(density, 0, 1);
}

function skyColour(palette, v) {
  if (v < 0.55) {
    const t = smooth(v / 0.55);
    return [0, 1, 2].map(i => lerp(palette.skyTop[i], palette.skyMid[i], t));
  }
  const t = smooth((v - 0.55) / 0.45);
  return [0, 1, 2].map(i => lerp(palette.skyMid[i], palette.horizon[i], t));
}

/* Render to an RGBA buffer. Returns { width, height, data, stats }. */
function render(input) {
  const r = normalizeRecipe(input);
  const pal = PALETTES[r.palette];
  const { width: w, height: h } = r;
  const data = new Uint8ClampedArray(w * h * 4);
  const seed = hashSeed(r.seed);
  let coverSum = 0, densitySum = 0;
  const step = 0.035; // lighting sample distance toward the sun

  for (let py = 0; py < h; py++) {
    const v = h === 1 ? 0 : py / (h - 1);
    const sky = skyColour(pal, v);
    for (let px = 0; px < w; px++) {
      const u = w === 1 ? 0 : px / (w - 1);
      let red = sky[0], green = sky[1], blue = sky[2];

      // Stars sit behind the clouds and fade toward the horizon.
      if (pal.stars > 0) {
        const cell = lattice(Math.floor(u * w / 3), Math.floor(v * h / 3), (seed ^ 0x27d4eb2f) >>> 0);
        if (cell > 0.9975) {
          const tw = pal.stars * (1 - v) * ((cell - 0.9975) / 0.0025);
          red = lerp(red, 255, tw); green = lerp(green, 255, tw); blue = lerp(blue, 255, tw);
        }
      }

      // Sun disc plus a wide glow, also behind the clouds.
      const dx = (u - r.sunX) * (w / h), dy = v - r.sunY;
      const dist = Math.sqrt(dx * dx + dy * dy);
      const glow = Math.exp(-dist * 3.2) * 0.55 + Math.exp(-dist * 14) * 0.8;
      red = lerp(red, pal.sun[0], clamp(glow, 0, 1));
      green = lerp(green, pal.sun[1], clamp(glow, 0, 1));
      blue = lerp(blue, pal.sun[2], clamp(glow, 0, 1));

      const d = densityAt(r, u, v);
      densitySum += d;
      if (d > 0.5) coverSum++;
      if (d > 0.003) {
        // Light: how much thinner the cloud is toward the sun.
        const sx = u + (r.sunX - u) * step * 4, sy = v + (r.sunY - v) * step * 4;
        const towardSun = densityAt(r, clamp(sx, 0, 1), clamp(sy, 0, 1));
        let light = clamp(0.52 + (d - towardSun) * 2.4 - d * 0.28, 0, 1);
        // Silver lining: bright rim where a thin edge faces the sun.
        const rim = clamp(d * (1 - d) * 4, 0, 1) * Math.exp(-dist * 2.2);
        light = clamp(light + rim * 0.55, 0, 1);
        const cr = lerp(pal.cloudShadow[0], pal.cloudLit[0], light);
        const cg = lerp(pal.cloudShadow[1], pal.cloudLit[1], light);
        const cb = lerp(pal.cloudShadow[2], pal.cloudLit[2], light);
        const alpha = clamp(d * 1.25, 0, 1);
        red = lerp(red, cr, alpha);
        green = lerp(green, cg, alpha);
        blue = lerp(blue, cb, alpha);
      }

      const i = (py * w + px) * 4;
      data[i] = red; data[i + 1] = green; data[i + 2] = blue; data[i + 3] = 255;
    }
  }

  let hash = 2166136261 >>> 0;
  for (let i = 0; i < data.length; i += 7) {
    hash ^= data[i];
    hash = Math.imul(hash, 16777619);
  }
  return {
    width: w, height: h, data,
    stats: {
      cloudCover: coverSum / (w * h),
      meanDensity: densitySum / (w * h),
      checksum: (hash >>> 0).toString(16).padStart(8, '0')
    }
  };
}

/* Binary PPM (P6) — readable by every image tool, no encoder needed. */
function toPPM(image) {
  const header = 'P6\n' + image.width + ' ' + image.height + '\n255\n';
  const out = new Uint8Array(header.length + image.width * image.height * 3);
  for (let i = 0; i < header.length; i++) out[i] = header.charCodeAt(i);
  let o = header.length;
  for (let i = 0; i < image.data.length; i += 4) {
    out[o++] = image.data[i]; out[o++] = image.data[i + 1]; out[o++] = image.data[i + 2];
  }
  return out;
}

/* Small SVG mosaic poster sampled from the same field. */
function toSVG(input, cols, rows) {
  const r = normalizeRecipe(input);
  cols = cols || 72; rows = rows || 40;
  const small = render(Object.assign({}, r, { width: cols, height: rows }));
  const cell = 10;
  let rects = '';
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const i = (y * cols + x) * 4;
      rects += '<rect x="' + x * cell + '" y="' + y * cell + '" width="' + cell + '" height="' + cell +
        '" fill="rgb(' + small.data[i] + ',' + small.data[i + 1] + ',' + small.data[i + 2] + ')"/>';
    }
  }
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + cols * cell + ' ' + rows * cell +
    '" width="' + cols * cell + '" height="' + rows * cell + '" role="img" aria-label="Procedural sky, seed ' +
    r.seed.replace(/[<>&"]/g, '') + '">' + rects + '</svg>\n';
}

function hex(rgb) {
  return '#' + rgb.map(c => Math.round(clamp(c, 0, 255)).toString(16).padStart(2, '0')).join('');
}

/* CSS gradient fallback that matches the palette (no clouds, just sky). */
function cssGradient(input) {
  const r = normalizeRecipe(input);
  const p = PALETTES[r.palette];
  return 'linear-gradient(180deg, ' + hex(p.skyTop) + ' 0%, ' + hex(p.skyMid) + ' 55%, ' + hex(p.horizon) + ' 100%)';
}

const api = {
  PALETTES, PRESETS, DEFAULTS,
  hashSeed, valueNoise, fbm, normalizeRecipe, presetRecipe,
  densityAt, render, toPPM, toSVG, cssGradient
};

if (typeof module !== 'undefined' && module.exports) module.exports = api;
if (typeof window !== 'undefined') window.CL4 = api;
