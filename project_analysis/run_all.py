import importlib
import shutil

PART1_METHOD = 'Repeated'
EXPLORATORY = True

if __package__:
    from . import analysis_core as core
    from . import export_latex_tables
    def _load(name):
        return importlib.import_module('.' + name, __package__)
else:
    import analysis_core as core
    import export_latex_tables
    _load = importlib.import_module

preprocessing = _load('01_preprocess')
part1 = _load('02_part1_encodings').part1
part2a = _load('03_part2a_sat_methods').part2a
part2b = _load('04_part2b_solver_families').part2b
part3 = _load('05_part3_k_sweep').part3

def main():
    runs = preprocessing.preprocess(core.RESULT_DIRS, core.DATA_DIR, core.PROCESSED_DIR)

    if core.FIGURES_DIR.is_dir():
        shutil.rmtree(core.FIGURES_DIR)

    if EXPLORATORY:
        core.pool_exploratory(runs)

    part1(runs, PART1_METHOD, EXPLORATORY)
    part2a(runs, EXPLORATORY)
    part2b(runs, EXPLORATORY)
    part3()
    print(f'{len(runs)} runs. Figures: {core.FIGURES_DIR}')

    export_latex_tables.main()

if __name__ == '__main__':
    main()
