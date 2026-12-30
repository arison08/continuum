# Continuum

**Can a phone finish an answer when its laptop helper disappears? And what if the helper stays connected but gets the math wrong?**

I’m building Continuum to study how a phone and a laptop can share the work of running a language model. The phone keeps a record of each token it accepts. When the connection fails, it can use that record to resume on its own if it has the complete model and enough memory.

In one wired test the laptop computed the sixth reply and closed the connection before sending it. The phone kept the first five tokens, rebuilt the model state from the prompt and those tokens, and generated the remaining eleven locally.

![Five shared tokens, a gap of 660.336 ms, then eleven local tokens](timeline.svg)

Each stroke marks one token accepted by the phone. The gap includes the interrupted request and recovery. The USB cable stayed connected. This is one observation with SmolLM2-135M.

## Three experiments, three different questions

| Question | Setup | Observation |
| --- | --- | --- |
| Can the phone recover? | [Physical phone and laptop over USB](METHODS.md#recovery) | All 16 positions were filled in order. The first local commit followed the last shared one by **660.336 ms**. |
| Does splitting the weights change the scores? | [Two Linux processes on one laptop](METHODS.md#numerical-agreement) | On one prompt, **786,432 output scores per repeat** matched the complete model byte for byte in both repeats. |
| Can a session finish with an incorrect answer? | [Synthetic helper on one host](METHODS.md#trust) | Changing one intermediate response changed **14 of 16 tokens**. The session still reported success. |

The last result is the one I’m most interested in. The phone can authenticate its helper and keep a consistent record of the conversation while accepting a wrong computation. **How much can the phone check without repeating the helper’s work?**

## Check the results locally

This is the public research companion to Continuum. It contains three small evidence tables, a Python verifier and tests. The Android app, inference runtime, model weights and original logs are outside this release.

With Python 3.9 or newer, run

```sh
git clone https://github.com/arison08/continuum.git
cd continuum
python3 -B verify.py
python3 -B -m unittest -v
```

The verifier uses only the standard library. It calculates the transition time, compares score fingerprints and finds the first changed token. The tests challenge those checks with 11 edits to temporary copies. You can reproduce the recount offline. Repeating the original inference experiments requires the private runtime and fixtures.

[Read the methods and limitations](METHODS.md) · [Inspect the tables](evidence/) · [More research by Aryan Sinha](https://arison08.github.io/concept-writing-lab/)
