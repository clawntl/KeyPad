# Plan

KeyPad = HeliBoard, with a stock Gboard look and feel, and Inlay-style controller typing.

Phases run in order. Each ends with a check on a real device, and the next one doesn't start until it passes.
**(device)** marks checks only the owner can do.

## Three layouts, one look

| Layout | When | Target |
| --- | --- | --- |
| **Docked** | Portrait, and any screen where split won't fit | Same as Gboard, full width |
| **Large split** | Landscape, using touch | Keys at least 7 mm wide and high; middle shows the app and passes taps through |
| **Small panel** | Landscape, using a controller | Covers at most 15% of the screen; can be moved |

On the G2 (121.8 × 68.5 mm) that means split keys of 120 × 112 px and panel keys of 76 × 68 px, before gaps.

- Touch switches to the large layout and the controller switches to the small panel.
- The first tap types its key **before** the size changes. Never change size while a finger is down.
- L3 switches by hand. A setting locks one layout.

## Controls

Named by Xbox position: A bottom, B right, X left, Y top.

| Control | Action | Hold |
| --- | --- | --- |
| D-pad or left stick | Move the highlight | Repeats |
| A | Type the highlighted key | Accents and alternates |
| X | Delete | Repeats, then whole words |
| Y | Space | |
| B | Close the keyboard | |
| L1 / R1 | Move the text cursor | Repeats |
| L2 | Symbols | Symbols until released |
| R2 | Shift; double-tap for Caps Lock | Capitals until released |
| Right stick | Move the text cursor, faster when pushed further | |
| R3 | Accept the first suggestion | |
| L3 | Switch layout | |
| Start | Enter, Search or Send | |
| Select | Jump to the toolbar | |

Up from the top row reaches the suggestions or toolbar. First run asks for one press of each face button, so Nintendo and Xbox label orders both work.

---

## Phase 0: Baseline

- [ ] Tools installed as in `SETUP.md`
- [ ] **(device)** `capture.py tour` with Gboard, on the phone and on the G2
- [ ] **(device)** `capture.py video` with Gboard, one for each unmeasured row in `BEHAVIOUR.md`
- [ ] **(device)** `capture.py haptics` with Gboard, on the phone and on the G2
- [ ] **(device)** `capture.py jank typing` on Gboard and HeliBoard, three runs each
- [ ] **(device)** G2 details: `adb shell wm density`, `adb shell dumpsys input`, `adb shell getevent -lp`, repeated in each Controller Style and L2/R2 Mode in Handheld Settings
- [ ] **(device)** Type the ten phrases below on LeanKeyboard, Inlay and Gboard; note time and errors
- [ ] Fill the **unmeasured** items in `LOOK.md` and `BEHAVIOUR.md` from the captures

Phase 1 can start before this is finished. Phase 2 needs the phone captures, phase 4 the videos and haptics, and phase 5 the G2 details.

## Phase 1: A separate app

- [ ] Application ID `io.github.clawntl.keypad`, app name KeyPad, APK file name, a new icon
- [ ] Change both provider authorities (`clip_provider.xml`, `gesture_data.xml`, main and debug), or it can't install beside HeliBoard
- [ ] Glide typing off and its settings hidden; the `nouserlib` build type already blocks loading the library
- [ ] README: what KeyPad is, credit to HeliBoard, Inlay and AOSP, GPL-3.0
- [ ] GitHub Actions: unit tests and a debug APK on every pull request (Actions must be enabled once in the fork)
- [ ] Package layout from `AGENTS.md`

**Done when**
- [ ] Unit tests pass in CI and it produces an installable APK
- [ ] **(device)** Installs beside HeliBoard and Inlay on the phone and the G2, and types by touch on both

## Phase 2: Stock Gboard look

Makes KeyPad a good everyday phone keyboard before any controller work.

- [ ] A new theme style, **Stock**, as its own entry in `KeyboardTheme`; default on, with borders on and system day/night
- [ ] Colours by Material 3 role, with the Android 12–13 and older fallbacks
- [ ] Flat keys, small radius, pill-shaped `?123` and action keys
- [ ] Sizes from `LOOK.md`: per-row heights, gaps, margins
- [ ] Bundled font with its licence, matched glyph sizes, corner hints
- [ ] Rounded icons
- [ ] Defaults from the "Feel and defaults" table in `LOOK.md`: haptics, emoji key and number row on from a fresh install
- [ ] Same look for symbols pages, emoji panel, clipboard, long-press popups and key previews
- [ ] Floating window: rounded, in proportion, one bar to drag it by
- [ ] Tests for sizes and tones

**Done when**
- [ ] `capture.py compare` against Gboard shows only the differences listed in `LOOK.md`, in dark and light mode
- [ ] **(device)** The owner uses it on the phone for two days and has no "that's not Gboard" list left

## Phase 3: Toolbar, menu and settings

- [ ] Toolbar: six even buttons, voice in a circle, no dividers, no scrolling
- [ ] Menu: tiles, pages, chevrons and the open and close state, from `LOOK.md`
- [ ] Text editing panel
- [ ] Editing: drag to reorder tiles and pin them to the toolbar, with old toolbar settings carried over
- [ ] One-handed, floating, split and resize start from the menu
- [ ] Settings app restyled through `Preference` and `SearchSettingsScreen`, and regrouped
- [ ] Search still finds every setting that existed before; test this

**Done when**
- [ ] `capture.py compare` on both menu pages shows only the differences listed in `LOOK.md`
- [ ] **(device)** Everything the old toolbar could do can still be reached, in two taps or fewer
- [ ] **(device)** The owner is happy with the toolbar, menu and settings on the phone and the G2

## Phase 4: Gboard feel

- [ ] Key popup, pressed state, accents popup and panel changes, timed from the videos
- [ ] Space bar: a larger distance before the cursor moves, with no jump when it starts
- [ ] Delete: speed-up and whole words, matched to Gboard
- [ ] Suggestions replace the toolbar while typing, without a jump
- [ ] Autocorrect: test set of real examples, then tuning, as in `BEHAVIOUR.md`
- [ ] Floating: smooth drag, drag to dock, one-to-one resize from any corner, reset
- [ ] Haptics matched to the recordings, for every action in the `BEHAVIOUR.md` table
- [ ] Late frames measured on a release build and fixed

**Done when**
- [ ] Every row in `BEHAVIOUR.md` has a measured Gboard value and a decision
- [ ] `capture.py haptics` gives the same vibrations for KeyPad as for Gboard, action by action
- [ ] Tests show that a whole resize drag rebuilds the keyboard exactly once
- [ ] The autocorrect test set scores better than HeliBoard's defaults
- [ ] **(device)** `capture.py jank` shows no more late frames than Gboard, on the phone and the G2, while typing and while resizing
- [ ] **(device)** The owner's list of rough edges in `BEHAVIOUR.md` is empty after two days of use

## Phase 5: Controller typing

- [ ] `controller.input`: buttons, hat, sticks and triggers to actions, adapted from Inlay's `GridKeyboardService`, `InputHelpers` and `FaceButtons`
- [ ] `controller.nav`: next key by position, remembering the column across wide keys
- [ ] Highlight ring and button badges, shown only while a controller is in use
- [ ] Haptics for controller typing: a full tick to type, a lighter one to move
- [ ] Hooks in `LatinIME`: motion events, key events, always show the keyboard, clean release on close
- [ ] The control map above, plus face button setup
- [ ] Replay tests from recorded G2 events

Tests: every key on every layout is reachable with no dead ends; a tap inside one batched event counts; one trigger pull is one press even when sent
twice; closing or disconnecting mid-hold leaves nothing repeating.

**Done when**
- [ ] **(device)** All ten phrases typed on the G2 without touching the screen, with no lost or doubled presses
- [ ] **(device)** The app underneath never reacts, and game controls work the moment the keyboard closes
- [ ] **(device)** With no controller, the phone still looks and behaves exactly as it did in phase 4

## Phase 6: Layouts that switch

- [ ] Large split, built on HeliBoard's split mode, and the small panel, built on phase 4's floating window
- [ ] Automatic switching with the rules above, L3, and the lock setting
- [ ] Panel position remembered per screen; moved, resized and docked by controller, with the same haptics

**Done when**
- [ ] Tests confirm 7 mm keys and 15% coverage at 1920 × 1080
- [ ] **(device)** No wrong key typed when the layout changes, over a normal day of use

## Phase 7: Everything by controller

- [ ] Suggestions, toolbar, menu, text editing, emoji (with search and categories), clipboard, symbols, accents popup, cursor and selection
- [ ] Settings usable by controller

**Done when**
- [ ] **(device)** Each one can be opened, used and closed without touching the screen

## Phase 8: More devices and release

- [ ] Optional dual-stick mode: each stick moves a cursor on its half, L2/R2 type
- [ ] 4:3, small and vertical handhelds; a phone with a Bluetooth controller
- [ ] Signed release APK, changelog, GitHub release

**Done when**
- [ ] **(device)** Faster than LeanKeyboard on the ten phrases by controller, and as fast as Gboard by touch
- [ ] **(device)** Works on at least two devices besides the G2 and the phone

---

## The ten phrases

1. The quick brown fox jumps over the lazy dog.
2. See you at 7:30, don't be late!
3. github.com/clawntl/KeyPad
4. player.one+test@example.com
5. Tr0ub4dor&3_xK
6. Shin Megami Tensei: Strange Journey
7. Is it £12.99 or €14.50?
8. Pokémon café, naïve résumé
9. (a + b) * [c - d] = 100%
10. brb, grabbing a drink 😀 back in 5

## Where to test on each release

| Where | Check |
| --- | --- |
| Launcher and Play Store search | Opens, types, Start searches |
| Wi-Fi password | Nothing suggested or learned |
| Chrome address bar and a web form | Page doesn't scroll or go back |
| A chat app | Emoji, autocorrect, multi-line, Send |
| An emulator and a streaming app | Controls return at once on close |
| Every controller style and trigger mode | No swapped or doubled presses |
| Sleep, wake, rotate, dock to a TV | Layout and position survive |

## Risks

| Risk | Response |
| --- | --- |
| HeliBoard's internals are being rewritten in Kotlin | Small marked hooks; merge at release tags only |
| Gboard changes its look | `LOOK.md` is dated; update the numbers, not the code around them |
| Some apps draw their own keyboard or take buttons first | The first can't be fixed; an optional accessibility service may help the second |
| Developer verification goes global from 2027 | `adb install` is exempt; a public release needs a developer account |
| Look-alike concerns | Own name and icon, open fonts and icons, measured from the screen, no Gboard code or files |
