# How it should behave

`LOOK.md` covers how KeyPad looks when still. This covers how it moves and responds. The aim is that someone used to Gboard feels at
home, and that nothing stutters, jumps or fires by accident.

Everything about Gboard here comes from **watching it**, never from its code. Record it with `tools/keypad/capture.py video`,
step through frame by frame, and write the number down. "Unmeasured" means nobody has done that yet: don't guess, ask for a recording.

## Movement and response

HeliBoard values are from its source at 4.3-beta2.

| Behaviour | HeliBoard | Gboard |
| --- | --- | --- |
| Key popup on press | Appears and disappears instantly, no animation | Unmeasured: shape, size, timing, does it fade |
| Key colour while pressed | Changes with the theme | Unmeasured: colour, ripple or not, fade-out |
| Long press | 300 ms | Unmeasured |
| Accents popup | Appears instantly | Unmeasured: shape, how the choice is highlighted, timing |
| Hold delete | Starts after 400 ms, then every 50 ms | Unmeasured: does it speed up, when does it take whole words |
| Slide on space to move the cursor | Starts after 10 dp of movement | Unmeasured: distance, speed, does it dim the keys |
| Slide from delete | Selects, then deletes on release | Unmeasured |
| Letters to symbols and back | Instant swap | Unmeasured |
| Opening emoji, clipboard, text editing | Instant swap | Unmeasured |
| Opening and closing the menu | Has no menu | Unmeasured: how tiles arrive, how the button becomes a cross |
| Swiping between menu pages | Has no menu | Unmeasured |
| Toolbar to suggestions while typing | Arrow button switches them | Unmeasured |
| New suggestions | Refreshed after 100 ms | Unmeasured: does the text fade or jump |
| Double-space full stop | Second space within 1,100 ms | Unmeasured |
| Keyboard opening and closing | Android's standard slide | Unmeasured |

## Known rough edges in HeliBoard

- **Space bar slips.** 10 dp is a small thumb movement, so a quick space can become a cursor move. It is a common complaint. Try a larger
  starting distance, and ignore the first part of the movement, so the cursor doesn't jump when it starts.
- **Nothing eases.** Popups and panel changes happen in one frame, which reads as abrupt next to Gboard.
- **Autocorrect is pushy.** Also a common complaint: it changes words that were right, and splits words it doesn't know. See below.
- **Settings are buried.** Split is under Appearance, and floating is a hidden toolbar button.

Reported by the owner:

- [ ] The toolbar is a cramped, scrolling row of icons. Wanted: Gboard's toolbar and menu
- [ ] Menus and settings look dated
- [ ] The floating keyboard looks wrong and distorts
- [ ] Resizing it isn't smooth, and has no haptics
- [ ] No drag-to-dock, no haptics when docking
- [ ] Haptics only on key presses, not on the rest of the keyboard

## Floating, resizing and docking

What HeliBoard does (`FloatingKeyboardUtils.kt`): no haptics and no animation anywhere. While resizing it saves the size and **rebuilds the whole
keyboard on every finger movement**, which is why it stutters. The finger and the edge also move at different speeds.

What KeyPad does:

- **Drag** by the bar. The window stays exactly under the finger.
- **Dock** by dragging to the target at the bottom, which appears when the drag starts. Near it, the window shows it is about to dock, with a
  haptic. Letting go there animates the window into the docked keyboard. Moving away again cancels, with a haptic.
- **Resize** from any corner, following the finger one to one. During the drag, only scale the picture already drawn. Rebuild the keyboard **once**, on
  release, and swap it in without a visible jump. Save the size then, not before.
- At the smallest and largest size it stops, with one haptic. No repeat while held there.
- **Reset** animates back to the default size.
- Dragging never leaves the window partly off screen. After rotating, it moves back into view.
- Timing and easing are **unmeasured**: record `floating-drag`, `floating-dock` and `floating-resize` with `capture.py video`.

## Haptics

Every action that Gboard marks with a vibration gets the same one here. Android logs each vibration with the app that asked for it, so this can be
copied exactly: run `capture.py haptics` with Gboard, then with KeyPad.

HeliBoard has three kinds (`HapticEvent.kt`): key press, long press, and a tick when sliding the cursor or deleting. Anything not in this table that vibrates in
Gboard should be added.

| Action | HeliBoard | Gboard | Until recorded |
| --- | --- | --- | --- |
| Key press | Yes | Unrecorded | `KEYBOARD_TAP` |
| Long press opens accents | Yes | Unrecorded | `LONG_PRESS` |
| Moving between accents | None | Unrecorded | `SEGMENT_TICK` |
| Hold delete, each repeat | Yes | Unrecorded | `KEYBOARD_TAP` |
| Cursor slide, each character | Yes | Unrecorded | `CLOCK_TICK` |
| Toolbar button, menu tile | Yes, no menu | Unrecorded | `KEYBOARD_TAP` |
| Picking up a tile or the window | None | Unrecorded | `DRAG_START` |
| Reaching / leaving the dock target | None | Unrecorded | `GESTURE_THRESHOLD_ACTIVATE` / `_DEACTIVATE` |
| Docked, or tile dropped | None | Unrecorded | `CONFIRM` |
| Resize reaches a limit | None | Unrecorded | `REJECT` |
| Turning a tile on / off | None | Unrecorded | `TOGGLE_ON` / `TOGGLE_OFF` |
| Controller highlight moves | None | Not in Gboard | `CLOCK_TICK` |

- Match Gboard's **silences** too. If it plays nothing for an action, KeyPad plays nothing.
- One setting switches all of it. A second slider sets key press strength only.
- Many of these constants need Android 14 (`DRAG_START`, `SEGMENT_TICK`, `TOGGLE_*`, `GESTURE_THRESHOLD_*`) or 11 (`CONFIRM`, `REJECT`). On older versions use
  `CLOCK_TICK` or `LONG_PRESS`.
- Play it on the frame the thing happens, never after the animation.
- Phones and handhelds have very different motors. Check both, and prefer Android's constants over fixed lengths, so each device uses its own tuning.

## Autocorrect

Gboard's language model can't be copied, so the target is not "the same words" but "wrong less often than HeliBoard".

1. Collect real examples first: what was typed, what it became, what was wanted. Aim for 50, including names and slang.
2. Turn them into a test that scores any setting, next to `SuggestTest`.
3. Tune what exists before changing any algorithm: `PREF_AUTO_CORRECT_CONFIDENCE` (0.24), and when it may split a word.
4. A change ships only if it fixes more examples than it breaks. HeliBoard's own tests must still pass.

## Smoothness

Measure, don't argue. `tools/keypad/capture.py jank typing` counts late frames while you type.

- Run it three times each on Gboard, HeliBoard and KeyPad, same device, same phrases. Restart the keyboard in between.
- **Target:** KeyPad has no more late frames than Gboard on the G2 and on the phone.
- No allocations while drawing a key, and no reloading the keyboard when a key press only changes its state.
- Test release builds. Debug builds are slower and will mislead you.

## Rules for animation

- The key press itself is never delayed. Text, sound and vibration happen on the first frame; animation follows.
- Fast typing must interrupt an animation, never queue behind it.
- Respect Android's "Remove animations" setting.
- Anything that adds delay to typing is a bug, even if it looks better.
