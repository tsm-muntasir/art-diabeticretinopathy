"""Combine backbone-check results (one JSON file per workflow job) into one markdown table.

Usage: python3 tools/backbone_table.py <results-folder> [<output.md>]
Uses only the standard library, so it runs without installing anything.
"""

import glob
import json
import os
import sys

COLUMNS = ["Model", "Params", "Train images", "Steps", "Loss @ epoch 10", "Final loss", "QWK", "Any-DR AUC",
           "Referable AUC", "Learned?"]


def num(value, digits: int = 3) -> str:
    return "–" if value is None else f"{value:.{digits}f}"


def rows_for(job: dict) -> list:
    label = job.get("label") or job.get("name", "?")
    models = job.get("models") or {}
    if not models:
        return [[label] + ["–"] * (len(COLUMNS) - 2) + ["error (see job log)"]]
    rows = []
    for m in models.values():
        params = f"{m['params'] / 1e6:.1f} M" if m.get("params") else "–"
        rows.append([label, params, str(m.get("train_images", "–")), str(m.get("steps", "–")),
                     num(m.get("loss_epoch10")), num(m.get("final_loss")), num(m.get("qwk")),
                     num(m.get("any_dr_auc")), num(m.get("referable_auc")), "yes" if m.get("learned") else "no"])
    return rows


def build_table(folder: str) -> str:
    jobs = []
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        with open(path) as f:
            jobs.append(json.load(f))
    jobs.sort(key=lambda j: j.get("order", 0))
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    for job in jobs:
        lines += ["| " + " | ".join(row) + " |" for row in rows_for(job)]
    return "\n".join(lines) + "\n"


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    table = build_table(sys.argv[1])
    print(table)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w") as f:
            f.write(table)


if __name__ == "__main__":
    main()
