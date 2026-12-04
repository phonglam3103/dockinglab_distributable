# tools/

`conversion.py` is the script that generated everything under `data/poses/` and
`data/reference/`. It is included for provenance and so the dataset can be
regenerated, not because it runs here.

**It cannot run from this repository.** It imports `dockinglab.core` and reads
`data/d2/` from the instructor repository
(`github.com/phonglam3103/dockinglab`). Run it there:

```bash
python scripts/conversion.py --source virtual_library --output-dir ../dockinglab_distributable/data/poses
python scripts/conversion.py --source reference --include-identified-library --top-poses 10 --no-labels --output-dir ../dockinglab_distributable/data/reference
```

The first command also writes `labels.csv`, the answer key to the blind library.
**Keep it out of this repository** — it is gitignored as
`data/instructor_labels.csv`, and publishing it would end the blind screen in Q9.
Pass `--no-labels` to skip writing it at all.

Sources that carry real compound identities (`screening`, `reference`) are refused
unless `--include-identified-library` is passed, as a guard against shipping a
library whose licence has not been checked.

Every run validates a sample of the written molecules against the original Vina
output — atom count, molecular formula and affinity — and exits non-zero on any
mismatch.
