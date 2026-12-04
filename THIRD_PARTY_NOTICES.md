# Third-party resources

Retain these notices when redistributing this package.

| Resource | Source | Notice |
| --- | --- | --- |
| AutoDock Vina 1.2.7 (four platform binaries, in `bin/`) | https://github.com/ccsb-scripps/AutoDock-Vina | `bin/Vina-LICENSE.txt`, Apache License 2.0 |
| Experimental structures 8IRS, 8TZQ, 9BS9 | https://www.rcsb.org/structure/8IRS · https://www.rcsb.org/structure/8TZQ · https://www.rcsb.org/structure/9BS9 | Coordinates here are prepared derivatives; deposited metadata and citations are retained in the instructor repository |
| ChEMBL activity data (benchmark actives) | EMBL-EBI ChEMBL | CC BY-SA 3.0. The selected active set is an adaptation. Assay identifiers, source URLs and publication metadata are retained in the instructor repository |
| ZINC-derived property-matched decoys | https://zinc.docking.org | Presumed non-binders; never tested |

Python packages — RDKit, NumPy, pandas, Matplotlib, scikit-learn, py3Dmol, Meeko,
MolSanitizer and JupyterLab — are installed by the notebooks or from
`requirements.txt` and carry their own licences. No Python environment and no
JavaScript library is redistributed here; py3Dmol pulls 3Dmol.js at runtime.

This package contains **no** lecture figures, no JSME sketcher and no compound
identities for the classroom library. Those stay in the instructor repository.

## A note on what the data does and does not establish

The benchmark is retrospective. Decoys are *presumed* inactive and were not
assayed, so a high enrichment factor does not establish that any decoy is a
non-binder. A Vina score is not a binding affinity, and docking does not
distinguish an agonist from an antagonist.
