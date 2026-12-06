# Sky combat

Arcade air combat with 13 real-world aircraft types and their armament, in a generated world or over real
satellite terrain (CesiumJS).

## Quick start

```bash
npm run serve        # play in the browser at http://localhost:1420
```

Desktop app (Tauri v2, needs Rust ≥ 1.92 and the Xcode Command Line Tools):

```bash
npm install          # Tauri CLI
npm run dev          # desktop window (starts the web server itself)
npm run build        # src-tauri/target/release/bundle/macos/Sky combat.app and bundle/dmg/*.dmg
```

The build is unsigned: open it the first time with right-click → Open. Deployment steps are in **CLAUDE.md**.

three.js and the Barlow fonts are vendored in `web/vendor/`, so the generated world starts offline. Real-world
mode still loads CesiumJS and map tiles from the network.

## Real-world mode

1. Get a free token at https://ion.cesium.com → Access Tokens.
2. `cp .env.example .env` and set `CESIUM_ION_TOKEN=...` (`.env` is git-ignored).
   `npm run serve` / `dev` / `build` generate `web/config.js` from it automatically.
3. In the game menu: World → Real world (satellite) → pick a location → Fly.

## Controls

Stick or arrow keys to fly · FIRE / Space · WPN / Q weapon · TGT / T target · FLARE / F · VIEW / C ·
throttle slider or W/S (top 5 % = afterburner) · Esc menu.
