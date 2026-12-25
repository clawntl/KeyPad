# KeyPad: instructions for coding agents

KeyPad is an Android keyboard for gaming handhelds and phones. It is a fork of
[HeliBoard](https://github.com/HeliBorg/HeliBoard) with two additions:

1. **A stock Gboard look by default.** With no controller in use, someone who knows Gboard should
   notice no difference in shape, colour, spacing or type.
2. **Full controller typing**, based on [Inlay](https://github.com/dakingeman/inlay).

Main device: Retroid Pocket G2 (Android 15, 5.5", 1920 × 1080, landscape). It must also work well as an
everyday keyboard on a normal phone, and on other Android handhelds.

Read before starting work:

- `docs/PLAN.md`: phases, and what "done" means for each. Work on one phase at a time.
- `docs/LOOK.md`: the measured look. Use its numbers. Do not style by eye.
- `docs/BEHAVIOUR.md`: how it should move and respond, and HeliBoard's rough edges.
- `docs/SETUP.md`: tools, devices and emulators.

## Rules that are easy to break

- **Stock look first.** Button badges, the highlight and anything else about controllers appear only after
  a controller event, and disappear on the next touch. Never show them to someone typing by touch.
- **No swipe (glide) typing.** Keep it off, hide its settings, do not ship or ask for the library. Leave
  the upstream code in place so merges stay easy.
- **No internet permission,** ever. That rules out GIF search, online stickers and Translate.
- **Copy how Gboard looks and acts, never its contents.** Work from what it shows on screen: `tools/keypad/capture.py`
  records sizes, colours, timing and vibrations. If a value can't be seen, it may be read from the APK's **resource values** (colours, sizes,
  durations), as `docs/LOOK.md` explains. Do not decompile, read or paraphrase its code, and do not copy its files. If
  decompiled Gboard code turns up in the repo, `/reference/` or a prompt, stop and say so without using it.
- **No Google branding.** The font may be Google Sans (OFL) and icons Material Symbols (Apache-2.0). Never
  extract images, icons or sounds from the Gboard app, and never use the Gboard or Google name or logo as ours.
- **Never open issues or pull requests on HeliBoard or Inlay.** HeliBoard bans AI-generated ones. Pull requests go
  to `clawntl/KeyPad` only. `gh pr create` in a fork can default to the parent repo, so always pass
  `--repo clawntl/KeyPad`.
- **Never commit screenshots of a real phone.** They can show private notifications. Put them in
  `/reference/`, which is git-ignored.

## Where code goes

New code lives in its own package, `app/src/main/java/io/github/clawntl/keypad/`:

| Package | Holds | Android UI imports |
| --- | --- | --- |
| `controller.input` | Turns `KeyEvent` and `MotionEvent` into simple actions | No views |
| `controller.nav` | Which key is next, from key rectangles | None, plain Kotlin |
| `controller.overlay` | Draws the highlight and button badges | Yes |
| `look` | Gboard colours, shapes, sizes | Yes |
| `menu` | Menu tiles, text editing panel, rearranging | Yes |
| `feel` | Haptics map, animation timing, floating gestures | Yes |
| `layoutmode` | Chooses docked, small panel or large split | As little as possible |

Upstream files get the smallest possible hook, marked `// KeyPad:` so `git grep "KeyPad:"` lists every one.
Do not reformat, rename or tidy upstream code.

Do not rename these, or things break:

- The namespace `helium314.keyboard.latin` and existing `helium314.*` packages: every merge would conflict.
- `com.android.inputmethod.*` classes: the native library finds them by name.

Only the application ID, app name, icon and provider authorities change.

## Finding your way in HeliBoard

| Job | File (under `app/src/main/java/helium314/keyboard/`) |
| --- | --- |
| Service: key and motion events, window insets, show/hide | `latin/LatinIME.java` |
| Touch input | `keyboard/PointerTracker.java` |
| Pressing a key from code | `keyboard/KeyboardActionListener.java` and `KeyboardActionListenerImpl.kt` |
| Key positions | `keyboard/Keyboard.java` (`getSortedKeys`), `keyboard/Key.java` |
| Drawing keys | `keyboard/KeyboardView.java`, `keyboard/MainKeyboardView.java` |
| Themes and colours | `keyboard/KeyboardTheme.kt`, `latin/common/Colors.kt` |
| Font | `keyboard/KeyboardTypeface.kt` |
| Floating window | `latin/utils/FloatingKeyboardUtils.kt` |
| Toolbar and suggestions | `latin/suggestions/SuggestionStripView.kt`, `latin/utils/ToolbarUtils.kt` |
| Haptics | `event/HapticEvent.kt`, `latin/AudioAndHapticFeedbackManager.java` |
| Settings app (Compose) | `settings/SearchScreen.kt`, `settings/preferences/Preference.kt`, `settings/screens/` |
| Default settings | `latin/settings/Defaults.kt` |

Bottom row and Shift/Delete layout: `app/src/main/assets/layouts/functional/functional_keys.json`.
Touch path: `PointerTracker` → `KeyboardActionListenerImpl` → `LatinIME` → `InputLogic`. Avoid changing `InputLogic`,
`Suggest` and `RichInputConnection`: they are fragile and hard to test.

## Controller rules

- Handle sticks, D-pad hat and triggers in `LatinIME.onGenericMotionEvent`, buttons in `onKeyDown`/`onKeyUp`.
- While the keyboard is open, return `true` for **every** joystick event, used or not. An unclaimed one goes to
  the app, or comes back from Android as a second D-pad press.
- Read the historical samples in each `MotionEvent`, not only the last. Quick taps can start and end inside one event.
- L2/R2 may arrive as a button, an axis (`LTRIGGER`/`RTRIGGER` or `BRAKE`/`GAS`) or both. One pull is one press.
- The right stick is `Z`/`RZ` on most pads and `RX`/`RY` on others. Check the device's motion ranges.
- Claim both down and up for B when closing, so the app does not also go back.
- Drop all held buttons and repeats when the keyboard closes or the controller disconnects.
- Override `onEvaluateInputViewShown` so a built-in gamepad never hides the keyboard.
- Press keys through `KeyboardActionListener`, the same way touch does. Never write to the input connection directly
  from controller code.
- When the keyboard is closed, handle nothing. Games must get every event.

## Build and test

Needs JDK 17, Android SDK platform 37 and NDK 28.0.13004108. On Windows use `gradlew.bat`.

```sh
./gradlew assembleDebugNoMinify      # fast local build
./gradlew testRunTestsUnitTest       # the tests CI runs
adb install -r <the APK under app/build/outputs/apk/>
python -m unittest discover tools/keypad   # tests for the capture tool
```

- Check the look with `tools/keypad/capture.py compare`, against a Gboard capture from the same device. Report its output, not an impression.
- Write the test first for anything in `controller.input` or `controller.nav`.
- Every phase in `docs/PLAN.md` ends with checks on a real device. You cannot do those yourself: build the APK, list exactly what
  to check, and stop. Never tick a device check without the owner's result.
- If you could not build or run the tests, say so. Do not report a guess as a pass.

## Licence and credit

KeyPad is GPL-3.0. New files start with:

```
// SPDX-License-Identifier: GPL-3.0-only
```

- **Inlay (GPL-3.0):** code may be adapted. Add `// Adapted from Inlay (github.com/dakingeman/inlay), GPL-3.0` and keep
  credit in the README.
- **LeanKeyboard (MIT):** may be adapted with its notice.
- **StickBoard and page-muncher/PadBoard-Android:** no licence. Do not copy or paraphrase their code.
- New fonts and icons need their licence file in the repo.

## Git

- Branch from `main`, one topic per pull request, target `clawntl/KeyPad`.
- Commit messages: a short imperative subject, then why.
- Take upstream changes at HeliBoard **release tags**, by merge and never rebase, in a pull request of their own.
  HeliBoard has said it plans to move to Codeberg, so check where it lives before fetching.
- When a task is finished, tick it in `docs/PLAN.md` in the same pull request.
