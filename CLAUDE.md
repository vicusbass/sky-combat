# Sky combat — instructions for Claude Code

Arcade air-combat game in the browser. 13 real-world aircraft types (F-16, F/A-18, F-22, F-35, Su-27, MiG-29,
Typhoon, Rafale, Gripen, F-14, A-10, P-51D, Spitfire IX) with their armament, AI dogfights, ground strikes and
two worlds: a procedurally **generated** world (three.js, works offline) and a **real world** streamed by
**CesiumJS** (satellite imagery + 3D terrain via Cesium ion, like GeoFS).

The goal of this repo:

1. **Now:** run the game locally as a **macOS desktop app with Tauri v2**.
2. **Later:** deploy `web/` as an installable **PWA** (static hosting: GitHub Pages, Netlify, Cloudflare Pages or Fly.io).

The owner keeps the Cesium ion token in a git-ignored **`.env`** (`CESIUM_ION_TOKEN=…`, template in
`.env.example`). `scripts/gen-config.mjs` turns `.env` (or real env vars, for CI) into the git-ignored
**`web/config.js`** that the game reads; `npm run serve` / `dev` / `build` run it automatically.
Never print, commit or echo the token, and never write it anywhere except the generated `web/config.js`.
Note: the token still ships inside the web/desktop build (Cesium tokens are public by design); `.env` only
keeps it out of git. Real protection = restricting the token's allowed URLs in the ion dashboard.

---

## Layout

```
sky-combat/
  CLAUDE.md               ← this file
  README.md               ← short human readme
  package.json            ← npm scripts (config, serve, tauri dev, tauri build); add @tauri-apps/cli here
  .env.example            ← template; copy to .env (git-ignored) and set CESIUM_ION_TOKEN
  scripts/gen-config.mjs  ← .env / env vars → web/config.js
  .gitignore
  web/                    ← THE GAME. Static site = Tauri frontendDist = PWA root
    index.html            ← whole game in one file (HTML + CSS + JS module, ~97 KB)
    config.js             ← GENERATED from .env (git-ignored); the game reads window.SKY_CONFIG
    config.example.js     ← reference for the config.js format (not used at runtime)
    sw.js                 ← service worker (PWA offline cache; disabled inside Tauri)
    manifest.webmanifest  ← PWA manifest
    icons/                ← icon-192.png, icon-512.png, maskable-512.png (original artwork)
  src-tauri/              ← to be created by you (step 2 below)
```

## How the game code is organised (`web/index.html`)

Single ES-module script. three.js 0.160.0 is loaded through an import map from jsDelivr; CesiumJS 1.148.1 is
loaded **on demand** (only when the player picks "Real world") from the URL in `config.js`.

Sections, in order (search for the `// =====` banners):

- **renderer / world** — three.js renderer (`alpha:true` so Cesium can show underneath), sky dome, lights.
  - *Generated world* (`GEN`, `genGroup`): value-noise terrain 48×48 km, splat-shaded with procedural
    tileable canvas textures (grass, forest, farmland patchwork, rock, sand, snow), water with animated normal
    map, instanced trees/villages, cloud sprites. `GEN.groundH(x,z)` = exact height of the rendered mesh.
  - *Real world* (`REAL`, `PLACES`, `initReal`, `setWorld`): Cesium `Viewer` in `#cesium` behind the three.js
    canvas, with `useDefaultRenderLoop:false`; `syncCesium()` copies the three.js camera into Cesium each frame
    and calls `viewer.render()`. Local game frame = ENU tangent plane at the chosen place:
    **x = east, y = up, z = south** (heading 0° = −z). `l2e()` converts local → ECEF.
    Ground height for physics comes from height grids sampled with `sampleTerrain` (coarse 800 m grid over
    48 km), `sampleTerrainMostDetailed` (40 m grid around the enemy base, 60 m grid around the player,
    refreshed by `updateNear()`), minus Earth curvature (`realGroundH`). Without an ion token the globe is
    flat (EllipsoidTerrainProvider) and imagery is EOX Sentinel-2 cloudless.
  - `occluded(p)` hides enemies/targets behind terrain (three.js draws on top of Cesium, there is no shared
    depth buffer).
- **geometry helpers** — `tubeGeo` (fuselages), `surfGeo` (NACA-style lifting surfaces).
- **weapons** — `WSPEC` (ir, rad, agm, bomb, rkt), `weaponMesh()`.
- **aircraft roster** — `AC` array: dimensions, planform, tails, intakes, engines, guns, hard-points (`hp`),
  internal bays, real weapon names (`names`), performance (`perf`). `buildPlane(def, enemy)` builds the model.
- **particles / bullets** — GPU points systems `smoke`, `fire`; instanced tracer mesh.
- **ground targets** — `addGT`, `resetGround` (placed on `groundH` so they follow real terrain).
- **entities / flight model** — `makeEntity`, `fly()` (arcade fly-by-wire: rate command, g-limit, energy,
  gravity-coupled turning and stall).
- **weapons logic, AI, missiles** — lock-on, PN-ish guidance, flares/chaff, proximity fuses.
- **game flow** — `startGame()` (async: switches world first), waves, strike mission, free flight.
- **input** — touch stick, throttle slider, FIRE button, keyboard.
- **menu** — hangar cards, mission/skill/world/location chips. World chips only appear when
  `window.SKY_CONFIG` exists (i.e. not in the Claude-hosted copy).
- **HUD canvas** — boxes, lock circle, gun lead pipper, CCIP, radar, warnings.
- **loop** — `frame()` → `simStep(dt)` → `camUpdate()` → `syncCesium()` (real world) → three.js render.
- Test hooks: `window.__g` (`simStep(dt,n)`, `player`, `enemies`, `gtargets`, `launch`, `startGame` …).

**Keep it compatible with the Claude artifact copy**: the same `index.html` minus the PWA lines also runs as a
claude.ai artifact (no `config.js`, no service worker, CDN-only, no network fetches). Don't add features that
break when `window.SKY_CONFIG` is undefined.

---

## Detailed 3D models (Blender → glTF)

- An AC entry with `model:'models/<id>.glb'` gets a detailed glTF model on http(s)/tauri origins. If the file
  fails to load, the game falls back to the generated low-poly model. The claude.ai artifact always uses the
  generated one. Models so far: F-16C (`web/models/f16.glb`, source `blender/f16.blend`, texture `blender/f16_livery.png`) and
  Spitfire Mk IX (`web/models/spitfire.glb`, source `blender/spitfire.blend`, texture `blender/spit_livery.png`,
  generator `blender/spit_livery.py`). Each .blend has its build helpers in text blocks.
- `GLTFLoader.js` and its dependency `utils/BufferGeometryUtils.js` are vendored in
  `web/vendor/three/examples/jsm/` and listed in `SHELL` in `web/sw.js`. Keep them there if you re-vendor.
- Model conventions (`buildFromModel` / `animSurfaces` in `web/index.html` read these):
  - Axes: nose = +X, up = +Y, right wing = +Z. Units are metres. The origin is roughly at the CG.
  - Meshes are named freely. Material `F16_Canopy` is excluded from the enemy red tint.
  - Empties: `HP_<weapon>_<side>` is a hardpoint, with custom property `w` = ir | rad | bomb | rocket.
    `MUZZLE` is the gun, `EYE` is the cockpit camera, and `NOZZLE` is the afterburner flame (custom property
    `r` = radius).
  - Control surfaces: object `CS_<type>_<L|R>`, with custom properties `cs` (flap | lef | stab | rudder)
    and `side`. The object's origin is on the hinge line. Its local X axis is the hinge axis, and a positive
    rotation means trailing edge down / rudder left.
  - Propeller: an Empty named `PROP` (identity rotation, origin on the thrust axis) with the spinner and blades as
    children. The game spins it about its local X axis and adds a faint prop disc (radius = custom property `r`,
    default 1.6 m). Ailerons use `cs: ail` and elevators `cs: elev` (roll-only / pitch-only, unlike F-16 flaperons
    and stabilators).
  - Materials whose name contains `Canopy` or `Glass` are excluded from the enemy tint.
  - Export glTF with +Y up, "Custom Properties" (extras) on, and textures embedded.
- To add another aircraft: build it in Blender with the same conventions, export it to `web/models/<id>.glb`,
  add `model:` to its AC entry, add the file to `SHELL` and bump `VERSION`.

## Task list

Work through these in order. Ask the owner before anything destructive or before deploying.

### 1. Check prerequisites (macOS, Apple Silicon)

- `xcode-select -p` (Command Line Tools), `rustc --version`, `cargo --version` (rustup is installed in
  `~/.rustup`), `node --version` (≥ 18).
- If Rust is missing: `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh`.

### 2. Scaffold Tauri v2 around `web/`

```bash
npm install -D @tauri-apps/cli@^2
npx tauri init --help        # confirm the flag names for the installed version
npx tauri init --ci \
  --app-name "Sky combat" --window-title "Sky combat" \
  --frontend-dist ../web --dev-url http://localhost:1420 \
  --before-dev-command "npm run serve" --before-build-command "npm run config"
```

Then edit `src-tauri/tauri.conf.json`:

- `identifier`: `io.github.vicusbass.skycombat`. This is reverse-DNS of the owner's GitHub Pages domain, so it is
  unique and implies no one else's brand. Don't end it in `.app`, which Tauri warns clashes with the macOS bundle
  extension.
- `app.windows[0]`: `width 1280`, `height 800`, `minWidth 800`, `minHeight 500`, `resizable true`,
  `fullscreen false`, `title "Sky combat"`. Optional: add an F11/⌃⌘F fullscreen toggle later.
- `app.security.csp`: start with `null` (the game loads three.js from jsDelivr, fonts from Google,
  Cesium from jsDelivr and tiles from `*.cesium.com`, `assets.ion.cesium.com`, `api.cesium.com`,
  `*.virtualearth.net`, `tile.googleapis.com`, `tiles.maps.eox.at`). Once everything works, replace it with
  a real CSP that allows exactly those hosts plus `'self'`, `blob:` and `data:`, and `'unsafe-eval'` only if
  Cesium's workers need it.
- `bundle.icon`: generate from `web/icons/icon-512.png` with `npx tauri icon web/icons/icon-512.png`.
- `bundle.targets`: `["app", "dmg"]` for macOS.

No Rust code is needed beyond the generated template (no plugins, no IPC).

### 3. Make the web build Tauri-friendly

- The service worker is already skipped inside Tauri (`window.__TAURI_INTERNALS__` check at the bottom of
  `index.html`). Keep it that way.
- **Vendor three.js** so the desktop app starts offline: download `three@0.160.0` `build/three.module.js`
  and the three addons the game imports (`environments/RoomEnvironment.js`,
  `geometries/RoundedBoxGeometry.js` and their relative imports) into `web/vendor/three/`, and point the
  import map at `./vendor/three/…`. Do the same for the Google Fonts (Barlow, Barlow Condensed) or fall back
  to system fonts. Keep CesiumJS on the CDN (it is only used online and is ~30 MB).
- Also add the vendored files to `SHELL` in `web/sw.js` and bump `VERSION`.

### 4. Run and verify

```bash
npm run serve          # web only, http://localhost:1420
npm run dev            # Tauri window (runs serve automatically)
```

Checklist (desktop window and Chrome):

- Menu shows the hangar; preview jet orbits; all 13 aircraft cards open.
- Dogfight: enemies spawn, guns hit, IR + radar missiles lock (circle → "LOCK") and kill; flares decoy.
- Strike with A-10: Mavericks lock ground targets, bombs show CCIP, SAMs launch at you.
- Free flight: practice drones.
- **World → Real world (satellite)** with the token in `.env` (check `npm run config` prints "ion token set"): loading text on the Fly button,
  then real terrain + imagery; the jet sits correctly on the horizon (camera sync); ground targets sit on the
  terrain; flying into a mountain crashes you; credits bar visible at the bottom.
- No errors in the devtools console (Tauri: right-click → Inspect in dev builds).

Known risk areas to check first if real-world mode misbehaves:

- Cesium ion token **allowed URLs**: the Tauri origin is `tauri://localhost` (macOS) and dev is
  `http://localhost:1420`. Either leave the token unrestricted for local use or add both.
- `syncCesium()`: three.js fov is vertical, Cesium `PerspectiveFrustum.fov` is the larger dimension —
  already converted; if the horizon looks offset, check this and `v.resize()`.
- Height grids: if collisions feel wrong near the player, increase the near-grid density in `updateNear()`
  or call `globe.getHeight()` as a first source.
- Performance: two WebGL contexts (Cesium + three.js). On weak GPUs raise
  `scene.globe.maximumScreenSpaceError` or lower `renderer.setPixelRatio`.

Headless testing that worked during development: Playwright + Chromium with
`--use-gl=angle --use-angle=swiftshader`, serving the folder over HTTP, driving the game through
`window.__g.simStep(1/60, n)` to fast-forward physics.

Desktop setup notes (done; keep these in mind when changing things):

- The import map is created by a small inline script in `<head>`. With `window.SKY_CONFIG` it points at
  `./vendor/three/…` and `vendor/fonts/fonts.css`; without it (the artifact copy) it uses jsDelivr and Google
  Fonts.
- The CSP in `src-tauri/tauri.conf.json` allows that generated import map by its **sha256 hash**. If you change
  the import map entries, recompute the hash of the exact `JSON.stringify(...)` text and update `script-src`.
  Tauri hashes the static inline scripts itself.
- `'unsafe-eval'` is required: `Cesium.js` evaluates a string when the Viewer starts, and real-world mode fails
  without it. `style-src` is excluded from Tauri's nonce injection (`dangerousDisableAssetCspModification`)
  because the menu sets inline `style=` attributes through `innerHTML`.
- `#credits` is the Cesium `creditContainer`. Cesium's own `.cesium-widget-credits` is absolutely positioned, so
  it is reset to `position:static` inside the bar. Without that, `overflow:hidden` clips the credits to 2 px.

### 5. Build the desktop app

```bash
npm run build          # → src-tauri/target/release/bundle/macos/Sky combat.app and dmg/
```

Unsigned builds open with right-click → Open the first time. Signing/notarisation needs an Apple
Developer ID (ask the owner).

### 6. Later: deploy the web/PWA version (ask before deploying)

- `web/` is the whole site. It must be served over HTTPS for the service worker and install prompt.
- The token is public once deployed (normal for Cesium): create a **separate** ion token restricted to the
  production URL, store it as a CI secret named `CESIUM_ION_TOKEN`, and run `npm run config` in the deploy
  job before publishing `web/` (the script prefers real env vars over `.env`). The repo never contains it.
- Options: GitHub Pages (Actions workflow publishing `web/`), Netlify/Cloudflare Pages (publish dir `web`),
  or Fly.io (the owner has `flyctl`; a tiny nginx or `caddy file-server` image serving `web/`).
- After deploying: check Lighthouse → PWA installable, offline start in generated world, credits visible.

---

## Licences and attributions (don't remove)

- CesiumJS: Apache 2.0. three.js: MIT.
- Cesium ion assets (World Terrain, Bing Maps Aerial, Google Photorealistic 3D Tiles) follow ion's terms;
  their on-screen credits must stay visible (the `#credits` bar).
- EOX Sentinel-2 cloudless (used without a token): 2018+ layers are CC BY-NC-SA 4.0 (non-commercial);
  `s2cloudless_3857` (2016) is CC BY 4.0. The credit text must match the layer year (`s2Credit`).
- Aircraft are generic simplified models: keep them free of national insignia and manufacturer logos.

## Ideas backlog (only when asked)

Gamepad support, sound (engine, guns, missile warning), runway takeoff/landing in combat mode, more
locations, multiplayer, depth-correct compositing of three.js over Cesium (render three.js objects as Cesium
primitives or share depth), vendored Cesium for a fully offline desktop build.
