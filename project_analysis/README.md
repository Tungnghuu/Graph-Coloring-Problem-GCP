# GCP Experiment Analysis

## Aim

Starting from the experiment result files in `results/`, produce:

1. **Figures** comparing the encodings (SAT, POP, POHP), the search methods
   (Incremental, Repeated, Binary) and the solvers (adding Gurobi ILP, CPLEX MIP, CPLEX CP).
2. **Three LaTeX tables** for the report: runtime, formula size, and bounds with proof of optimality.

## Files in run order

| Step | File | What it does | Output |
|---|---|---|---|
| 0 | `run_all.py` | Runs every step below, in order. | — |
| 1 | `01_preprocess.py` | Reads every CSV in `results/`, matches it to its graph in `data/`, and works out each run's lower bound (LB), upper bound (UB), optimality status and timings. A solver call longer than `HARD_LIMIT` seconds counts as a timeout. | `processed/summary_runs.csv`, `processed/k_sweep.csv` |
| 2 | `02_part1_encodings.py` | **Part 1:** compares the 3 encodings SAT, POP and POHP under one search method (Repeated by default). | `p1_*` figures |
| 3 | `03_part2a_sat_methods.py` | **Part 2A:** for each encoding, compares the 3 search methods. | `p2a_*` figures |
| 4 | `04_part2b_solver_families.py` | **Part 2B:** for each search method, compares the encodings and solvers. | `p2b_*` figures |
| 5 | `05_part3_k_sweep.py` | **Part 3:** solve time for each color count k (one graph per size group). | `p3_*` figures |
| 6 | `export_latex_tables.py` | Builds the 3 LaTeX tables from `summary_runs.csv`. | `outputs/tables/*.tex` |

Helper files (not run directly):

- `analysis_core.py`: folder paths, CSV reading/writing, filtering out broken runs.
- `reports_common.py`: shared plotting code (box plots, timeout heatmaps, performance profiles, saving figures).

### Figures produced

| Part | Figure | Shows |
|---|---|---|
| 1 | `p1_encoding_time`, `p1_solving_time` | Encoding / solving time by graph group |
| 1 | `p1_timeout_rate` | Timeout rate by graph group |
| 1 | `p1_variables`, `p1_clauses` | Formula size against number of vertices |
| 1 | `p1_runtime_by_graph` | Total time of each graph across the 3 encodings |
| 2A | `p2a_total_time`, `p2a_timeout_rate` | Runtime and timeout rate of each search method |
| 2A | `p2a_best_colors` | Best color count found on each graph |
| 2A | `p2a_attempts_vs_runtime` | Number of k attempts against runtime |
| 2B | `p2b_total_time`, `p2b_timeout_rate` | Runtime and timeout rate of each solver |
| 2B | `p2b_solution_outcomes` | Share of runs that are optimal / best observed / feasible / unknown |
| 2B | `p2b_performance_profile` | Share of cases solved within x times the fastest runtime |
| 2B | `p2b_optimality_gap` | Gap (UB − LB) / UB for solutions not proven optimal |
| 3 | `p3_runtime_by_k` | Runtime by k: one combined figure plus one per graph |

### The three LaTeX tables

| Table | Contents |
|---|---|
| `table1_runtime.tex` | Median encode / solve / total time, timeouts and valid solutions per encoding |
| `table2_formula_size.tex` | Variables and clauses (median [min–max]) at k = greedy upper bound |
| `table3_bounds_proof.tex` | UB, LB and proof status for every graph and encoding |

## How to use

From the repository root:

```sh
python -m pip install -r requirements.txt

# Build every figure and the 3 tables (about 30 seconds)
python -m project_analysis.run_all

# Rebuild only the 3 tables (uses the existing processed/summary_runs.csv)
python -m project_analysis.export_latex_tables
```

There are no command-line options. To change a setting, edit the `CONFIG` block at the top of the file:

| File | Settings |
|---|---|
| `analysis_core.py` | `RESULT_DIRS`, `DATA_DIR`, `PROCESSED_DIR`, `FIGURES_DIR`, `LATEX_DIR` |
| `run_all.py` | `PART1_METHOD` (search method used in Part 1) |
| `01_preprocess.py` | `HARD_LIMIT` (seconds allowed per solver call) |
| `reports_common.py` | `SAT`, `BACKENDS`, `GRAPH_GROUP_ORDER`, `FIGURE_DPI` |
| `03_part2a_sat_methods.py`, `04_part2b_solver_families.py` | `METHODS` |
| `export_latex_tables.py` | `OUTPUT`, `METHOD` |

## Notes

- Each run deletes the old figures and draws them again; the source CSVs in `results/` are never changed.
- A figure without enough data is skipped, and the reason is printed to the screen.
- The existing runs have no `.meta.json` file recording their settings, so all
  runs are pooled as if they used the same settings. The results are an
  exploratory comparison, not a fully controlled experiment.
- A run counts as optimal only when UB = LB. "Best observed" just means the
  lowest color count among the runs compared; it is not a proof of optimality.