"""Combine backbone-check results (one JSON file per workflow job) into one markdown table.

Usage: python3 tools/backbone_table.py <results-folder> [<output.md> [<combined.json>]]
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


def load_jobs(folder: str) -> list:
    jobs = []
    for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
        with open(path) as f:
            jobs.append(json.load(f))
    jobs.sort(key=lambda j: j.get("order", 0))
    return jobs


def build_table(jobs: list) -> str:
    seeds = sorted({str(j["seed"]) for j in jobs if "seed" in j})
    versions = sorted({f"torch {j['versions']['torch']}, timm {j['versions']['timm']}"
                       for j in jobs if j.get("versions")})
    header = f"Training seed: {', '.join(seeds) or '?'}. Libraries: {'; '.join(versions) or '?'}.\n\n"
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    for job in jobs:
        lines += ["| " + " | ".join(row) + " |" for row in rows_for(job)]
    return header + "\n".join(lines) + "\n"


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    jobs = load_jobs(sys.argv[1])
    table = build_table(jobs)
    print(table)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w") as f:
            f.write(table)
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w") as f:
            json.dump(jobs, f, indent=1)


if __name__ == "__main__":
    main()
