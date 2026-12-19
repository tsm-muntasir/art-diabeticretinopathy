"""Build standard manifests from public DR datasets.

A manifest is a CSV with columns: image_id, path, grade, patient_id, eye, dataset.
Grades follow the ICDR scale (0 = no DR ... 4 = proliferative DR).

Examples
--------
python -m drhr.manifest eyepacs --labels trainLabels.csv --images /data/eyepacs/train --out manifests/eyepacs.csv
python -m drhr.manifest aptos --labels train.csv --images /data/aptos/train_images --out manifests/aptos.csv
python -m drhr.manifest messidor2 --labels messidor_data.csv --images /data/messidor2 --out manifests/messidor2.csv
python -m drhr.manifest idrid --labels train_labels.csv test_labels.csv --images /data/idrid --out manifests/idrid.csv
python -m drhr.manifest ddr --labels DR_grading/test.txt --images DR_grading/test --out manifests/ddr_test.csv
python -m drhr.manifest generic --labels my.csv --images imgs --image-col file --label-col grade --out m.csv
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from typing import Dict, List, Optional, Sequence, Tuple

import pandas as pd

IMG_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}
Index = Tuple[Dict[str, str], Dict[str, str]]
Row = Tuple[str, Optional[str], int, str, str]


def index_images(root: str) -> Index:
    """Map lower-case file names and stems to full paths for every image under ``root``."""
    by_name: Dict[str, str] = {}
    by_stem: Dict[str, str] = {}
    dups = 0
    for dirpath, dirnames, files in os.walk(root):
        dirnames.sort()  # deterministic order when the same file name exists in two folders
        for fname in sorted(files):
            stem, ext = os.path.splitext(fname)
            if ext.lower() not in IMG_EXTS:
                continue
            key = fname.lower()
            if key in by_name:
                dups += 1
                continue
            path = os.path.join(dirpath, fname)
            by_name[key] = path
            by_stem.setdefault(stem.lower(), path)
    if not by_name:
        raise FileNotFoundError(f"no images found under {root}")
    if dups:
        print(f"warning: {dups} duplicate file names under {root}; kept the first of each in sorted folder "
              "order. Point --images at one specific folder to avoid mixing copies.", file=sys.stderr)
    return by_name, by_stem


def resolve(image_ref: str, index: Index) -> Optional[str]:
    """Find the file for an id such as '10_left', 'IDRiD_001' or 'abc.png'."""
    by_name, by_stem = index
    key = os.path.basename(str(image_ref).strip()).lower()
    if key in by_name:
        return by_name[key]
    stem, ext = os.path.splitext(key)
    if ext in IMG_EXTS:
        return by_stem.get(stem)
    return by_stem.get(key)


def pick_col(df: pd.DataFrame, candidates: Sequence[str], what: str) -> str:
    lookup = {str(c).strip().lower(): c for c in df.columns}
    for cand in candidates:
        if cand.strip().lower() in lookup:
            return lookup[cand.strip().lower()]
    raise ValueError(f"could not find the {what} column; looked for {list(candidates)}, found {list(df.columns)}")


def finalize(rows: List[Row], dataset: str, out: str) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=["image_id", "path", "grade", "patient_id", "eye"])
    df["dataset"] = dataset
    missing = df["path"].isna()
    if missing.any():
        examples = ", ".join(df.loc[missing, "image_id"].head(5))
        print(f"warning: {int(missing.sum())} labelled images not found on disk and dropped (e.g. {examples})",
              file=sys.stderr)
        df = df[~missing]
    if df.empty:
        raise ValueError("no images matched the label file; check --images and the label file")
    dup = df["image_id"].duplicated()
    if dup.any():
        print(f"warning: {int(dup.sum())} duplicate image ids dropped", file=sys.stderr)
        df = df[~dup]
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    df.to_csv(out, index=False)
    counts = df["grade"].value_counts().sort_index().to_dict()
    print(f"{dataset}: wrote {len(df)} images, {df['patient_id'].nunique()} patients -> {out}")
    print(f"  grade counts: {counts}")
    return df


def read_table(path: str) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python")


def build_eyepacs(labels: Sequence[str], images: str) -> List[Row]:
    """Kaggle 2015 EyePACS: trainLabels.csv or retinopathy_solution.csv (columns image, level)."""
    idx = index_images(images)
    rows: List[Row] = []
    for lf in labels:
        tab = read_table(lf)
        img_c = pick_col(tab, ["image"], "image")
        lvl_c = pick_col(tab, ["level"], "level")
        for name, level in zip(tab[img_c].astype(str), tab[lvl_c], strict=True):
            stem = os.path.splitext(name.strip())[0]
            m = re.match(r"^(\d+)_(left|right)$", stem)
            pid, eye = (m.group(1), m.group(2)) if m else (stem, "")
            rows.append((stem, resolve(name, idx), int(level), pid, eye))
    return rows


def build_aptos(labels: Sequence[str], images: str) -> List[Row]:
    """APTOS 2019: train.csv with id_code, diagnosis. No patient ids are published."""
    idx = index_images(images)
    rows: List[Row] = []
    for lf in labels:
        tab = read_table(lf)
        img_c = pick_col(tab, ["id_code", "image"], "image id")
        lvl_c = pick_col(tab, ["diagnosis", "level"], "grade")
        for name, level in zip(tab[img_c].astype(str), tab[lvl_c], strict=True):
            rows.append((name.strip(), resolve(name, idx), int(level), name.strip(), ""))
    return rows


def build_messidor2(labels: Sequence[str], images: str) -> List[Row]:
    """Messidor-2 with adjudicated grades (Krause et al. 2018). Ungradable images are dropped."""
    idx = index_images(images)
    rows: List[Row] = []
    for lf in labels:
        tab = read_table(lf)
        img_c = pick_col(tab, ["image_id", "image", "id_code", "filename"], "image id")
        lvl_c = pick_col(tab, ["adjudicated_dr_grade", "diagnosis", "dr_grade", "level"], "grade")
        try:
            grad_c = pick_col(tab, ["adjudicated_gradable", "gradable"], "gradable")
        except ValueError:
            grad_c = None
        if grad_c is not None:
            before = len(tab)
            tab = tab[pd.to_numeric(tab[grad_c], errors="coerce") == 1]
            print(f"messidor2: dropped {before - len(tab)} ungradable images")
        tab = tab[pd.to_numeric(tab[lvl_c], errors="coerce").notna()]
        for name, level in zip(tab[img_c].astype(str), tab[lvl_c], strict=True):
            image_id = os.path.splitext(name.strip())[0]
            rows.append((image_id, resolve(name, idx), int(float(level)), image_id, ""))
    return rows


def build_idrid(labels: Sequence[str], images: str) -> List[Row]:
    """IDRiD disease grading CSVs (columns 'Image name', 'Retinopathy grade')."""
    idx = index_images(images)
    rows: List[Row] = []
    for lf in labels:
        tab = read_table(lf)
        img_c = pick_col(tab, ["Image name", "image"], "image name")
        lvl_c = pick_col(tab, ["Retinopathy grade", "grade"], "retinopathy grade")
        tab = tab[tab[img_c].notna() & pd.to_numeric(tab[lvl_c], errors="coerce").notna()]
        for name, level in zip(tab[img_c].astype(str), tab[lvl_c], strict=True):
            rows.append((name.strip(), resolve(name, idx), int(float(level)), name.strip(), ""))
    return rows


def build_ddr(labels: Sequence[str], images: str) -> List[Row]:
    """DDR grading txt files ('name label' per line). Label 5 (ungradable) is dropped."""
    idx = index_images(images)
    rows: List[Row] = []
    dropped = 0
    for lf in labels:
        with open(lf) as f:
            for line in f:
                parts = line.split()
                if len(parts) < 2:
                    continue
                name, level = parts[0], int(parts[1])
                if level > 4:
                    dropped += 1
                    continue
                image_id = os.path.splitext(name)[0]
                rows.append((image_id, resolve(name, idx), level, image_id, ""))
    if dropped:
        print(f"ddr: dropped {dropped} ungradable images (label 5)")
    return rows


def build_generic(labels: Sequence[str], images: str, image_col: str, label_col: str,
                  patient_col: Optional[str]) -> List[Row]:
    idx = index_images(images)
    rows: List[Row] = []
    for lf in labels:
        tab = read_table(lf)
        img_c = pick_col(tab, [image_col], "image")
        lvl_c = pick_col(tab, [label_col], "label")
        pat_c = pick_col(tab, [patient_col], "patient") if patient_col else None
        tab = tab[pd.to_numeric(tab[lvl_c], errors="coerce").notna()]
        pats = tab[pat_c].astype(str) if pat_c else tab[img_c].astype(str)
        for name, level, pid in zip(tab[img_c].astype(str), tab[lvl_c], pats, strict=True):
            image_id = os.path.splitext(name.strip())[0]
            rows.append((image_id, resolve(name, idx), int(float(level)), pid.strip(), ""))
    return rows


BUILDERS = {
    "eyepacs": build_eyepacs,
    "aptos": build_aptos,
    "messidor2": build_messidor2,
    "idrid": build_idrid,
    "ddr": build_ddr,
}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", choices=sorted(list(BUILDERS) + ["generic"]))
    parser.add_argument("--labels", nargs="+", required=True, help="one or more label files")
    parser.add_argument("--images", required=True, help="folder searched recursively for the images")
    parser.add_argument("--out", required=True, help="output manifest CSV")
    parser.add_argument("--dataset", default=None, help="dataset name stored in the manifest (default: source)")
    parser.add_argument("--image-col", default=None, help="generic: column with image names")
    parser.add_argument("--label-col", default=None, help="generic: column with ICDR grades 0-4")
    parser.add_argument("--patient-col", default=None, help="generic: optional patient id column")
    args = parser.parse_args(argv)

    if args.source == "generic":
        if not args.image_col or not args.label_col:
            parser.error("generic needs --image-col and --label-col")
        rows = build_generic(args.labels, args.images, args.image_col, args.label_col, args.patient_col)
    else:
        rows = BUILDERS[args.source](args.labels, args.images)
    finalize(rows, args.dataset or args.source, args.out)


if __name__ == "__main__":
    main()
