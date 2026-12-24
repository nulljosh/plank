# Samantha test plan

Issue #55 asks whether Samantha can run Plank programs and write them. This plan says how to find out. It is a plan only: nothing here has been run yet.

## What we are testing

- **Run:** Samantha can run a Plank program and get the same output the repo expects.
- **Write:** Samantha can turn English functions into Plank with `plank write`, and the result compiles and keeps its contract.

## Details still to fill in

- Samantha's model name: not yet recorded.
- The command that runs her: not yet recorded. `plank write` reads it from `PLANK_WRITER`. It must read a question on its input and print the answer.

Add both here once they are known, so the next run is repeatable.

## Setup

1. Install the compiler from this repo, or use `./plank` from a checkout.
2. Run `python3 test.py` once with no model set. It must pass before any Samantha test counts.

## Test 1: Samantha runs a program

1. Pick `examples/ai.pk` or `examples/toolfn.pk`. Both use the mock model by default, so no network is needed.
2. Run it with `plank run <file>`.
3. Compare the output with the matching `.out` file.

Pass: the output matches the `.out` file exactly.

## Test 2: Samantha writes a program

1. Make a scratch folder outside the repo, so no stray files land in it.
2. Write a short English function in a `.md` file, with one line saying what it does and a contract.
3. Run `PLANK_WRITER="<Samantha's command>" plank write <file>`.
4. Check the message. The text should say the function was written and checked.
5. Run the saved `.written.pk` file with `plank run`, and check the answers by hand for a few inputs.

Pass: the command finishes with exit code 0, the `.written.pk` file compiles, and the answers are correct for the inputs checked.

Fail: the command exits with an error, the contract is broken, or the answers are wrong. Save the output as the record of the failure.

## Test 3: Missing setup gives a clear error

1. Run `plank write` with no `PLANK_WRITER` and no `ANTHROPIC_API_KEY`.

Pass: it stops with the message that says a model is needed, and exits with code 1. This is the same check `test.py` makes.

## What to record

- Date, and the Plank version (`plank --version`).
- Samantha's model name and run command.
- The output of each test, pass or fail.
- Any run where her answer was not the same twice, with both answers.

## Done when

Tests 1 to 3 have each been run once, and the results are written in this file or in the issue.
