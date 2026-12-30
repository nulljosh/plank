---
name: plank-proofs
description: Write Plank functions that `plank prove` can show correct for every input. Use when writing or fixing a .pk file with requires, ensures, invariant or decreases, or when plank prove says open, FAIL or skip.
---

# Writing Plank that proves

1. Write the contract first: `requires` for what the caller owes, `ensures` for what comes back. Read it as if the body were written by someone who wants to cheat: `ensures { result >= 0 }` is met by `return 0`.
2. Run `plank prove file.pk` after every change. Never claim a proof you did not run.

## Reading the answer

- `ok`: proved. `it finishes on` means nothing shows it ends: add `decreases`.
- `FAIL name(args)`: real arguments that break it. Call it with them. Fix the code, or fix a contract that asked too much.
- `open`: not settled. Usually a loop's `invariant` is too weak, or a function it calls promises too little.
- `skip`: outside what the prover reads (methods, generics, floats). Use `plank check`, and say it is not a proof.

## What trips proofs

- An int is 64 bits and wraps. Write `a + (b - a) / 2`, not `(a + b) / 2`, or bound the inputs in `requires`.
- After a loop only its invariants and the false condition are known. State every fact the `ensures` needs.
- An invariant has to hold before the first round and be kept by any round that starts with it true.
- A `while` needs `decreases`: at least 0 as a round starts, smaller each round. A `for` over a range needs none.
- A function with a contract is known to callers by that contract alone. Strengthen its `ensures` before the caller's.
- Lists and strings: only lengths are followed. An index that is not proved is checked as it runs.
- Products of two unknowns are hard for Z3. A loop that keeps a simple invariant beats a clever formula it cannot settle.

## Never

- Weaken a `requires` or `ensures` to get `ok` without saying so.
- Call `plank check` a proof. It is 200 tries.

What `ok` takes on trust: `docs/TRUST.md`.
