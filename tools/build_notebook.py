"""Build notebooks/D2_Docking_Lab_1BG349.ipynb.

The notebook is generated from this file so that the prose, the questions and the
code live somewhere readable and diffable, rather than in notebook JSON. Edit
here, then:

    python tools/build_notebook.py

Question numbers follow the 1BG349 assignment brief, Q1 to Q11, in order.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "notebooks/D2_Docking_Lab_1BG349.ipynb"

cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {},
                  "source": text.strip("\n").splitlines(keepends=True)})


# Every code cell is rendered as a Colab "form": students see a title, a run
# button and any input widgets, not the code. The code is still there — double
# clicking a cell reveals it — so nothing is hidden from a curious student.
# Keys are a distinctive snippet of the cell; the build fails if one is missing,
# which keeps titles and cells from drifting apart.
TITLES = {
    "REPO_URL =": "Step 1 · Install the software and download the lab data",
    "MOUNT_DRIVE": "Step 2 · Choose where to save your work",
    "import json, gzip": "Step 3 · Load the toolkit and the lab settings",
    "def load_poses": "Load the docked poses",
    "def receptor_atoms": "Build the 3D viewer",
    "# The same contacts": "Q1 · List the binding-site contacts",
    "STRUCTURE =": "Q1 · Look at a binding site in 3D",
    "def view_residue": "Q2 · Look at a residue up close",
    "# What Vina actually reads": "Q2 · Count the hydrogens Vina uses",
    "results = pd.read_csv": "Q3 · Redocking results for all three structures",
    "reference_poses,": "Load the reference poses",
    "REDOCKED_POSE": "Q3 · Compare a redocked pose with experiment",
    "CONTROL_GRID =": "Q4 · Choose the structure to experiment on",
    "def run_vina": "Set up the docking tools",
    "control_receptor =": "Q4 · Run the search-effort experiment  (takes ~40 s)",
    "fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))": "Q4 · Plot cost against benefit",
    "top_rmsd = pd.read_csv": "Q5 · Cross-docking matrices",
    "scores = pd.read_csv": "Q6 · Score distributions: actives against decoys",
    "from sklearn.metrics": "Q7 · ROC curves and enrichment factors",
    "MY_GRID =": "Q8 · Commit to your screening grid",
    "compounds = pd.read_csv": "Q9 · Rank the blind library",
    "LOOK_AT_RANK": "Q9 · Inspect one compound's pose",
    "NOMINATION_1": "Q9 · Record your five nominations",
    "DESIGN_1_SMILES": "Q10 · Enter the molecules you designed",
    "def prepare": "Q10 · Prepare your molecules at pH 7",
    "rows, best_poses": "Q10 · Dock your molecules  (about a minute each)",
    "library_scores =": "Q10 · Compare your designs with the library",
    "SHOW_DESIGN": "Q10 · Look at your design in the pocket",
    "bundle = {": "Save everything to your results folder",
}


def code(text, form=True):
    body = text.strip("\n")
    metadata = {}
    if form:
        # Match at the start of a line, so a key cannot be swallowed by a longer
        # name (STRUCTURE= would otherwise also match RESIDUE_STRUCTURE=), and
        # insist on exactly one match so two cells can never share a title.
        lines = body.splitlines()
        hits = [v for k, v in TITLES.items() if any(l.startswith(k) for l in lines)]
        if len(hits) != 1:
            raise ValueError(f"{len(hits)} titles matched cell starting "
                             f"{lines[0][:60]!r}: {hits}")
        title = hits[0]
        body = f'#@title {title} {{ display-mode: "form" }}\n' + body
        metadata = {"cellView": "form"}
    cells.append({"cell_type": "code", "execution_count": None, "metadata": metadata,
                  "outputs": [], "source": body.splitlines(keepends=True)})


def question(qid, prompt, destination):
    md(f"""
---

> ## {qid}
>
> {prompt}
>
> **Where it goes:** {destination}

*Write your answer in the cell below — double-click to edit it.*
""")
    md("_Your answer:_\n\n\n")
    md("---\n")


# ---------------------------------------------------------------- title

md("""
# 1BG349 Docking Lab — a dopamine D2 receptor agonist

**Carlsson Lab, Uppsala University.** Written by Phong Lam, Runze Zhang and Israel Cabeza de Vaca.

You are on a project team. The brief: find a molecule worth testing as a **dopamine D2
receptor agonist**, and defend the choice to colleagues who will spend real money on the
assay.

Some of the work has been done for you. A retrospective benchmark of 30 known actives and
1,500 matched decoys has been docked into three receptor structures — 4,860 calculations
that would take days on a laptop. The rest you run yourself, here, in this notebook.

### Before you touch anything

**`File → Save a copy in Drive`.** Colab deletes a session when it times out, and anything
you have not saved goes with it.

### How this notebook works

**You do not need to read or write any code.** Each step is a panel with a title, a play
button and — where there is a choice to make — a dropdown, a slider or a text box. Press
the play button on each panel in turn, from the top.

In a hurry? **`Runtime → Run all`** runs the whole lab start to finish, then you go back and
change the choices that are yours to make and re-run just those panels.

The **questions are in this notebook**, in the boxes marked Q1 to Q11, numbered to match
your assignment brief. Write your answers in the markdown cell underneath each one. Nothing
is submitted automatically — you carry these answers into your group's PowerPoint deck.

*(Curious what a panel actually does? Double-click its title to reveal the code.)*

Sections 4, 5 and 11 run AutoDock Vina on this machine and take real time: budget about an
hour for the whole notebook. **Those sections save their results and skip work that is
already done**, so if your session dies you can re-run from the top without re-docking
everything — provided you mounted Drive in Step 0.
""")

# ---------------------------------------------------------------- setup

md("""
## Step 0. Set up the session

This installs the software and downloads the lab data. About three minutes, once.

| What | Why you need it |
|---|---|
| **RDKit** | chemistry: reads SMILES, 3D coordinates, RMSD |
| **MolSanitizer** | ligand preparation: salts, tautomers, protonation at pH 7 |
| **Meeko** | writes the PDBQT that Vina reads, and reads its output back |
| **AutoDock Vina 1.2.7** | the docking engine, shipped as a binary in this repository |
| **py3Dmol** | the 3D viewers below |

The versions are pinned so the notebook behaves the same for everyone, this year and next.
If you are running on your own computer rather than Colab, the cell detects that and skips
the install — see the README for what to install instead.
""")

code('''
REPO_URL = "https://github.com/phonglam3103/dockinglab_distributable.git"

import sys, subprocess, platform, stat
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules

if IN_COLAB:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                    "rdkit==2026.9.1", "numpy==2.5.4", "pandas==3.0.6",
                    "matplotlib==3.11.2", "scikit-learn==1.9.1", "py3Dmol==2.5.5",
                    "meeko==0.7.1", "molsanitizer[pdbqt]==0.8.0"], check=True)
    if Path("dockinglab_distributable").exists():
        # A reconnected session keeps the old copy; refresh it so a corrected
        # data file or notebook reaches you rather than being silently skipped.
        subprocess.run(["git", "-C", "dockinglab_distributable", "fetch", "-q", "--depth", "1"], check=False)
        subprocess.run(["git", "-C", "dockinglab_distributable", "reset", "-q", "--hard", "origin/main"], check=False)
    else:
        subprocess.run(["git", "clone", "--depth", "1", REPO_URL], check=True)
    ROOT = Path("dockinglab_distributable")
else:
    ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()

DATA = ROOT / "data"
assert (DATA / "poses").is_dir(), f"Lab data not found under {DATA.resolve()}"


def vina_binary():
    """The Vina 1.2.7 build that matches this machine."""
    system, machine = platform.system(), platform.machine().lower()
    if system == "Linux":
        name = "vina_1.2.7_linux_x86_64"
    elif system == "Darwin":
        name = "vina_1.2.7_mac_aarch64" if machine in ("arm64", "aarch64") else "vina_1.2.7_mac_x86_64"
    elif system == "Windows":
        name = "vina_1.2.7_win.exe"
    else:
        raise RuntimeError(f"No Vina binary for {system}/{machine}")
    path = (ROOT / "bin" / name).resolve()
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


VINA = vina_binary()
print(subprocess.run([VINA, "--version"], capture_output=True, text=True).stdout.strip())
''')

md("""
### Somewhere to keep your results

Sections 4, 5 and 11 write files. Mounting your Google Drive puts them in a folder you own,
so a session timeout costs you nothing and you can pick up where you left off. You will be
asked to authorise it.

You may answer `n`, but then everything disappears when the session ends and you must
download your results yourself.
""")

code('''
MOUNT_DRIVE = True  #@param {type:"boolean"}

WORK = None
if IN_COLAB and MOUNT_DRIVE:
    from google.colab import drive
    drive.mount("/content/drive")
    WORK = Path("/content/drive/MyDrive/1BG349_docking_lab")
if WORK is None:
    WORK = Path.cwd() / "1BG349_docking_lab"

WORK.mkdir(parents=True, exist_ok=True)
print("Results folder:", WORK)
if "drive" not in str(WORK):
    print("NOTE: this folder disappears when the session ends. Download your results!")
''')

code('''
import json, gzip, time, math, re
import pandas as pd
import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import Draw
import py3Dmol
import matplotlib.pyplot as plt
from meeko import PDBQTMolecule, RDKitMolCreate

RDLogger.DisableLog("rdApp.*")
pd.set_option("display.max_rows", 40)

SETUP = json.loads((DATA / "docking_setup.json").read_text())
GRIDS = list(SETUP["grids"])

print("Target:", SETUP["target"])
print("Engine:", SETUP["engine"], "| scoring:", SETUP["scoring"],
      "| exhaustiveness:", SETUP["exhaustiveness"], "| seed:", SETUP["seed"])
print()
for grid, info in SETUP["grids"].items():
    print(f"{grid}: {info['ligand']:12s} ({info['component']})  {info['resolution_A']} A")
''')

# ---------------------------------------------------------------- 1. poses

md("""
## 1. The structures and the finished calculations

Three experimental structures of the same receptor, each solved with a different agonist
bound. They are not interchangeable: a receptor crystallised around LSD has a different
pocket shape from one crystallised around dopamine, and that difference will decide what
docks well.

Each docked pose is stored in an SDF file, one per structure, gzipped. SDF keeps bond
orders and 3D coordinates together, which Vina's own PDBQT output does not — PDBQT stores
atom types and partial charges but not what is a single, double or aromatic bond. The
conversion used the SMILES that ligand preparation wrote into each PDBQT, so the chemistry
you see here is the chemistry that was docked.

| Property on every pose | Meaning |
|---|---|
| `ligand_id` | the compound, e.g. `VS017` |
| `pose_rank` | 1 is the best-scoring pose of that ligand |
| `vina_affinity` | Vina score in kcal/mol — more negative is better |
| `grid` | which structure it was docked into |
| `source_file` | the original Vina output, so any number can be traced back |
""")

code('''
def load_poses(folder, grids=GRIDS):
    """Read one gzipped SDF per grid and return (molecules, table)."""
    molecules, rows = {}, []
    for grid in grids:
        with gzip.open(folder / f"grid_{grid}_poses.sdf.gz") as handle:
            for mol in Chem.ForwardSDMolSupplier(handle, removeHs=False):
                if mol is None:
                    continue
                key = (grid, mol.GetProp("ligand_id"), mol.GetIntProp("pose_rank"))
                molecules[key] = mol
                rows.append({"grid": grid,
                             "ligand_id": mol.GetProp("ligand_id"),
                             "pose_rank": mol.GetIntProp("pose_rank"),
                             "vina_affinity": mol.GetDoubleProp("vina_affinity")})
    return molecules, pd.DataFrame(rows)


def heavy_atom_rmsd(reference, probe):
    """RMSD without re-fitting: both are already in the receptor's frame.

    Symmetry matters — a phenyl ring flipped by 180 degrees is the same pose —
    so take the best match over all equivalent atom orderings.
    """
    ref, mob = Chem.RemoveHs(Chem.Mol(reference)), Chem.RemoveHs(Chem.Mol(probe))
    matches = mob.GetSubstructMatches(ref, uniquify=False, useChirality=False, maxMatches=10000)
    if not matches:
        return float("nan")
    r, m = ref.GetConformer().GetPositions(), mob.GetConformer().GetPositions()
    return float(min(np.sqrt(np.mean(np.sum((r - m[list(match)]) ** 2, axis=1))) for match in matches))


library_poses, library = load_poses(DATA / "poses")
print(f"{len(library)} poses, {library.ligand_id.nunique()} compounds, {len(GRIDS)} grids")
library.head()
''')

# ---------------------------------------------------------------- 2. site / Q1

md("""
## 2. Look at the binding site

Pick a structure from the dropdown and rotate it with the mouse. The receptor is a grey
cartoon, residues within 4.5 Å of the ligand are sticks with labels, and the native ligand
is orange. Look at all three — these contacts are what your compounds must compete with,
and one interaction is shared by all three agonists.
""")

code('''
def receptor_atoms(grid):
    """Heavy-atom coordinates of the prepared receptor, with residue labels."""
    rows = []
    for line in (DATA / "receptors" / f"{grid}_receptor_prepared.pdb").read_text().splitlines():
        if line.startswith("ATOM") and line[76:78].strip() != "H":
            rows.append((int(line[22:26]), line[17:20].strip(),
                         (float(line[30:38]), float(line[38:46]), float(line[46:54]))))
    return rows


def pocket_residues(grid, ligand, cutoff=4.5):
    """Residues with any heavy atom within `cutoff` Angstrom of the ligand.

    3Dmol's own "within" selector only searches inside a single model, so it
    cannot find receptor residues near a ligand that was loaded separately.
    Doing the distance search here is both correct and inspectable: the
    returned dictionary is the list of contacts Q1 asks you about.
    """
    centres = ligand.GetConformer().GetPositions()
    heavy = np.array([i for i, atom in enumerate(ligand.GetAtoms())
                      if atom.GetAtomicNum() > 1])
    centres = centres[heavy]
    found = {}
    for resi, resn, xyz in receptor_atoms(grid):
        if np.min(np.linalg.norm(centres - np.array(xyz), axis=1)) <= cutoff:
            found[resi] = resn
    return dict(sorted(found.items()))


def view_site(grid, extra_sdf=None, extra_label=None, width=760, height=460, show_pocket=True):
    """Show the receptor, its native ligand, and optionally one more molecule."""
    native_sdf = (DATA / "native" / f"{grid}_native_ligand.sdf").read_text()
    native = Chem.MolFromMolBlock(native_sdf, removeHs=False)

    view = py3Dmol.view(width=width, height=height)
    view.addModel((DATA / "receptors" / f"{grid}_receptor_prepared.pdb").read_text(), "pdb")
    view.setStyle({"model": 0}, {"cartoon": {"color": "lightgrey", "opacity": 0.75}})
    view.addModel(native_sdf, "sdf")
    view.setStyle({"model": 1}, {"stick": {"colorscheme": "orangeCarbon", "radius": 0.18}})

    if show_pocket:
        probe = Chem.MolFromMolBlock(extra_sdf, removeHs=False) if extra_sdf else native
        pocket = {"resi": list(pocket_residues(grid, probe)), "model": 0}
        view.addStyle(pocket, {"stick": {"colorscheme": "lightgreyCarbon", "radius": 0.12}})
        view.addResLabels(pocket, {"fontSize": 10, "showBackground": False, "fontColor": "black"})

    if extra_sdf is not None:
        view.addModel(extra_sdf, "sdf")
        view.setStyle({"model": 2}, {"stick": {"colorscheme": "cyanCarbon", "radius": 0.18}})

    view.zoomTo({"model": 1})
    view.zoom(0.75)   # pull back so the surrounding pocket stays in frame
    return view.show()
''')

code('''
STRUCTURE = "8TZQ"  #@param ["8IRS", "8TZQ", "9BS9"]

print(f"{STRUCTURE}: {SETUP['grids'][STRUCTURE]['ligand']} "
      f"({SETUP['grids'][STRUCTURE]['resolution_A']} A). "
      "Ligand in orange, pocket residues labelled.")
view_site(STRUCTURE)
''')

code('''
# The same contacts as a list — this is the raw material for Q1.
for grid in GRIDS:
    native = Chem.MolFromMolBlock((DATA / "native" / f"{grid}_native_ligand.sdf").read_text(),
                                  removeHs=False)
    contacts = pocket_residues(grid, native)
    print(f"{grid} ({SETUP['grids'][grid]['ligand']}): "
          + ", ".join(f"{resn}{resi}" for resi, resn in contacts.items()))
''')


question("Q1",
         "For dopamine (8TZQ), rotigotine (8IRS) and LSD (9BS9), identify the ligand groups "
         "and the receptor residues involved in the key interactions. Which interaction is "
         "shared by all three agonists, and which residue makes it? Which parts of the "
         "pocket are used only by the larger ligands?",
         "Results and Discussion slides")

# ---------------------------------------------------------------- 3. preparation / Q2

md("""
## 3. What preparation did to the receptor

An experimental structure is a model built into electron density. It does not tell you
where the hydrogens are, and at 3 Å resolution it often does not pin down which way an
asparagine, glutamine or histidine side chain is turned. Docking needs all of that decided,
because hydrogen bonds are directional.

Histidine is the awkward one. It can carry its proton on ND1 (**HID**), on NE2 (**HIE**),
or on both if it is protonated and positively charged (**HIP**). The choice flips which
nitrogen donates and which accepts — and therefore what can bind.

Look at His393 in each prepared structure — change the structure in the dropdown and press
play again. The hydrogens you see were added by preparation; they are a decision somebody
made, not an experimental observation.
""")

code('''
def view_residue(grid, resi, radius=6.0):
    """Zoom in on one residue of the prepared receptor, hydrogens included."""
    pdb = (DATA / "receptors" / f"{grid}_receptor_prepared.pdb").read_text()
    view = py3Dmol.view(width=760, height=460)
    view.addModel(pdb, "pdb")
    view.setStyle({}, {"cartoon": {"color": "lightgrey", "opacity": 0.5}})
    target = {"resi": resi}
    view.addStyle(target, {"stick": {"colorscheme": "yellowCarbon", "radius": 0.2}})
    # "within" works here because everything is in one model.
    view.addStyle({"within": {"distance": radius, "sel": target}},
                  {"stick": {"colorscheme": "lightgreyCarbon", "radius": 0.1}})
    view.addResLabels(target, {"fontSize": 12, "showBackground": False, "fontColor": "black"})
    view.zoomTo(target)
    return view.show()


RESIDUE_STRUCTURE = "8IRS"  #@param ["8IRS", "8TZQ", "9BS9"]
RESIDUE_NUMBER = 393  #@param {type:"integer"}

view_residue(RESIDUE_STRUCTURE, RESIDUE_NUMBER)
''')

code('''
# What Vina actually reads. In PDBQT, polar hydrogens have atom type HD.
for grid in GRIDS:
    lines = (DATA / "receptors" / f"{grid}_receptor.pdbqt").read_text().splitlines()
    atoms = [line for line in lines if line.startswith(("ATOM", "HETATM"))]
    polar = [line for line in atoms if line.split()[-1] == "HD"]
    print(f"{grid}: {len(atoms) - len(polar)} heavy atoms, {len(polar)} polar hydrogens")

print("\\nNon-polar hydrogens are merged into the carbon they sit on — they cannot")
print("hydrogen-bond, so the scoring function does not need them individually.")
''')

question("Q2",
         "Inspect His393 in the prepared 8IRS, 8TZQ and 9BS9 structures. For each, is H on "
         "ND1, on NE2, or on both? Assign HID, HIE or HIP accordingly. Does your assignment "
         "agree across the three structures, and if not, what would that disagreement do to "
         "a ligand that hydrogen-bonds to this residue? Separately: why does Vina keep only "
         "polar hydrogens?",
         "Method and Results slides")

# ---------------------------------------------------------------- 4. redocking / Q3

md("""
## 4. Redocking — can the protocol recover a pose we already know?

Before trusting docking on an unknown molecule, test it on a known one. Take the native
ligand out of its own structure, prepare it from scratch, dock it back in, and see whether
it lands where the crystallographers put it.

**RMSD** is the root-mean-square distance between the docked heavy atoms and the
experimental ones, in Ångström. Below 2 Å is the usual threshold for "essentially correct".

Start with the calculations that were already run for you — nine combinations, every ligand
into every receptor. The diagonal is redocking.
""")

code('''
results = pd.read_csv(DATA / "results.csv")
native = results[results.native_pair].copy()
display(native[["receptor", "ligand_name", "top_vina_score",
                "top_RMSD_A", "best_RMSD_A", "best_RMSD_pose_rank"]]
        .round(2).reset_index(drop=True))

for _, row in native.iterrows():
    verdict = "PASS" if row.top_RMSD_A < 2 else "FAIL"
    print(f"  {row.receptor} / {row.ligand_name:11s} top pose {row.top_RMSD_A:5.2f} A -> {verdict}"
          f"   (best saved pose {row.best_RMSD_A:.2f} A at rank {int(row.best_RMSD_pose_rank)})")
''')

md("""
One of those three fails, and *how* it fails is the interesting part. Look at the poses
themselves: pose 1 is what docking would hand you if you never looked further.
""")

code('''
reference_poses, reference = load_poses(DATA / "reference")

def crystal_ligand(grid):
    """The experimental coordinates — the answer a redocked pose is judged against."""
    return Chem.SDMolSupplier(str(DATA / "native" / f"{grid}_native_aligned.sdf"),
                              removeHs=False)[0]


def reference_rmsd(grid, pose):
    return heavy_atom_rmsd(crystal_ligand(grid), pose)


def view_redocking(grid, pose_rank=1):
    """Overlay one redocked pose (cyan) on the experimental ligand (orange)."""
    mol = reference_poses[(grid, grid, pose_rank)]
    score = mol.GetDoubleProp("vina_affinity")
    return view_site(grid, Chem.MolToMolBlock(mol), f"redocked pose {pose_rank}, {score:.2f} kcal/mol")


print(f"{len(reference)} reference poses loaded.")
''')

code('''
# Dopamine is small and nearly symmetric, so pose 1 and pose 2 differ in a way
# that matters. Compare them.
REDOCKED_STRUCTURE = "8TZQ"  #@param ["8IRS", "8TZQ", "9BS9"]
REDOCKED_POSE = 2  #@param {type:"slider", min:1, max:10, step:1}

mol = reference_poses[(REDOCKED_STRUCTURE, REDOCKED_STRUCTURE, REDOCKED_POSE)]
rmsd = reference_rmsd(REDOCKED_STRUCTURE, mol)
print(f"Pose {REDOCKED_POSE}: {mol.GetDoubleProp('vina_affinity'):.2f} kcal/mol, "
      f"{rmsd:.2f} A from the experimental pose"
      f"{'  <- within 2 A, essentially correct' if rmsd < 2 else ''}")
view_redocking(REDOCKED_STRUCTURE, REDOCKED_POSE)
''')

question("Q3",
         "For dopamine into 8TZQ, compare poses 1 and 2 with the experimental reference, "
         "and give the scores and RMSDs. Which pose is right? What did the search achieve "
         "that the scoring function then failed to rank correctly? What does this tell you "
         "about trusting the top-ranked pose of a compound whose answer you do not know?",
         "Results and Discussion slides")

# ---------------------------------------------------------------- 5. sampling / Q4

md("""
## 5. Run it yourself — how much search effort do you need?

Now you drive Vina. `exhaustiveness` controls how hard it looks: higher means more starting
points and more time. The question is where the extra time stops buying anything.

The seed is fixed at 42, so the only thing changing between runs is the search effort.

Pick the structure to experiment on. **8TZQ is the interesting one** — it is where the top
pose and the best pose disagree. Run it there first, and if you have time, repeat with 8IRS
or 9BS9 to see a case that behaves well.
""")

code('''
CONTROL_GRID = "8TZQ"  #@param ["8IRS", "8TZQ", "9BS9"]

print(f"Control: redocking {SETUP['grids'][CONTROL_GRID]['ligand']} into {CONTROL_GRID}")
print("8TZQ is the interesting one — it is where the top pose and the best pose disagree.")
''')

code('''
def run_vina(receptor, ligand, folder, exhaustiveness=8, seed=42, num_modes=10,
             cpu=1, timeout=1800, reuse=True):
    """Run one docking into the lab's box. Returns the elapsed seconds.

    Already-finished runs are reused, so re-running this notebook after a
    session timeout does not redo work that is sitting in your results folder.
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    out, stamp = folder / "poses.pdbqt", folder / "elapsed.txt"
    if reuse and out.exists() and stamp.exists():
        return float(stamp.read_text()), True

    command = [str(VINA), "--receptor", str(receptor), "--ligand", str(ligand),
               "--out", str(out), "--seed", str(seed), "--cpu", str(cpu),
               "--exhaustiveness", str(exhaustiveness), "--num_modes", str(num_modes),
               "--energy_range", str(SETUP["energy_range"])]
    for axis, centre, size in zip("xyz", SETUP["box_center"], SETUP["box_size"]):
        command += [f"--center_{axis}", str(centre), f"--size_{axis}", str(size)]

    start = time.perf_counter()
    done = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    elapsed = time.perf_counter() - start
    (folder / "vina.log").write_text(done.stdout + done.stderr)
    if done.returncode != 0:
        raise RuntimeError(f"Vina failed; see {folder / 'vina.log'}\\n{done.stderr[-800:]}")
    stamp.write_text(str(elapsed))
    return elapsed, False


def read_poses(pdbqt_path):
    """Rebuild the docked poses as proper molecules, with bond orders.

    PDBQT does not store bond orders. Meeko wrote the SMILES into the file during
    preparation, so it can map the coordinates back onto the real chemistry.
    """
    text = Path(pdbqt_path).read_text()
    scores = [float(v) for v in re.findall(r"REMARK VINA RESULT:\\s+(-?[\\d.]+)", text)]
    molecules = RDKitMolCreate.from_pdbqt_mol(PDBQTMolecule(text, skip_typing=True))
    if len(molecules) != 1 or molecules[0] is None:
        raise ValueError(f"Could not rebuild the ligand from {pdbqt_path}")
    mol = molecules[0]
    return list(zip(scores, [Chem.Mol(mol, confId=c.GetId()) for c in mol.GetConformers()]))


print("Docking tools ready.")
''')

code('''
control_receptor = (DATA / "receptors" / f"{CONTROL_GRID}_receptor.pdbqt").resolve()
control_ligand = (DATA / "native" / f"{CONTROL_GRID}_native_ligand.pdbqt").resolve()
crystal = Chem.SDMolSupplier(str(DATA / "native" / f"{CONTROL_GRID}_native_aligned.sdf"),
                             removeHs=False)[0]

sampling_rows = []
for exhaustiveness in (1, 2, 8, 16):
    seconds, reused = run_vina(control_receptor, control_ligand,
                               WORK / f"sampling/{CONTROL_GRID}_exh_{exhaustiveness}",
                               exhaustiveness=exhaustiveness)
    poses = read_poses(WORK / f"sampling/{CONTROL_GRID}_exh_{exhaustiveness}/poses.pdbqt")
    rmsds = [heavy_atom_rmsd(crystal, pose) for _, pose in poses]
    sampling_rows.append({"exhaustiveness": exhaustiveness, "seconds": round(seconds, 1),
                          "top_score": poses[0][0], "top_RMSD_A": round(rmsds[0], 2),
                          "best_RMSD_A": round(min(rmsds), 2),
                          "best_RMSD_pose": int(np.argmin(rmsds)) + 1, "poses": len(poses)})
    print(f"  exhaustiveness {exhaustiveness:2d}: {seconds:5.1f} s"
          f"{' (reused)' if reused else ''}, top {poses[0][0]:.2f} kcal/mol, "
          f"top RMSD {rmsds[0]:.2f} A, best RMSD {min(rmsds):.2f} A")

sampling = pd.DataFrame(sampling_rows)
sampling.to_csv(WORK / f"sampling_{CONTROL_GRID}.csv", index=False)
display(sampling)
''')

code('''
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
axes[0].plot(sampling.exhaustiveness, sampling.seconds, "o-")
axes[0].set_xlabel("exhaustiveness"); axes[0].set_ylabel("seconds"); axes[0].set_title("Cost")
axes[1].plot(sampling.exhaustiveness, sampling.top_RMSD_A, "o-", label="top-ranked pose")
axes[1].plot(sampling.exhaustiveness, sampling.best_RMSD_A, "s--", label="best saved pose")
axes[1].axhline(2.0, color="k", ls=":", label="2 A threshold")
axes[1].set_xlabel("exhaustiveness"); axes[1].set_ylabel("RMSD to experiment (A)")
axes[1].set_title(f"Benefit — {CONTROL_GRID}"); axes[1].legend(fontsize=8)
fig.tight_layout()
plt.show()

top, best = sampling.top_RMSD_A.iloc[-1], sampling.best_RMSD_A.iloc[-1]
if top < 2:
    print("At exhaustiveness 16 the top pose is correct: sampling and scoring both worked.")
elif best < 2:
    print("At exhaustiveness 16 the correct pose was FOUND but not ranked first.")
    print("That is a scoring failure, not a sampling failure. More search will not fix it.")
else:
    print("Even at exhaustiveness 16 the correct pose was never found: a sampling failure.")
''')

question("Q4",
         "Record the pair, the seed, and for each exhaustiveness the runtime, the "
         "first-ranked RMSD, the best saved RMSD and the scores. Where does extra search "
         "effort stop improving the result? Now separate the two failure modes: if the best "
         "saved pose is close to experiment but the top-ranked one is not, is that sampling "
         "or scoring? What evidence in your table distinguishes them, and what would you "
         "change to fix each?",
         "Summarise in Results; full search-effort table in the backup slides")

# ---------------------------------------------------------------- 6. crossdocking / Q5

md("""
## 6. Cross-docking — will the protocol transfer?

A compound you want to screen will not arrive with its own experimental D2 structure. You
must dock it into a structure solved with *something else* bound. Cross-docking tests
exactly that.

Read the matrices as **rows = ligand, columns = receptor**. The diagonal is the redocking
you have just been doing.
""")

code('''
top_rmsd = pd.read_csv(DATA / "crossdocking_top_RMSD.csv", index_col=0)
best_rmsd = pd.read_csv(DATA / "crossdocking_best_RMSD.csv", index_col=0)

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8))
for ax, frame, title in zip(axes, (top_rmsd, best_rmsd), ("First-ranked pose", "Best saved pose")):
    image = ax.imshow(frame.values, cmap="RdYlGn_r", vmin=0, vmax=8)
    ax.set_xticks(range(len(frame.columns)), frame.columns)
    ax.set_yticks(range(len(frame.index)), frame.index)
    ax.set_xlabel("receptor"); ax.set_ylabel("ligand"); ax.set_title(f"{title} RMSD (A)")
    for i in range(frame.shape[0]):
        for j in range(frame.shape[1]):
            ax.text(j, i, f"{frame.values[i, j]:.1f}", ha="center", va="center", fontsize=9)
    fig.colorbar(image, ax=ax, shrink=0.8)
fig.tight_layout()
plt.show()

display(top_rmsd.round(2))
''')

question("Q5",
         "Which transfers worked and which failed? Does good redocking on the diagonal "
         "predict that a receptor will handle the other ligands well? Use the structures "
         "from Q1 to explain why a particular receptor conformation accommodates or rejects "
         "a given ligand. On this evidence alone, which structure would you screen against?",
         "Interpret in Results and Discussion; both matrices in the backup slides")

# ---------------------------------------------------------------- 7. decoys / Q6

md("""
## 7. Decoys — what makes a fair test?

Recovering a pose is encouraging, but your assay colleagues want a *ranked list*. The test
is retrospective: mix compounds known to be active at D2 with compounds presumed inactive,
dock everything, rank by score, and ask whether the actives come out near the top.

The benchmark is **30 known D2 agonists from ChEMBL and 1,500 property-matched decoys**.
Matched means each decoy resembles an active in molecular weight, logP and charge, but has
different topology — so a grid cannot win simply by preferring large greasy molecules.

Each compound may have been prepared in several protonation or tautomer states. A compound
counts at its **best-scoring state**, which is what you would do in a real campaign.
""")

code('''
scores = pd.read_csv(DATA / "benchmark_scores.csv")
print(f"{len(scores)} docked states, {scores.compound_id.nunique()} compounds, "
      f"{scores[scores.active == 1].compound_id.nunique()} of them active")

ranked = (scores.groupby(["grid", "compound_id"], as_index=False)
                .agg(vina_affinity=("vina_affinity", "min"), active=("active", "max")))

fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
bins = np.arange(-13, -2, 0.5)
for ax, grid in zip(axes, GRIDS):
    part = ranked[ranked.grid == grid]
    for label, name, colour in [(0, "decoys", "lightsteelblue"), (1, "actives", "firebrick")]:
        values = part[part.active == label].vina_affinity
        # Normalised: 1,500 decoys and 30 actives cannot be compared as raw counts.
        ax.hist(values, bins=bins, density=True, alpha=0.6, color=colour,
                label=f"{name} (n={len(values)})")
    ax.set_title(f"{grid} — {SETUP['grids'][grid]['ligand']}")
    ax.set_xlabel("best Vina score (kcal/mol)")
axes[0].set_ylabel("fraction of compounds")
axes[0].legend(fontsize=8)
fig.tight_layout()
plt.show()
''')

question("Q6",
         "Why are the decoys property-matched to the actives rather than picked at random? "
         "What would a high enrichment mean if the decoys were much smaller and more polar "
         "than the actives? Why do we plot normalised fractions above rather than raw "
         "counts, and what does it mean that the decoys are only *presumed* inactive?",
         "Discussion slides")

# ---------------------------------------------------------------- 8. enrichment / Q7

md("""
## 8. Enrichment — does the grid recognise actives?

Walk down the ranked list from the best score. Every time you meet an active, step **up**;
every time you meet a decoy, step **right**. Dividing each axis by its total puts the curve
on 0–1, so it does not depend on how many decoys you happened to include.

- **ROC-AUC** is the area under that curve. 0.5 is random, 1.0 is perfect. It describes the
  *whole* list.
- **EF at x%** is how many times more actives you find in the top x% than random picking
  would give. This is the number that matters when the assay can test only a handful.
""")

code('''
from sklearn.metrics import roc_auc_score, roc_curve


def enrichment_factor(frame, fraction):
    """Actives in the top `fraction` of the list, relative to random picking.

    The top slice is rounded up, and the expected number of actives is counted
    for that same slice, so EF and the hit count refer to the same compounds.
    1,530 compounds at 1% means the top 16.
    """
    ordered = frame.sort_values("vina_affinity")
    n_top = math.ceil(len(ordered) * fraction)
    hits = int(ordered.head(n_top).active.sum())
    expected = n_top * ordered.active.mean()
    return n_top, hits, hits / expected if expected else float("nan")


rows = []
fig, ax = plt.subplots(figsize=(5, 5))
for grid in GRIDS:
    part = ranked[ranked.grid == grid]
    # Vina scores are negative-is-better, so flip the sign for ROC.
    auc = roc_auc_score(part.active, -part.vina_affinity)
    fpr, tpr, _ = roc_curve(part.active, -part.vina_affinity)
    ax.plot(fpr, tpr, label=f"{grid}  AUC = {auc:.2f}")
    row = {"grid": grid, "ROC_AUC": round(auc, 3)}
    for fraction in (0.01, 0.05, 0.10):
        percent = int(fraction * 100)
        n_top, hits, ef = enrichment_factor(part, fraction)
        row[f"top_{percent}%_n"] = n_top
        row[f"hits_top_{percent}%"] = hits
        row[f"EF{percent}%"] = round(ef, 2)
    rows.append(row)

ax.plot([0, 1], [0, 1], "k--", lw=1, label="random")
ax.set_xlabel("false positive rate (decoys retrieved)")
ax.set_ylabel("true positive rate (actives retrieved)")
ax.set_title("30 actives vs 1,500 matched decoys")
ax.legend()
fig.tight_layout()
plt.show()

enrichment = pd.DataFrame(rows)
display(enrichment)
''')

question("Q7",
         "Explain in your own words how the ROC curve above is built from a ranked list: "
         "when do you step up, when do you step right, and why divide by the totals? Then "
         "work EF5% out by hand for one grid from the table: how many compounds are in the "
         "top 5%, how many are active, and how many would you expect by chance? Which grid "
         "retrieves most actives within a small testing budget, and does that agree with "
         "the whole-list ROC-AUC?",
         "Metrics in Results; the worked ROC and EF5% steps in the backup slides")

# ---------------------------------------------------------------- 9. grid choice / Q8

md("""
## 9. Commit to a grid — before you look at the rankings

This is a decision, and the order matters. Choose **one** structure and justify it with the
evidence you have gathered: redocking (Q3), search behaviour (Q4), transferability (Q5) and
enrichment (Q7). Choosing after seeing the screening results is picking the answer you
like, not applying a method.

Choose it in the dropdown below. Everything from here on uses it.
""")

code('''
MY_GRID = "8IRS"  #@param ["8IRS", "8TZQ", "9BS9"]

RECEPTOR = (DATA / "receptors" / f"{MY_GRID}_receptor.pdbqt").resolve()
print(f"Screening grid: {MY_GRID} ({SETUP['grids'][MY_GRID]['ligand']})")
display(enrichment[enrichment.grid == MY_GRID])
''')

question("Q8",
         "State the grid you chose and defend it on three grounds: the redocking and "
         "cross-docking evidence, the enrichment metrics, and the receptor conformation "
         "with the kind of compound it is likely to favour. Name one weakness of your "
         "choice that a colleague could reasonably raise.",
         "Results and Discussion slides")

# ---------------------------------------------------------------- 10. screening / Q9

md("""
## 10. Screen the blind library

Here is the library you are screening: **100 compounds with their identities withheld**,
`VS001` to `VS100`. Some are real D2 agonists from the literature and some are decoys, and
you are not told which — exactly your position before an assay reports back. All of them
have been docked into all three grids.

Your colleagues can test **five**. Rank by score, then *look at the poses*: a good score
with a pose that makes none of the interactions you identified in Q1 is a score to
distrust.
""")

code('''
compounds = pd.read_csv(DATA / "library_compounds.csv").rename(columns={"compound_id": "ligand_id"})
shortlist = (library[library.grid == MY_GRID]
             .sort_values("vina_affinity")
             .merge(compounds, on="ligand_id", how="left")
             .reset_index(drop=True))
shortlist.insert(0, "rank", shortlist.index + 1)
display(shortlist.head(20)[["rank", "ligand_id", "vina_affinity", "SMILES"]])
''')

md("""
Now look at the poses themselves, not just the numbers. Move the slider to walk down the
ranking and press play again for each one. Ask of every compound: does its basic nitrogen
reach the aspartate you identified in Q1? Does the pose fill the pocket, or is part of it
hanging into solvent? A good score with a pose that makes none of the native interactions
is a score to distrust — and saying so is exactly what Q9 is asking for.
""")

code('''
LOOK_AT_RANK = 1  #@param {type:"slider", min:1, max:20, step:1}

COMPOUND = shortlist.ligand_id.iloc[LOOK_AT_RANK - 1]
mol = library_poses[(MY_GRID, COMPOUND, 1)]
print(f"{COMPOUND}: {mol.GetDoubleProp('vina_affinity'):.2f} kcal/mol in {MY_GRID}")
print("SMILES:", Chem.MolToSmiles(Chem.RemoveHs(mol)))
view_site(MY_GRID, Chem.MolToMolBlock(mol), f"{COMPOUND} pose 1")
''')

code('''
#@markdown Your five nominations, best first, each with a one-line structural reason.
NOMINATION_1 = "VS004"  #@param {type:"string"}
REASON_1 = ""  #@param {type:"string"}
NOMINATION_2 = "VS015"  #@param {type:"string"}
REASON_2 = ""  #@param {type:"string"}
NOMINATION_3 = "VS082"  #@param {type:"string"}
REASON_3 = ""  #@param {type:"string"}
NOMINATION_4 = "VS058"  #@param {type:"string"}
REASON_4 = ""  #@param {type:"string"}
NOMINATION_5 = "VS011"  #@param {type:"string"}
REASON_5 = ""  #@param {type:"string"}

NOMINATIONS = {NOMINATION_1: REASON_1, NOMINATION_2: REASON_2, NOMINATION_3: REASON_3,
               NOMINATION_4: REASON_4, NOMINATION_5: REASON_5}
unknown = [c for c in NOMINATIONS if c not in set(shortlist.ligand_id)]
if unknown:
    raise ValueError(f"Not compounds in this library: {unknown}")

chosen = shortlist[shortlist.ligand_id.isin(NOMINATIONS)][["rank", "ligand_id", "vina_affinity", "SMILES"]].copy()
chosen["reason"] = chosen.ligand_id.map(NOMINATIONS)
chosen["grid"] = MY_GRID
chosen.to_csv(WORK / "my_nominations.csv", index=False)
display(chosen)
print("Saved to", WORK / "my_nominations.csv")
''')

question("Q9",
         "List your five compound IDs, the grid, and the pose-based reason for each. Which "
         "of the interactions from Q1 does each nomination reproduce? Did you reject any "
         "compound that scored well, and on what structural grounds? Given your Q7 numbers, "
         "how confident are you that the top of this list is enriched in real actives?",
         "Results and Discussion slides")

# ---------------------------------------------------------------- 11. design / Q10

md("""
## 11. Design your own molecules and dock them

Your medicinal chemist asks what to make next. Propose molecules, prepare them exactly as
the library was prepared, and dock them into your chosen grid.

Paste them into the boxes as **SMILES**. If you are not fluent in SMILES, draw the molecule at
[pubchem.ncbi.nlm.nih.gov//edit3](https://pubchem.ncbi.nlm.nih.gov//edit3) and copy the
string out, or start from one of your Q9 nominations and modify it.

From the biology: D2 agonists essentially always carry a **basic nitrogen** that is
protonated at physiological pH and makes a salt bridge to **Asp114**. Your Q1 answer
describes the rest of the pocket.

Keep the list to **5–20 molecules** — this is where the time goes.
""")

code('''
#@markdown Paste a SMILES string for each molecule you want to dock.
#@markdown Leave a box empty to skip it. Five is plenty; the examples are
#@markdown rotigotine analogues, so replace them with your own designs.
DESIGN_1_SMILES = "CCCN(CCc1cccs1)C1CCc2c(O)cccc2C1"  #@param {type:"string"}
DESIGN_2_SMILES = "CCCN(CCc1ccco1)C1CCc2c(O)cccc2C1"  #@param {type:"string"}
DESIGN_3_SMILES = "CCCN(CCc1ccccc1)C1CCc2c(O)cccc2C1"  #@param {type:"string"}
DESIGN_4_SMILES = ""  #@param {type:"string"}
DESIGN_5_SMILES = ""  #@param {type:"string"}

MY_MOLECULES = {f"design_{i}": s.strip() for i, s in enumerate(
    [DESIGN_1_SMILES, DESIGN_2_SMILES, DESIGN_3_SMILES, DESIGN_4_SMILES, DESIGN_5_SMILES], 1)
    if s.strip()}
if not MY_MOLECULES:
    raise ValueError("Enter at least one SMILES string above.")

sketches = []
for name, smiles in MY_MOLECULES.items():
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"{name}: not a valid SMILES -> {smiles}")
    mol.SetProp("_Name", name)
    sketches.append(mol)

print(f"{len(sketches)} molecules")
Draw.MolsToGridImage(sketches, molsPerRow=4, subImgSize=(260, 220),
                     legends=[m.GetProp("_Name") for m in sketches])
''')

md("""
### Prepare them

Preparation decides what chemistry is actually docked: strip counter-ions, pick the
tautomer, protonate at pH 7, generate a 3D conformer. A molecule can come out as more than
one state — a nitrogen that may or may not be protonated gives two — and each is docked
separately, with the compound counting at its best state, exactly as in Section 7.

These are the same MolSanitizer settings used for the library, so your molecules are
treated identically to the compounds you screened.
""")

code('''
def prepare(name, smiles, folder):
    """SMILES -> one or more prepared PDBQT states, at pH 7."""
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    existing = sorted(folder.rglob("*.pdbqt"))
    if existing:
        return existing
    source = folder / "input.smi"
    source.write_text(f"{Chem.MolToSmiles(Chem.MolFromSmiles(smiles))} {name}\\n")
    command = [sys.executable, "-m", "msani.cli", "-i", str(source),
               "--removesalts", "--no-neutralize", "--tautomers", "--no-stereoisomers",
               "--protonation", "--pH", "7", "--pH_range", "0",
               "--gen3d", "--format", "pdbqt", "sdf", "--method", "rdkit",
               "--numconfs", "1", "--nringconfs", "1", "--numcores", "1", "--timeout", "30"]
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=300)
    (folder / "preparation.log").write_text(done.stdout + done.stderr)
    states = sorted(folder.rglob("*.pdbqt"))
    if not states:
        raise RuntimeError(f"{name}: preparation produced nothing; see {folder / 'preparation.log'}")
    return states


prepared = {}
for name, smiles in MY_MOLECULES.items():
    states = prepare(name, smiles, WORK / "prepared" / name)
    prepared[name] = states
    charges = [Chem.GetFormalCharge(
        RDKitMolCreate.from_pdbqt_mol(PDBQTMolecule(s.read_text(), skip_typing=True))[0])
        for s in states]
    print(f"{name}: {len(states)} state(s), formal charge {charges}")
''')

md("""
### Dock them

Exhaustiveness 8 and the same box as the library, so your scores are directly comparable
with everything above. Roughly 30–60 seconds per state. Finished runs are reused.
""")

code('''
rows, best_poses = [], {}
for name, states in prepared.items():
    for state in states:
        folder = WORK / "docked" / name / state.stem
        seconds, reused = run_vina(RECEPTOR, state, folder, exhaustiveness=8)
        poses = read_poses(folder / "poses.pdbqt")
        rows.append({"name": name, "state": state.stem, "vina_affinity": poses[0][0],
                     "poses": len(poses), "seconds": round(seconds, 1)})
        best_poses[(name, state.stem)] = poses
        print(f"  {name}/{state.stem}: {poses[0][0]:.2f} kcal/mol in {seconds:.0f} s"
              f"{' (reused)' if reused else ''}")

docked = pd.DataFrame(rows)
summary = (docked.sort_values("vina_affinity").groupby("name", as_index=False).first()
                 .sort_values("vina_affinity").reset_index(drop=True))
summary.to_csv(WORK / "my_designs_scores.csv", index=False)
display(summary)
''')

md("""
### Put the scores in context

A score on its own means little. Compare against the library you just screened and against
the native ligand. If your design does not beat the compounds you nominated in Q9, say so —
that is a result, not a failure.
""")

code('''
library_scores = library[library.grid == MY_GRID].vina_affinity.values
native_score = results[(results.receptor == MY_GRID) &
                       (results.ligand == MY_GRID)].top_vina_score.iloc[0]

fig, ax = plt.subplots(figsize=(8, 3.8))
ax.hist(library_scores, bins=np.arange(-12, -3, 0.4), color="lightsteelblue",
        label=f"blind library in {MY_GRID} (n={len(library_scores)})")
ax.axvline(native_score, color="darkorange", lw=2,
           label=f"native {SETUP['grids'][MY_GRID]['ligand']} ({native_score:.1f})")
for _, row in summary.iterrows():
    ax.axvline(row.vina_affinity, color="firebrick", lw=1.5, ls="--")
    ax.text(row.vina_affinity, ax.get_ylim()[1] * 0.92, f" {row['name']}",
            rotation=90, fontsize=8, color="firebrick", va="top")
ax.set_xlabel("Vina score (kcal/mol)"); ax.set_ylabel("compounds")
ax.set_title("Your designs against the screened library")
ax.legend(fontsize=8, loc="upper left")
fig.tight_layout()
plt.show()

for _, row in summary.iterrows():
    better = 100 * np.mean(library_scores > row.vina_affinity)
    print(f"{row['name']}: scores better than {better:.0f}% of the library")
''')

md("""
### Look at the pose, and take your screenshot

A score you cannot explain structurally is a score you should not present. You need **at
least one 3D screenshot of your nominated design in the binding site** for the deck. Rotate
until the key interaction is visible, then use your operating system's screenshot tool.
""")

code('''
SHOW_DESIGN = 1  #@param {type:"slider", min:1, max:5, step:1}

DESIGN = summary.name.iloc[min(SHOW_DESIGN, len(summary)) - 1]
state = summary[summary.name == DESIGN].state.iloc[0]
score, pose = best_poses[(DESIGN, state)][0]

view = py3Dmol.view(width=820, height=520)
view.addModel((DATA / "receptors" / f"{MY_GRID}_receptor_prepared.pdb").read_text(), "pdb")
view.setStyle({"model": 0}, {"cartoon": {"color": "lightgrey", "opacity": 0.6}})
view.addModel((DATA / "native" / f"{MY_GRID}_native_ligand.sdf").read_text(), "sdf")
view.setStyle({"model": 1}, {"stick": {"colorscheme": "orangeCarbon", "radius": 0.14}})
view.addModel(Chem.MolToMolBlock(pose), "sdf")
view.setStyle({"model": 2}, {"stick": {"colorscheme": "greenCarbon", "radius": 0.2}})
contacts = pocket_residues(MY_GRID, pose)
pocket = {"resi": list(contacts), "model": 0}
view.addStyle(pocket, {"stick": {"colorscheme": "lightgreyCarbon", "radius": 0.12}})
view.addResLabels(pocket, {"fontSize": 11, "showBackground": False, "fontColor": "black"})
view.zoomTo({"model": 2})
view.zoom(0.75)
view.show()

print(f"{DESIGN}: {score:.2f} kcal/mol, green. Native ligand in orange.")
print(f"SMILES: {MY_MOLECULES[DESIGN]}")
print("Contacts: " + ", ".join(f"{resn}{resi}" for resi, resn in contacts.items()))
''')

question("Q10",
         "Which native interactions did you set out to reproduce, and which ligand groups "
         "and protein residues are involved? State your design route: what did you modify, "
         "from what starting point, and why? Report each design's score, how it compares "
         "with the library and the native ligand, and whether the docked pose actually "
         "makes the interaction you designed for. Include your screenshot.",
         "Results and Discussion slides")

# ---------------------------------------------------------------- save

md("""
## 12. Save everything

One folder with your scores, poses and experiments. If you mounted Drive it is already
safe; otherwise **download it now**, before the session times out.
""")

code('''
bundle = {
    "screening_grid": MY_GRID,
    "control_grid": CONTROL_GRID,
    "nominations": NOMINATIONS,
    "molecules": MY_MOLECULES,
    "design_scores": summary.to_dict("records"),
    "sampling": sampling.to_dict("records"),
    "enrichment": enrichment.to_dict("records"),
    "engine": SETUP["engine"], "exhaustiveness": 8, "seed": 42,
}
(WORK / "my_results.json").write_text(json.dumps(bundle, indent=2, default=str))

# Poses as one SDF you can open in PyMOL or ChimeraX.
with Chem.SDWriter(str(WORK / "my_designs_poses.sdf")) as writer:
    for (name, state), poses in best_poses.items():
        for rank, (pose_score, pose) in enumerate(poses, start=1):
            pose.SetProp("_Name", f"{name}_{state}_pose{rank}")
            pose.SetProp("ligand_id", name)
            pose.SetIntProp("pose_rank", rank)
            pose.SetDoubleProp("vina_affinity", pose_score)
            pose.SetProp("grid", MY_GRID)
            writer.write(pose)

print("Saved to", WORK)
for item in sorted(WORK.rglob("*")):
    if item.is_file() and item.suffix in (".csv", ".json", ".sdf"):
        print("  ", item.relative_to(WORK))
''')

# ---------------------------------------------------------------- Q11

md("""
## 13. Your conclusion and the presentation

Your project leader must decide what the company tests next.
""")

question("Q11",
         "Nominate **one** molecule and the grid. Justify the decision from your own "
         "evidence across this notebook. Then specify what you would have measured: binding "
         "affinity, D2 functional response — agonist or antagonist, which docking cannot "
         "tell you — and selectivity against which related receptors, and why those.",
         "Discussion and Conclusion slides")

md("""
### A caution worth putting on a slide

Everything here is retrospective and computational. A docking score is not an affinity. The
decoys were *presumed* inactive and never tested. Your design has never been synthesised.
What docking bought you is a ranked shortlist and a structural hypothesis — genuinely
useful, and not the same thing as evidence that the molecule works.

### Deliverables

One PowerPoint deck per group, uploaded to Studium. Use annotated figures, not screenshots
of tables. Include **at least four relevant scientific references**, cited on the slides
where you use them, with authors, title, journal, year and DOI.
""")

# ----------------------------------------------------------------

notebook = {
    "cells": cells,
    "metadata": {
        "colab": {"provenance": [], "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(notebook, indent=1) + "\n")
print(f"wrote {OUT} ({len(cells)} cells)")
