# The look

With no controller in use, KeyPad should look like stock Gboard. This file holds the numbers to match.

**Source:** a screenshot of Gboard in portrait on the owner's phone, dark mode, 1080 × 2400 px, taken 25 December 2026, compared
with HeliBoard on the same screen. Measured from pixels. Items marked **unmeasured** need a screenshot first: ask the owner, don't guess.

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

Gboard's toolbar includes GIF, stickers and Translate, which need the internet. KeyPad keeps the same spacing and uses:

| Slot | Gboard | KeyPad |
| --- | --- | --- |
| 1 | Menu | Menu |
| 2 | Stickers | Clipboard |
| 3 | GIF | Undo |
| 4 | Translate | Resize or floating |
| 5 | Settings | Settings |
| 6 | Voice | Voice, handed to an installed voice keyboard |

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
