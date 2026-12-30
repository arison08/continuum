"""Recount three recorded observations without loading a model."""
import csv
from pathlib import Path
import re
import sys

EVIDENCE = Path(__file__).resolve().parent / "evidence"
STEPS = 16
SCORES_PER_STEP = 49_152


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(directory, name, header):
    with (directory / (name + ".csv")).open(encoding="ascii", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        require(next(reader, None) == header.split(), f"{name} header changed")
        rows = list(reader)
    require(len(rows) == STEPS, f"{name} needs {STEPS} rows")
    for step, row in enumerate(rows, 1):
        require(len(row) == len(header.split()) and row[0] == str(step),
                f"{name} row {step} has unexpected fields or step number")
    return rows


def recovery(directory):
    rows = table(directory, "recovery", "step position source elapsed_ns")
    sources, times = [], []
    for i, (_, position, source, elapsed) in enumerate(rows):
        require(position == str(5 + i), f"discontinuous position at step {i+1}")
        require(elapsed.isdecimal(), "expected integer nanoseconds")
        sources.append(source)
        times.append(int(elapsed))
    require(times[0] == 0 and all(a < b for a, b in zip(times, times[1:])),
            "elapsed times must increase from zero")
    shared = sources.count("shared")
    local = sources.count("local")
    require(sources == ["shared"] * shared + ["local"] * local and shared and local,
            "expected one transition from shared to local")
    return shared, local, times[shared] - times[shared - 1]


def scores(directory):
    rows = table(directory, "scores", "step full_sha256 split_a_sha256 split_b_sha256")
    for step, reference, first, second in rows:
        require(re.fullmatch("[a-f0-9]{64}", reference), f"invalid digest at step {step}")
        require(reference == first == second, f"score fingerprint differs at step {step}")
    return len(rows)


def helper(directory):
    rows = table(directory, "helper", "step reference altered")
    changes = []
    for step, reference, altered in rows:
        require(re.fullmatch("[A-Z]{2}", reference + altered) and len(reference) == 1,
                f"invalid token labels at step {step}")
        if reference != altered:
            changes.append(int(step))
    return changes


def main(directory=EVIDENCE):
    shared, local, gap = recovery(directory)
    matched = scores(directory)
    changed = helper(directory)
    require((shared, local, gap) == (5, 11, 660_335_833), "recovery result changed")
    require(changed == list(range(3, 17)), "altered-helper result changed")
    print(f"Phone     {shared} shared + {local} local | {gap / 1e6:.6f} ms between commits")
    print(f"Linux     {matched} matching row digests per repeat | "
          f"{matched * SCORES_PER_STEP:,} scores represented per repeat")
    print(f"Synthetic {len(changed)}/{STEPS} token labels changed | "
          f"first divergence at step {changed[0]}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as error:
        sys.exit(f"Evidence check failed — {error}")
