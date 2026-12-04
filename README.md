# D2 Docking Lab — Colab edition (1BG349)

A structure-based virtual screening project you can run from home, in your browser.
Nothing to install.

**Target:** human dopamine D2 receptor (DRD2, UniProt P14416)
**Structures:** 8IRS (rotigotine), 8TZQ (dopamine), 9BS9 (LSD)
**Engine:** AutoDock Vina 1.2.7

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/phonglam3103/dockinglab_distributable/blob/main/notebooks/D2_Docking_Lab_1BG349.ipynb)

One notebook, start to finish: **`notebooks/D2_Docking_Lab_1BG349.ipynb`**

---

## For students

Click the badge. Then, **before anything else**, choose `File → Save a copy in Drive` —
Colab deletes a session when it times out, and unsaved work goes with it.

**You do not need to read or write any code.** Every step is a panel with a title, a play
button, and — where there is a choice to make — a dropdown, a slider or a text box. Press
play on each panel from the top, or use `Runtime → Run all` to run the whole lab and then
go back and change your own choices. Double-clicking a panel's title reveals the code
underneath, for anyone who wants to see it.

The assignment questions are **inside the notebook**, in the boxes marked Q1 to Q11,
numbered to match your brief. Write your answers in the markdown cell under each question.
Nothing is submitted automatically — you carry your answers into your group's PowerPoint
deck and upload that to Studium.

Budget about an hour. Most of it is reading and interpreting; sections 5 and 11 run
AutoDock Vina on the Colab machine and are where the time goes. Those sections **save their
results and skip work already done**, so if your session dies you can re-run from the top
without re-docking everything — as long as you mounted Drive at Step 0.

### Running it on your own computer instead

The notebook detects that it is not on Colab and uses the repository next to it. Python
3.10–3.14:

```bash
git clone https://github.com/phonglam3103/dockinglab_distributable.git
cd dockinglab_distributable
pip install -r requirements.txt
jupyter lab notebooks/D2_Docking_Lab_1BG349.ipynb
```

Vina binaries for Linux, macOS (Intel and Apple Silicon) and Windows are in `bin/`, and the
notebook picks the right one.

Docking, the data and the plots work offline once cloned. The **3D viewers do not**:
py3Dmol fetches 3Dmol.js from `cdn.jsdelivr.net` when a viewer first renders, so those
cells need an internet connection. Everything else in the notebook still runs without one.

---

## For instructors

### Repository layout

```
notebooks/D2_Docking_Lab_1BG349.ipynb   the lab, Q1-Q11 in brief order
tools/build_notebook.py                 generates that notebook — edit here, not the JSON
tools/conversion.py                     PDBQT -> SDF converter that produced data/
data/
  poses/                   blind classroom library, one gzipped SDF per grid
                           (100 compounds x 3 grids, best pose each)
  reference/               native and cross-docking runs, up to 10 poses each
  receptors/               prepared receptor PDBQT (docking) and PDB (display)
  native/                  co-crystallised ligands: receptor-frame display copy,
                           docking input, and experimental RMSD reference
  benchmark_scores.csv     full retrospective benchmark, scores only, 4,860 rows
  library_compounds.csv    blind library IDs and SMILES
  docking_setup.json       box, engine settings and structure metadata
  results.csv, redocking.csv, crossdocking_*.csv
bin/                       AutoDock Vina 1.2.7, four platforms
```

### The notebook is a set of Colab forms

Students see titles, play buttons and input widgets — not code. Every code cell carries
`#@title ... { display-mode: "form" }` and `"cellView": "form"`, and the choices that are
theirs to make are `#@param` widgets: grid dropdowns, a rank slider for walking down the
screening list, text boxes for the five nominations and for their designed SMILES. There is
no `input()` call anywhere, so `Runtime → Run all` completes without blocking.

Double-clicking a title still reveals the code, so nothing is actually hidden — it is out
of the way by default rather than removed. If you would rather a particular step showed its
code, change that cell's `display-mode` to `"both"` in `tools/build_notebook.py`.

### Editing the notebook

Edit `tools/build_notebook.py` and run it — the prose, the questions and the code live
there as readable Python rather than notebook JSON, which makes them diffable and
reviewable. Regenerate with:

```bash
python tools/build_notebook.py
```

The notebook is committed without outputs. Re-run it end to end after any edit.

### What is and is not here

The pose files were produced by `tools/conversion.py` from the full instructor repository.
That script reads every Vina PDBQT output for a grid, restores bond orders with Meeko from
the SMILES written into each prepared ligand, sorts poses by affinity, keeps the top *K*,
and writes one gzipped SDF per grid with `ligand_id`, `pose_rank`, `vina_affinity`, `grid`
and `source_file` properties. It validates a sample of the output against the originals on
atom count, molecular formula and affinity, and exits non-zero on any mismatch. It cannot
be re-run from this repository — it needs `data/d2/` from the instructor repository. See
`tools/README.md`.

**The answer key to the blind library is deliberately not in this repository**, so that the
Q9 screening exercise stays blind. It lives with the instructor materials as
`instructor_labels.csv` (`ligand_id,active` for `VS001`–`VS100`), and is regenerated by
`tools/conversion.py` as `labels.csv`. The notebook never reads it; the enrichment lesson
in section 8 uses `benchmark_scores.csv`, where actives and decoys are labelled by design.

The classroom library is anonymised: compounds are `VS001`–`VS100` and the source
identities are not in this repository.

### Expected results

The seed is fixed at 42, so students should reproduce these exactly.

Enrichment, 30 actives against 1,500 matched decoys, compounds scored at their best state:

| Grid | ROC-AUC | EF1% | EF5% | EF10% |
|---|---|---|---|---|
| 8IRS | 0.695 | 6.38 | 2.65 | 2.33 |
| 8TZQ | 0.604 | 3.19 | 2.65 | 1.67 |
| 9BS9 | 0.647 | 3.19 | 3.31 | 3.00 |

Redocking, native pairs:

| Grid | Ligand | Top pose | Best saved pose | Verdict |
|---|---|---|---|---|
| 8IRS | rotigotine | 1.98 Å | 0.40 Å, rank 2 | pass |
| 8TZQ | dopamine | 2.06 Å | 0.29 Å, rank 2 | fails at the 2 Å line |
| 9BS9 | LSD | 0.46 Å | 0.46 Å, rank 1 | pass |

Verified on Colab: the live redocking in section 5 reproduces the reference row above
to three decimals (top score -6.131, top RMSD 2.06 Å, best RMSD 0.29 Å at exhaustiveness
8), because Colab runs the same `vina_1.2.7_linux_x86_64` binary the reference was
computed with.

**Students running locally on macOS will differ slightly** — the same seed on a different
platform gave -6.17 / 2.07 / 0.21 on an Apple Silicon Mac. The conclusions are identical
and the tables above are read from shipped CSV files so they never vary, but do not ask
students to match live docking numbers to two decimals unless they are on Colab.

**8TZQ failing its own redocking is deliberate**, and sections 4 and 5 are built around it.
The search finds the right pose and puts it at rank 2; the scoring function ranks a wrong
pose first. Students should be able to name that as a scoring failure rather than a
sampling failure.

The search experiment in section 5 defaults to 8TZQ because it shows both failure modes in
one table. Measured on Colab's free CPU tier:

| exhaustiveness | time | top RMSD | best RMSD | what it shows |
|---|---|---|---|---|
| 1 | 2.4 s | 4.21 Å | 4.21 Å | correct pose never found — sampling failure |
| 2 | 3.0 s | 2.44 Å | 1.60 Å | found, but poorly |
| 8 | 11.1 s | 2.06 Å | 0.29 Å | found, not ranked first — scoring failure |
| 16 | 20.4 s | 2.06 Å | 0.29 Å | more search does not help |

The whole experiment takes about 37 s on Colab, roughly 3× a laptop. Re-running it costs
nothing: finished runs are reused from the results folder.

### After you push a change: Colab caches the notebook

Colab caches the notebook it loads from GitHub, and a plain reload keeps serving the old
one. Appending `?flush_cache=true` to the Colab URL usually forces a re-read:

```
https://colab.research.google.com/github/phonglam3103/dockinglab_distributable/blob/main/notebooks/D2_Docking_Lab_1BG349.ipynb?flush_cache=true
```

but it is not instant — it has been seen still serving a stale copy several minutes and
several reloads after a push. **Do not judge a push by what Colab shows you.** The
authoritative check is the raw file, which updates immediately:

```bash
curl -s https://raw.githubusercontent.com/phonglam3103/dockinglab_distributable/main/notebooks/D2_Docking_Lab_1BG349.ipynb | head -40
```

If the raw file is right, the push is fine and Colab will catch up. Allow for this when
pushing a change on the morning of a lab session.

There is a second layer: a student who ran the notebook and later reconnects keeps the
clone from their earlier session. The setup cell therefore fetches and hard-resets an
existing copy to `origin/main` rather than skipping it, so corrected files do reach them.

### Changing the pinned versions

Every package is pinned, in the notebook and in `requirements.txt`. If you update one,
re-run the notebook top to bottom before the course starts.

---

## Data, licensing and citation

The retrospective benchmark is built from **ChEMBL** (EMBL-EBI), used under
**CC BY-SA 3.0**. Assay identifiers, source URLs and primary-publication metadata are
retained in the instructor repository. Property-matched decoys are ZINC-derived and are
**presumed** non-binders; they have not been tested, and this benchmark does not establish
that any of them is inactive, nor that any new compound is an agonist.

AutoDock Vina is distributed under the Apache License 2.0; see `bin/Vina-LICENSE.txt`.
Third-party components are listed in `THIRD_PARTY_NOTICES.md`.

A Zenodo DOI has not been minted for this dataset. Until one exists, cite it as:

> Lam, P., Zhang, R. and Cabeza de Vaca, I. (2026). *D2 Docking Lab — Colab edition.*
> Carlsson Lab, Department of Cell and Molecular Biology, Uppsala University.
> https://github.com/phonglam3103/dockinglab_distributable

---

Phong Lam, Runze Zhang and Israel Cabeza de Vaca · Carlsson Lab, Uppsala University, 2026
