if __package__:
    from .analysis_core import grouped
    from .reports_common import (
        BACKENDS, SAT, best_observed_sources, boxes, comparative_outcome, heat,
        no_data, performance_profile, plt, save, select,
    )
else:
    from analysis_core import grouped
    from reports_common import (
        BACKENDS, SAT, best_observed_sources, boxes, comparative_outcome, heat,
        no_data, performance_profile, plt, save, select,
    )

METHODS = ('Incremental', 'Repeated', 'Binary')

def part2b(runs, exploratory):
    for method in METHODS:
        if method == 'Incremental':
            categories = SAT
            keep_unmatched_graphs = True
        else:
            categories = BACKENDS
            keep_unmatched_graphs = False

        tag = 'p2b_' + method
        if exploratory:
            tag += '_exploratory'

        rows = select(
            runs,
            'encoding',
            categories,
            'p2b',
            lambda row: row['method'] == method,
            exploratory=exploratory,
            require_common=not keep_unmatched_graphs,
        )
        best_sources = best_observed_sources(rows)

        def is_included_for_runtime(row):
            is_requested_method = row['method'] == method
            is_proven = row['proof'] == 'optimal'
            is_best_observed = row['source'] in best_sources
            return (
                is_requested_method
                and (is_proven or is_best_observed)
            )

        speed_rows = select(
            runs,
            'encoding',
            categories,
            'p2b',
            is_included_for_runtime,
            metric='total_time',
            exploratory=exploratory,
            require_common=not keep_unmatched_graphs,
        )

        if exploratory:
            title = method
        else:
            title = 'Verified; ' + method
        title += '; SAT, POP and POHP encodings'

        boxes(
            speed_rows,
            lambda row: row['encoding'],
            'total_time',
            title + '; common proven-optimal or best-observed runs; k may differ',
            tag + '_total_time',
        )
        heat(rows, 'encoding', title, tag + '_timeout')

        rows_by_encoding = grouped(
            rows,
            lambda row: row['encoding'],
        )

        if not rows:
            no_data(title)
        else:
            plt.figure(figsize=(9, 5))
            stack_bottoms = [0] * len(categories)
            outcome_colors = {
                'optimal': 'tab:blue',
                'best_observed': 'tab:green',
                'feasible': 'tab:orange',
                'unknown': 'tab:red',
            }

            for outcome in (
                'optimal',
                'best_observed',
                'feasible',
                'unknown',
            ):
                outcome_percentages = []
                for encoding in categories:
                    encoding_rows = rows_by_encoding[encoding]
                    outcome_count = sum(
                        comparative_outcome(row, best_sources) == outcome
                        for row in encoding_rows
                    )
                    percentage = 100 * outcome_count / len(encoding_rows)
                    outcome_percentages.append(percentage)

                plt.bar(
                    categories,
                    outcome_percentages,
                    bottom=stack_bottoms,
                    label=outcome,
                    color=outcome_colors[outcome],
                )
                stack_bottoms = [
                    previous + current
                    for previous, current in zip(
                        stack_bottoms,
                        outcome_percentages,
                    )
                ]

            plt.ylabel('Runs (%)')
            plt.legend()
            plt.title(title)
        save(tag + '_outcomes')

        profile = performance_profile(
            speed_rows,
            categories,
            best_sources,
        )
        if not profile:
            no_data(title + '; no proven timed runs')
        else:
            plt.figure(figsize=(8, 5))
            for encoding, points in profile.items():
                x_values = [point[0] for point in points]
                y_values = [point[1] for point in points]
                plt.step(
                    x_values,
                    y_values,
                    where='post',
                    label=encoding,
                )

            plt.xscale('log')
            plt.ylim(0, 1.02)
            plt.xlabel('Runtime / fastest proven runtime')
            plt.ylabel('Fraction of all matched cases')
            plt.legend()
            plt.title(title)
        save(tag + '_profile')

        feasible_rows = [
            row for row in rows
            if row['proof'] == 'feasible'
        ]
        boxes(
            feasible_rows,
            lambda row: row['encoding'],
            'gap',
            title + '; unproven feasible runs',
            tag + '_gap',
        )