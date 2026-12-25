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
| Opening emoji, clipboard, menu | Instant swap | Unmeasured |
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
- **The owner's own list:** add to this as things come up in daily use.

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
