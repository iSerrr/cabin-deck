# Architecture

What exists today and the decisions that hold it together. `PRD.md` (Ukrainian) is the product
source of truth; this file is the technical map a spec must fit. Change it only through a spec or an
ADR in `docs/decisions/`.

## Components

```
Tablet browser ──WS /ws──────────► server.py ──pyvjoy──► vJoy driver ──► ATS / ETS2
 (static/index.html, v3.html)        │   ▲
                                     │   ├── truck-telemetry (SCS SDK shared memory)
                                     │   └── pyserial ◄── Arduino Leonardo (turn-signal stalk, USB serial)
Phone / tablet ──WS /ws/dash──────►  │
 (dash/index.html :8701,             │
  dash/v2.html    :8702)             ├── config.json (layout, validated at start)
                                     └── logs/cab_deck.log (rotating)
Console (Electron, overlay/) ── spawns server.py, polls /api/health, POST /api/shutdown (this PC only)
   └── overlay window ── loads http://127.0.0.1:8702/?shape=1 in a transparent window
```

| Component | Path | Runs on | Started by |
| --- | --- | --- | --- |
| Server | `server.py` | Windows gaming PC (macOS: `--dry-run`) | the console (`console.bat`), or `run.bat` as a fallback |
| Panel | `static/index.html`, `static/v3.html` | tablet browser (Android Chrome) | the server serves it on `:8000` |
| Dash | `dash/index.html` (v1), `dash/v2.html` (v2, WebGL2) | phone, tablet or the overlay | the server serves them on `:8701` / `:8702` |
| Console + overlay | `overlay/` (`main.js`, `server-control.js`, `console.html`) | Windows gaming PC | `console.bat` (npm install when needed, then the app) |

## Server

One Python process, FastAPI + uvicorn, three listening sockets (`--port` 8000, `--dash-port` 8701,
`--dash2-port` 8702) on `0.0.0.0`. Everything runs on one asyncio loop: WebSocket handlers, the
telemetry loop, the dash loop, per-client outboxes (a slow client cannot stall the others) and a
performance watchdog.

- **Input.** The panel sends `{"id": "cab_deck_btn_NNN", "event": "down" | "up"}`; the server maps
  the ID to vJoy button `NNN` through the validated config and never accepts a raw number or key.
  `tap` buttons release after `tap_ms`; `hold` buttons release on `up` or after `hold_timeout_s`;
  `switch` controls step through positions with `switch_gap_ms`. On disconnect the client's held
  buttons are released; `release_all` runs on shutdown.
- **Telemetry.** On Windows, `truck-telemetry` reads the SCS SDK shared memory; the server turns it
  into indicators, switch positions, navigation, the delivery plan and the dash state, and pushes
  them to panels and dashes.
- **Stalk.** A turn-signal lever on an Arduino (fixed firmware, USB `2341:8036`) prints its position
  on a serial port. One reader thread finds the port, reads it and reconnects; it only posts lines to
  the loop. On a debounced change of position the server taps the existing blinker controls
  (`stalk.left` / `stalk.right` in the config) through the same tap path as the panel, after a fresh
  telemetry read: a blinker already in the wanted state is not toggled, and one correction follows if
  the game did not obey. The first position after a start or reconnect, the firmware's `CHECK` /
  `RETURN TO CENTER` states, silence and disconnects never press anything. The lever's state goes to
  panels in the `state` message (`stalk`) and to `/api/health`.
- **Diagnostics.** `GET /api/health` (input mode, pressed buttons, clients, game state, commit,
  uptime, last error, performance) and `GET /api/logs?lines=N`. Panels report their JS errors as
  `client_error`.
- **Dry run.** `--dry-run` replaces vJoy with logging and telemetry with nothing; it is how the
  server runs on macOS and in the gates.

## Console and overlay

An Electron app without a build step ("Cab Deck Console", spec E1.1). The console window (a local
page with its own preload; process-control IPC only from that window) starts `server.py` from
`.venv` as a child process or attaches to one already running, shows health, the log tail and QR
codes, and stops the server through `POST /api/shutdown` (loopback, `X-Cab-Deck-Console: 1`, no
`Origin`), falling back to a kill after 8 s; the server resets every vJoy button when it starts.
The second window is the overlay: one transparent, frameless, always-on-top, click-through window
showing dash v2 from `127.0.0.1:8702`; it retries while the server is down. Hotkeys: Ctrl+Shift+F9
show/hide, Ctrl+Shift+F10 edit mode (drag, resize, nudge). Position and options live in
`overlay/overlay.json` (local, git-ignored).

## Decisions

- **vJoy, not keyboard emulation:** the game sees a separate controller; no conflict with the
  keyboard (PRD, "Архітектура").
- **No build step, no framework** for pages and the overlay: one HTML file per page, plain JS; three.js
  and similar libraries only from a pinned CDN URL.
- **LAN only, no auth, no HTTPS, no database** in the pilot. Consequence: any route that controls the
  PC (processes, git, files) must answer to `127.0.0.1` only.
- **Overlay over a game mod:** the game's UI cannot reproduce live dials and bloom (PRD, stage 5).
- **The gaming PC deploys itself** by pulling `main`: the console's Update button (spec E1.2: graceful
  stop, `git pull --ff-only`, venv and pip when needed, relaunch, or a `console.bat update` handover
  when the console's npm packages changed; the outcome survives the relaunch in
  `logs/console-update.json`), or `run.bat` as a fallback. There is no CI and no stage.

- **The stalk is read over Serial, not as a HID joystick:** only the serial stream carries the ADC
  value and the firmware's diagnostic states, and `pyserial` finds the port by USB ids on Windows and
  macOS alike. The Arduino's own joystick buttons must stay unbound in the game.

## Phases

Stages 1–5 of `PRD.md` (panel, game feedback, pneumatics and pages, the Alpha Gen dash, the overlay)
are built; open acceptance items are tracked there. New work is planned in [`backlog.md`](backlog.md).

## Marked for removal

None.
