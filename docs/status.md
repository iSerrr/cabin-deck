# Status

## Done

- Turn-signal stalk (Opel lever on an Arduino Leonardo, PRD stage 7): the server reads it over Serial, taps vJoy 3 / 4 on a change of position after checking telemetry, and v3 SETUP has a STALK diagnostics card. New dependency: `pyserial`. Owner's gaming-PC checks pending.
- v3 panel: gearbox rockers (PR 13) and cruise control (vJoy 26 on/off, 27 resume, 28 / 29 hold for − / +, set speed from telemetry). v3 reloads after an update. Owner's gaming-PC checks pending.
- Gearbox on the panel: RANGE and SPLIT as telemetry-synced toggles (vJoy 24 = Shifter Toggle 1, 25 = Shifter Toggle 2; 26-27 free). Owner's gaming-PC check pending.
- Review notes on E1.1 and E1.2 fixed (PRs 5 and 8).

- Stages 1–5 of `PRD.md` (open acceptance items are listed there).
- Orchestration canon 1.1.0 adopted (levels S/M/L, `executor`, `scripts/gates`).
- E1.1 Control console (server shutdown route, health addresses, vJoy reset; Cab Deck Console app, `console.bat`). Owner's gaming-PC checks AC13–AC19 pending.
- E1.2 Console update (Update button: graceful stop, `git pull --ff-only`, venv/pip, relaunch or `console.bat update` handover for npm changes). Owner's gaming-PC checks AC14–AC18 pending.

## In flight

- Nothing. E1 Control console is done.

## Next

- The owner's checks on the gaming PC for E1.1 and E1.2, and for the gearbox (bind vJoy 24 / 25 to Shifter Toggle 1 / 2 in ATS, check that a tap on the selected position does nothing and the halves follow the game), and for cruise control on v3 (bind vJoy 26-29 in ATS), and for the turn-signal stalk (unbind the Arduino's own joystick buttons in ATS, check SETUP → STALK, move the lever, replug the USB).

## Blocked / needs human

None.

## Known failures

None known.
