# The look

With no controller in use, KeyPad should look like stock Gboard. This file holds the numbers to match.

**Source:** screenshots of Gboard in portrait on the owner's phone, dark mode, 1080 × 2400 px, taken 25 December 2026, compared
with HeliBoard on the same screen. Measured from pixels. Items marked **unmeasured** need a screenshot first: ask the owner, don't guess.

## Design system: Material 3

The target is **Material 3** (Material You), which Gboard's colours and shapes follow. Where the measurements here and the Material 3 guidelines differ,
the measurements win: the goal is Gboard, not a textbook.

| Part | HeliBoard today | KeyPad |
| --- | --- | --- |
| Keys, toolbar, popups, emoji | Drawn by hand, with themes from Android 5's original Material Design (2014). They are the `lxx` files, and `#263238` is that era's Blue Grey | Still drawn by hand, using Material 3 colour roles, corner sizes and type |
| "Dynamic colors" theme | Wallpaper colours, but on tones Gboard doesn't use | The right Material 3 roles, listed below |
| Settings app | Already uses the Compose Material 3 library, but as plain full-width rows | Same library, with its large top bar and grouped cards |

- There is no switch to turn on. No library draws a keyboard, so `look` turns Material 3 roles into the colours and shapes the key-drawing code needs.
- Take roles from one place, `look`. No colour or corner size is written directly in drawing code.
- Keep typing surfaces as plain Views. Compose is fine for settings. Use it inside the keyboard window only if `capture.py jank` shows no cost.
- Upstream holds back some Compose versions to support Android 5. Raising the minimum version is the owner's decision, not a side effect.

## Capturing the rest

`python tools/keypad/capture.py tour` walks through every screen and saves, for each key, its position, size, corner radius, colours, tones and
letter height. Run on the source screenshot, it gives the same numbers as the tables below. See `SETUP.md`.

### Values you can't see

Use the APK only for a value that can't be measured on screen, such as a colour rule or an animation's length.

- Unpack **resources only**: `apktool d -s <gboard>.apk -o reference/gboard-res`. The `-s` leaves the code packed. Don't use JADX,
  Ghidra or Zword on it.
- Take single values (a colour role, a size, a duration) and write them here as numbers, marked "from resources".
- Copy no files: no XML, images, icons, fonts, sounds or text.
- Check each value against the screen. Apps can choose between several at run time, so the file may not be what is shown.
- It stays in `/reference/`. Nothing from it is committed.

## Colours

Gboard's dark colours in the screenshot fall on standard Material 3 tones.

| Part | Measured | Tone | Material 3 role |
| --- | --- | --- | --- |
| Keyboard and toolbar background | `#1F1F1F` | 12 | surface container |
| Letter keys, number keys, emoji key, space | `#393939` | 24 | surface bright |
| Shift, delete, ?123, comma, full stop, action key | `#474747` | 30 | surface variant |
| Letters and icons | `#E2E2E2` | 90 | on surface |
| Corner hints | `#C6C6C6` | 80 | on surface variant |
| Voice button circle | `#393939` | 24 | surface bright |

- The roles are inferred from the tones. This screenshot has no colour tint, so it can't show how Gboard uses the wallpaper colour.
- **Android 14 and newer:** use the system role colours (`android.R.color.system_surface_container_dark` and so on).
- **Android 12 and 13:** those don't exist, and `system_neutral1_800`/`_900` are tones 20 and 10, not 24 and 12. Work out
  the exact tone from the neutral palette. HeliBoard's `DynamicColors` uses 800/900, which is one reason it looks off.
- **Older than 12:** use the measured greys.
- **Unmeasured:** light mode, a tinted wallpaper theme, the action key in other fields, pressed keys, Shift on, Caps Lock.

## Shapes and spacing

Sizes are fractions of keyboard width (W), so they work on any screen.

| Part | px at W = 1080 | Fraction of W |
| --- | --- | --- |
| Side margin | 12 | 1.11% |
| Letter key width | 93 | 8.61% |
| Gap between keys | 14 | 1.30% |
| Key pitch (width + gap) | 107 | 9.91% |
| Shift, delete, ?123, action width | 146 | 13.5% |
| Space width | 414 | 38.3% |
| Number row key height | 110 | 10.2% |
| Letter key height | 118 | 10.9% |
| Bottom row key height | 124 | 11.5% |
| Gap, number row to letters | 21 | 1.9% |
| Gap, between other rows | 23 | 2.1% |
| Key corner radius | about 18 | about 1.7% |
| Voice button diameter | 89 | 8.2% |
| Toolbar height, top edge to number row | 137 | 12.7% |

- **?123 and the action key are full pills:** corner radius is half their height. All other keys use the small radius.
- **Keys are flat.** No shadow and no lighter or darker bottom edge. HeliBoard's bordered themes draw a 1 dp edge, which must go.
- **Row A–L** is centred: 9 keys, inset by half a pitch.
- In landscape, on the G2 or in the small panel, keep the corner radius, gap and glyph size in proportion to the **key**, not W.

## Type and icons

| Text | Gboard | HeliBoard |
| --- | --- | --- |
| Digit height | 52 px | 45 px |
| Lowercase x height | 37 px | 33 px |
| Lowercase k height | 48 px | 46 px |

- **Font:** Google Sans, or Google Sans Flex. Both are free under the SIL Open Font License. Bundle the smallest file that covers
  the supported languages and fall back to the system font for the rest. HeliBoard currently uses Roboto here.
- Regular weight for letters, medium for corner hints. Compare against the screenshot before settling.
- **Icons:** Material Symbols, rounded, outlined, matching the screenshot's weight: shift, backspace, search, emoji, mic, settings.

## Layout

- Bottom row: `?123`, comma, emoji, space, full stop, action. The emoji key is **on** by default, right of the comma.
- Number row on, as in the owner's Gboard, with a setting to hide it.
- Corner hints: `% \ | = [ ] < > { }`, then `@ # £ _ & - + ( )`, then `* " ' : ; ! ?`. The currency sign follows the language.
- Space has no label in this screenshot.
- **Empty field:** the toolbar shows six evenly spaced buttons, with voice last in a filled circle. No dividers and no arrow button.
- **While typing:** suggestions take the toolbar's place. **Unmeasured.**

- **No scrolling row.** HeliBoard packs up to eleven small icons into a strip that scrolls sideways and gets cut off in floating mode. KeyPad
  shows at most six, evenly spaced. Everything else lives in the menu.
- Icons whose feature can't be used in this field stay in place, dimmed to `#686868`.

Gboard's toolbar includes GIF, stickers and Translate, which need the internet. KeyPad keeps the same spacing and uses:

| Slot | Gboard | KeyPad |
| --- | --- | --- |
| 1 | Menu | Menu |
| 2 | Stickers | Clipboard |
| 3 | GIF | Undo |
| 4 | Translate | Floating |
| 5 | Settings | Settings |
| 6 | Voice | Voice, handed to an installed voice keyboard |

## Menu

The menu button (four squares) swaps the keys for a page of large tiles. The toolbar stays where it is, and the keyboard keeps its height.

| Part | px at W = 1080 | Colour |
| --- | --- | --- |
| Menu button while open | 89 px circle holding a cross | `#474747`, tone 30 |
| Tile | 465 × 147, full pill | `#393939`, tone 24 |
| Gap between tiles, both ways | 22 | |
| Left and right margin | 64 | |
| First tile below the keyboard's top edge | 180 | |
| Tile icon, from the tile's left edge | 50, about 60 wide | `#E2E2E2` |
| Tile label, from the tile's left edge | 148 | `#E2E2E2` |
| Page dots | 16 px, 32 apart, centred | current `#919191`, other `#585858` |
| Edit button, bottom right | 189 × 84 pill, outline only, pencil icon | `#919191` |

- Two columns, three rows, then swipe sideways to the next page.
- A tile with a **chevron** opens another panel. One without acts at once.
- **Unmeasured:** label size, pressed tile, a tile that is switched on, light mode, the edit screen, landscape and floating versions.

| Page | KeyPad tiles |
| --- | --- |
| 1 | One-handed · Text editing › · Floating · Split · Clipboard › · Theme › |
| 2 | Resize · Undo · Redo · Number pad · Emoji › · Autofill |

- "Controller ›" joins page 2 once a controller has been used on this device, never before.
- **Text editing** is a full panel with large buttons for arrows, select, select all, copy, cut and paste. It replaces the nine HeliBoard toolbar keys
  that do those jobs one at a time.
- Left out: Share, Scan text (needs a camera and text recognition), Translate, stickers, GIF.
- **Edit** (pencil): drag any tile to reorder it, or onto the toolbar to pin it there. This replaces HeliBoard's three "Select toolbar keys" lists.
  Keep those keys' actions and saved settings working underneath.

## Floating window

| Part | Measured | Colour |
| --- | --- | --- |
| Window corner radius | about 50 px | |
| Window | 855 × 626 and 876 × 699 px in the two captures | `#1F1F1F`, with a soft shadow |
| Bar to drag it by, bottom centre | 189 × 12 px, fully rounded | `#BCBCBC`, dimmed to `#8F8F8F` while resizing |
| Hide (chevron) and switch keyboard (globe) | Either side of the bar | `#C6C6C6` |
| Resize marks | Four curved strokes, 12 px thick, just outside each corner | `#FFB4AB` |
| Reset, only while resizing | 211 × 74 px pill, bottom right, icon and label | `#303030` |
| Exit target, only while dragging | 252 × 116 px pill, bottom centre of the screen | `#FFFFFF` |
| Hint above the target | 620 × 129 px bubble pointing at it | `#E2E2E2`, dark text |

- Keys, gaps, corners and letters shrink with the window, in proportion. HeliBoard squeezes them into narrow columns, with letters touching the key edges.
- **Limit the shape:** letter keys stay between 0.7 and 1.3 times as tall as they are wide. These limits are KeyPad's own; replace them if Gboard's
  are measured.
- The app behind dims slightly while the exit target shows.
- HeliBoard's square corners and its two unlabelled handles (arrow and dots) go.
- The G2's small panel is this same window.

## Settings app

Rounded cards on a plain background, one card per group.

| Part | px at W = 1080 | Colour |
| --- | --- | --- |
| Page background | | `#1F1F1F` |
| Row | 996 × 190, margins 42 | `#393939` |
| Gap between rows in a group | 5 | |
| Gap between groups | 73 | |
| Corners: outside of a group / between rows | 53 / 11 | |
| Back button | 105 px circle | `#353535` |
| Row label, from the screen's left edge | 222 | `#E2E2E2`, second line `#C6C6C6` |

- Large title that shrinks into the bar when scrolling. The standard Material 3 large top bar does this.
- Every HeliBoard settings row goes through `Preference` in `settings/preferences/Preference.kt`, and every page through `SearchSettingsScreen` in
  `settings/SearchScreen.kt`. Restyle those two and the whole app follows. Don't restyle page by page.
- Keep HeliBoard's settings search.

| Group | Pages |
| --- | --- |
| 1 | Languages · Preferences · Theme |
| 2 | Corrections and suggestions · Voice typing · Emoji |
| 3 | Clipboard · Menu and toolbar · Layout and size · Controller |
| 4 | Advanced (the rest of HeliBoard's options) · About |

## Feel and defaults

A fresh install should feel like Gboard without opening Settings. HeliBoard's defaults that need changing, in `Defaults.kt`:

| Setting | HeliBoard | KeyPad |
| --- | --- | --- |
| Vibrate on keypress (`PREF_VIBRATE_ON`) | Off | **On**, using the system keypress vibration, not a fixed length |
| Emoji key (`PREF_SHOW_EMOJI_KEY`) | Off | On |
| Number row (`PREF_SHOW_NUMBER_ROW`) | Off | On |
| Key borders (`PREF_THEME_KEY_BORDERS`) | Off | On |
| Style (`PREF_THEME_STYLE`) | Material | Stock |
| Glide typing (`PREF_GESTURE_INPUT`) | On, though it needs a library | Off and hidden |

- Vibration still stays off in Do Not Disturb, as HeliBoard already does.
- Controller presses use the same setting: a full tick when a key types, a lighter one as the highlight moves. Test this on the G2, whose
  motor may feel quite different from a phone's.
- Already on by default, keep them: automatic capitals, autocorrect, double-space full stop, slide on space to move the cursor.

## When a controller is used

Same keys, colours and type, plus:

- A highlight ring on the current key in the wallpaper accent colour, visible on every key colour.
- Small button badges on the keys they work: X on delete, Y on space, L2 on ?123, R2 on Shift, Start on the action key.
- Badges follow the controller type and the owner's button order. Inlay's `BadgePainter.kt` is the starting point.
- They appear on the first controller event and go on the next touch. Nothing else moves when they do.

## How to check it

1. Build, open the same field on the same phone, and capture it with `capture.py shot`, using the same name as the Gboard capture.
2. Run `capture.py compare`. Pass is "no differences over 2 px or 2 colour steps", apart from differences listed in this file.
3. Look at the difference picture it saves for anything the numbers miss, such as icons.
4. Automated: test the size maths and tones at 1080 × 2400 and 1920 × 1080.
5. Clear the app's data and check the defaults above on a fresh install, including haptics.
6. Last: the owner compares them side by side. Their verdict beats the numbers.
