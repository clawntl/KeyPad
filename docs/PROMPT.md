# Starter prompt

Open the repo in Claude Code (or any agent that reads `AGENTS.md`) and paste this. It works for every phase: it finds the next unfinished one.

```text
You're working on KeyPad, a fork of HeliBoard that should look and feel like stock Gboard and can be typed on with a game controller.

First read AGENTS.md, docs/PLAN.md, docs/LOOK.md, docs/BEHAVIOUR.md and docs/SETUP.md in full. Then:

1. Check the build tools: JDK 17, Android SDK platform 37 and NDK 28.0.13004108. If something is missing, give me the exact install steps for this machine and stop.
2. Run ./gradlew testRunTestsUnitTest before changing anything, and tell me the result, so we know which failures were there already.
3. Find the first phase in docs/PLAN.md with unticked build tasks. Phase 0 is mostly mine: tell me what you still need from it, then carry on with phase 1 if nothing blocks it.
4. Show me a short plan for that phase: the files you'll add, every upstream file you'll touch and why, and the tests you'll write. Wait for my OK.
5. Then build it on a new branch in small commits, tests first where AGENTS.md asks for them. Keep the unit tests passing.
6. Do that one phase only. When its build tasks are done, build a debug APK, tick the finished tasks in docs/PLAN.md, and open a pull request with --repo clawntl/KeyPad.
7. Finish with: the APK path, the install command, a numbered list of what I should check on my phone and on my Retroid Pocket G2, anything you couldn't verify, and every new "KeyPad:" hook in upstream files.

Four things matter most:
- With no controller in use it must look like stock Gboard. Use the numbers in docs/LOOK.md. If a value is marked unmeasured, tell me which tools/keypad/capture.py command to run.
- Copy how Gboard looks and behaves, never its code or files. Decompile it if necessary, we have Zword and REA + Ghidra available if needed.
- Controller badges and the highlight show only while a controller is being used.
- No swipe typing, no internet permission, and no pull requests or issues on the upstream projects.
```

## After testing

```text
Results for phase N, on [phone / G2]:
[number]: pass
[number]: fail, [what happened]

Fix the failures and add a test for each one that a test could have caught. Don't start the next phase until I say this one is done.
```
