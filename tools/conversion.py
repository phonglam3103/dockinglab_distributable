"""Convert finished Vina PDBQT output into one gzipped SDF per grid, for Colab.

The screening is already done. This instructor-side script turns the many small
PDBQT files under ``data/d2`` into a handful of ``grid_<NAME>_poses.sdf.gz``
files that a student notebook can download from a URL and open with RDKit.

Bond orders are restored with Meeko (``dockinglab.core.pdbqt_molecules``), which
rebuilds the molecular graph from the ``REMARK SMILES`` block that Meeko wrote
into every prepared ligand, and checks carbon stereochemistry against the pose
coordinates. PDBQT alone does not store bond orders, so this step is required.

Three pose sources are available; see ``SOURCES`` below.

    python scripts/conversion.py --source virtual_library
    python scripts/conversion.py --source screening --include-identified-library
    python scripts/conversion.py --source screening --grid 8IRS --top-poses 3
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import random
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from rdkit import Chem, RDLogger
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dockinglab.core import DATA, ROOT, pdbqt_molecules  # noqa: E402
from dockinglab.pose_store import read_pose_bytes  # noqa: E402

RDLogger.DisableLog("rdApp.*")

GRIDS = ("8IRS", "8TZQ", "9BS9")
VINA_RESULT = re.compile(r"^REMARK VINA RESULT:\s+(-?\d+\.?\d*)", re.MULTILINE)

# Sources differ in what they contain and in whether they may be redistributed.
# ``identified`` sources carry real ChEMBL / ZINC compound identities.
SOURCES = {
    # 100 anonymised parents (VS001...), one saved pose each, no source identity
    # in the files. This is the safe default for a public student package.
    "virtual_library": dict(identified=False),
    # The full 4,860-job retrospective benchmark: 44 ChEMBL actives and 1,576
    # matched ZINC decoy states against three grids, one saved pose each.
    "screening": dict(identified=True),
    # Nine native / cross-docking reference runs, up to 10 poses each. Small,
    # and the useful one for showing students what a pose ranking looks like.
    "reference": dict(identified=True),
}


@dataclass
class Pose:
    """One Vina pose, ready to be written as an SDF record."""

    mol: Chem.Mol
    ligand_id: str
    vina_affinity: float
    grid: str
    source_file: str
    extras: dict = field(default_factory=dict)
    pose_rank: int = 0


# --------------------------------------------------------------------------
# Step 1: find the finished PDBQT files for a grid
# --------------------------------------------------------------------------


def screening_jobs(grid):
    """Every benchmark job for one grid, from the batch manifest.

    The manifest is the authoritative index: it lists each prepared ligand
    state once, and each state was docked into each receptor.
    """
    manifest = json.loads((DATA / "screening_batch/manifest.json").read_text(encoding="utf-8"))
    for state in manifest["ligands"]:
        path = DATA / "screening_batch/runs" / grid / state["state_id"] / "poses.pdbqt"
        if not path.exists():
            raise FileNotFoundError(f"Missing finished pose file: {path}")
        yield path, state["supplied_name"], {
            "state_id": state["state_id"],
            "dataset": state["dataset"],
            "active": state["active"],
            "prepared_smiles": state["prepared_smiles"],
        }


def virtual_library_jobs(grid):
    """The anonymous classroom library, one result per parent compound.

    A parent may have had several protonation / tautomer states prepared, but
    only the best-scoring state was kept, so the rankings table is the index:
    it names the winning state for each compound.
    """
    manifest = json.loads((DATA / "virtual_library/manifest.json").read_text(encoding="utf-8"))
    labels = json.loads((DATA / "virtual_library/labels.json").read_text(encoding="utf-8"))
    smiles = {state["state_id"]: state["prepared_smiles"] for state in manifest["states"]}
    with (DATA / "virtual_library/rankings.csv").open(encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row["receptor"] == grid]
    for row in rows:
        path = DATA / "virtual_library/results" / grid / row["compound_id"] / "pose.pdbqt"
        if not path.exists():
            raise FileNotFoundError(f"Missing finished pose file: {path}")
        yield path, row["compound_id"], {
            "state_id": row["winning_state_id"],
            "dataset": "virtual_library",
            "active": labels.get(row["compound_id"]),
            "prepared_smiles": smiles.get(row["winning_state_id"]),
        }


def reference_jobs(grid):
    """Native and cross-docking runs that end in this grid."""
    for folder in sorted((DATA / "reference_runs").glob(f"*_into_{grid}/seed_42")):
        path = folder / "poses.pdbqt"
        if not path.exists():
            raise FileNotFoundError(f"Missing reference pose file: {path}")
        ligand = folder.parent.name.split("_into_")[0]
        yield path, ligand, {
            "state_id": folder.parent.name,
            "dataset": "reference",
            "native_pair": int(ligand == grid),
        }


JOB_READERS = {
    "screening": screening_jobs,
    "virtual_library": virtual_library_jobs,
    "reference": reference_jobs,
}


# --------------------------------------------------------------------------
# Step 2: read one PDBQT file into ranked, chemically complete molecules
# --------------------------------------------------------------------------


def affinities(path):
    """The ``REMARK VINA RESULT`` affinity of each MODEL, in file order."""
    text = read_pose_bytes(path).decode("utf-8")
    return [float(value) for value in VINA_RESULT.findall(text)]


def read_poses(path, ligand_id, grid, extras, top_poses):
    """Rebuild every pose in one PDBQT file, best affinity first.

    Vina already writes poses in ascending affinity, but sorting here makes
    ``pose_rank`` correct even for a file that was merged or re-ordered.
    """
    scores = affinities(path)
    mols = pdbqt_molecules(path)
    if len(scores) != len(mols):
        raise ValueError(f"{path}: {len(scores)} affinities but {len(mols)} poses")
    poses = [
        Pose(mol=mol, ligand_id=ligand_id, vina_affinity=score, grid=grid,
             source_file=str(Path(path).resolve().relative_to(ROOT)), extras=dict(extras))
        for mol, score in zip(mols, scores)
    ]
    poses.sort(key=lambda pose: pose.vina_affinity)
    for rank, pose in enumerate(poses[:top_poses], start=1):
        pose.pose_rank = rank
    return poses[:top_poses]


# --------------------------------------------------------------------------
# Step 3: write one gzipped SDF per grid
# --------------------------------------------------------------------------


def write_grid_sdf(poses, path):
    """Write the poses of one grid, with the properties the notebooks read."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=9) as handle:
        writer = Chem.SDWriter(handle)
        for pose in poses:
            mol = Chem.Mol(pose.mol)
            # Meeko leaves its own bookkeeping behind; students do not need it.
            for name in mol.GetPropNames():
                mol.ClearProp(name)
            mol.SetProp("_Name", f"{pose.ligand_id}_pose{pose.pose_rank}")
            mol.SetProp("ligand_id", pose.ligand_id)
            mol.SetIntProp("pose_rank", pose.pose_rank)
            mol.SetDoubleProp("vina_affinity", pose.vina_affinity)
            mol.SetProp("grid", pose.grid)
            mol.SetProp("source_file", pose.source_file)
            for key, value in pose.extras.items():
                if value is not None:
                    mol.SetProp(key, str(value))
            writer.write(mol)
        writer.close()
    return path


# --------------------------------------------------------------------------
# Step 4: validate the written file against the original PDBQT
# --------------------------------------------------------------------------


def validate(sdf_path, poses, sample_size, seed=42):
    """Re-read the written SDF and compare a sample against the originals.

    Checks heavy-atom count, molecular formula and affinity. A mismatch here
    means the conversion lost or altered chemistry, and the file must not ship.
    """
    written = []
    with gzip.open(sdf_path, "rb") as handle:
        for mol in Chem.ForwardSDMolSupplier(handle, removeHs=False):
            if mol is None:
                written.append(None)
            else:
                written.append(mol)
    problems = []
    if len(written) != len(poses):
        problems.append(f"{sdf_path.name}: wrote {len(poses)} poses, read back {len(written)}")
    rng = random.Random(seed)
    indexes = range(len(written)) if sample_size >= len(written) else sorted(
        rng.sample(range(len(written)), sample_size))
    for index in indexes:
        mol, original = written[index], poses[index]
        label = f"{original.ligand_id} pose {original.pose_rank} ({original.source_file})"
        if mol is None:
            problems.append(f"{label}: unreadable after writing")
            continue
        expected = original.mol
        if mol.GetNumHeavyAtoms() != expected.GetNumHeavyAtoms():
            problems.append(f"{label}: heavy atoms {mol.GetNumHeavyAtoms()} != {expected.GetNumHeavyAtoms()}")
        if CalcMolFormula(mol) != CalcMolFormula(expected):
            problems.append(f"{label}: formula {CalcMolFormula(mol)} != {CalcMolFormula(expected)}")
        if abs(mol.GetDoubleProp("vina_affinity") - original.vina_affinity) > 1e-6:
            problems.append(f"{label}: affinity {mol.GetDoubleProp('vina_affinity')} != {original.vina_affinity}")
        # The affinity must also still match the untouched Vina output.
        source = ROOT / original.source_file
        if original.vina_affinity not in affinities(source):
            problems.append(f"{label}: affinity is not in {source}")
    return len(indexes), problems


# --------------------------------------------------------------------------


def write_labels(poses, path):
    """Keep the active / inactive answer key in its own file.

    The classroom library is meant to be screened blind, so the labels never
    go into the pose files. Notebook 01 reads this table for the enrichment
    exercise, and an instructor can simply withhold it.
    """
    labels = {}
    for pose in poses:
        if pose.extras.get("active") is not None:
            labels[pose.ligand_id] = pose.extras["active"]
    if not labels:
        return None
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["ligand_id", "active"])
        writer.writerows(sorted(labels.items()))
    return path


def convert(source, grids, top_poses, output_dir, sample_size, limit=None, labels=True):
    summary = []
    failures = []
    for grid in grids:
        poses = []
        jobs = list(JOB_READERS[source](grid))
        if limit:
            jobs = jobs[:limit]
        for path, ligand_id, extras in jobs:
            poses.extend(read_poses(path, ligand_id, grid, extras, top_poses))
        if not poses:
            raise ValueError(f"No poses found for grid {grid} in source {source}")
        sdf_path = output_dir / f"grid_{grid}_poses.sdf.gz"
        if labels:
            write_labels(poses, output_dir / "labels.csv")
        for pose in poses:
            pose.extras.pop("active", None)
        write_grid_sdf(poses, sdf_path)
        checked, problems = validate(sdf_path, poses, sample_size)
        failures.extend(problems)
        summary.append({
            "grid": grid,
            "source": source,
            "ligands": len({pose.ligand_id for pose in poses}),
            "poses": len(poses),
            "validated": checked,
            "mismatches": len(problems),
            "file": sdf_path.name,
            "bytes": sdf_path.stat().st_size,
        })
        print(f"{sdf_path.name}: {summary[-1]['ligands']} ligands, {len(poses)} poses, "
              f"{sdf_path.stat().st_size / 1e6:.1f} MB, {checked} validated, "
              f"{len(problems)} mismatches")
    return summary, failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", choices=sorted(SOURCES), default="virtual_library",
                        help="which finished docking run to convert (default: the anonymous library)")
    parser.add_argument("--grid", action="append", dest="grids", choices=GRIDS,
                        help="convert one grid only; repeatable (default: all three)")
    parser.add_argument("--top-poses", type=int, default=10, metavar="K",
                        help="keep at most K poses per ligand, best affinity first")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist/colab",
                        help="where the grid_<NAME>_poses.sdf.gz files are written")
    parser.add_argument("--validate-sample", type=int, default=50, metavar="N",
                        help="molecules per grid to check against the originals (0 = none)")
    parser.add_argument("--limit", type=int, help="convert only the first N ligands, for a quick trial")
    parser.add_argument("--no-labels", action="store_true",
                        help="do not write labels.csv (withhold the answer key from students)")
    parser.add_argument("--include-identified-library", action="store_true",
                        help="allow a source that carries real compound identities "
                             "(ChEMBL actives, ZINC decoys); check the licence first")
    args = parser.parse_args(argv)

    if SOURCES[args.source]["identified"] and not args.include_identified_library:
        parser.error(f"source '{args.source}' contains real compound identities. "
                     "Confirm the licence allows redistribution, then pass "
                     "--include-identified-library. Use --source virtual_library "
                     "for the anonymous example subset.")
    if args.top_poses < 1:
        parser.error("--top-poses must be at least 1")

    grids = tuple(dict.fromkeys(args.grids)) if args.grids else GRIDS
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary, failures = convert(args.source, grids, args.top_poses,
                                args.output_dir, args.validate_sample, args.limit,
                                labels=not args.no_labels)

    with (args.output_dir / "conversion_summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)

    if failures:
        print(f"\n{len(failures)} validation mismatches:", file=sys.stderr)
        for problem in failures:
            print(f"  {problem}", file=sys.stderr)
        return 1
    print(f"\nValidation passed. Wrote {len(summary)} files to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
