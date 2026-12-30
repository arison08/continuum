# What the evidence can establish

The three tables come from separate experiments. Only the first involved a physical phone. No speedup, battery saving or typical recovery time can be inferred from these observations.

## Recovery

[Commit timeline](evidence/recovery.csv) · M5b wired interruption

A phone executed transformer blocks 0–5 of SmolLM2-135M and the laptop executed blocks 6–29. Both devices had a complete copy of the model. The laptop deliberately closed the connection after computing the sixth response and before delivering it. The cable stayed plugged in.

The phone loaded the complete model and replayed the prompt plus the five accepted tokens to rebuild its attention cache. It discarded the predictions from replay. The next local prediction filled the first open position.

Each row represents a committed token. Steps start at 1. Model positions start at 5 because the prompt occupied positions 0–4. Elapsed time uses the phone’s monotonic clock with the first commit subtracted.

| Event | Step | Time since first commit |
| --- | --- | --- |
| Last shared commit | 5 | 86,224,427 ns |
| First local commit | 6 | 746,560,260 ns |
| Difference | | **660,335,833 ns** |

The table supports a check for skipped or duplicated positions and a calculation of the observed pause. It cannot establish how long wireless recovery would take, whether a larger model would fit, or what tokens an uninterrupted run would have produced.

## Numerical agreement

[Score fingerprints](evidence/scores.csv) · Rust shard engine v1

A separate run used SmolLM2-135M Q4_K_M on one Linux laptop. One worker held 83 tensors including the embedding, blocks 0–8 and the final normalization. The output head reused the embedding. The second worker held 189 tensors for blocks 9–29. Each worker used its own shard. The complete model ran separately as the reference.

For one prompt and greedy decoding, each of the 16 steps produced 49,152 float32 scores before token selection. Looking at every score is a stricter test than comparing the winning token alone. Two different score vectors can have the same maximum at the same index.

Each column after the step number contains a SHA-256 digest of one 196,608-byte score row. The two split columns represent repeat runs of the complete split system. The original comparison found identical bytes. The public verifier compares the exported fingerprints across all three columns. It derives the score count from the declared row width.

The fingerprints cannot prove how the rows were generated. They cannot establish agreement on other prompts, other processors or a live phone connection.

## Trust

[Paired token labels](evidence/helper.csv) · SI2 synthetic control

The ordinary scenarios used random weights and host loopback. Across 108 scenarios, 59 journals retained 409 rows that matched the reference. Those totals are context from the internal review. The public table covers only the separate deliberately incorrect helper.

The helper reversed the sign of its third intermediate response. The session completed. Offline comparison found the first disagreement at step 3 and a different token at every subsequent position. Once the histories diverge, later predictions depend on different inputs. **One intervention caused 14 differences.** They are correlated outcomes.

The table replaces token IDs with letters using one shared mapping for both columns. Equal letters mean equal IDs. This preserves the comparison while omitting the token values. The verifier expects this control to show the failure. A successful recount means the disagreement was reproduced from the table.

## How to challenge the recount

Run `python3 -B -m unittest -v` to try changes such as a duplicated position, a one-nanosecond shift at recovery, a changed score fingerprint or a hidden token mismatch. The [tests](test_verify.py) edit temporary copies and leave the published tables intact.

These checks test consistency within the release. A coordinated rewrite of all corresponding columns could preserve that consistency. Independent experimental replication remains open.
