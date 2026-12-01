if __package__:
    from .analysis_core import grouped, median
    from .reports_common import (
        SAT, best_observed_sources, boxes, common, heat, paired, plt, save,
        select, stratum,
    )
else:
    from analysis_core import grouped, median
    from reports_common import (
        SAT, best_observed_sources, boxes, common, heat, paired, plt, save,
        select, stratum,
    )

def part1(runs, method):
    tag = 'p1_' + method

    rows = select(
        runs,
        'encoding',
        SAT,
        'p1',
        lambda row: row['method'] == method,
    )
    best_sources = best_observed_sources(rows, 'p1')

    title = method

    def is_optimal_or_best_observed(row):
        return (
            row['method'] == method
            and (row['proof'] == 'optimal' or row['source'] in best_sources)
        )

    for metric in ('encoding_time', 'solving_time'):
        timing_rows = select(
            runs,
            'encoding',
            SAT,
            'p1',
            is_optimal_or_best_observed,
            metric,
        )
        boxes(
            timing_rows,
            lambda row: row['group'] + ' / ' + row['encoding'],
            metric,
            title + '; optimal or best-observed runs; ' + method,
            tag + '_' + metric,
        )

    heat(
        rows,
        'encoding',
        title + '; ' + method,
        tag + '_timeout',
    )

    size_rows = select(
        runs,
        'encoding',
        SAT,
        'p1',
        lambda row: row['method'] == method,
        extra='first_k',
    )

    for metric in ('num_variables', 'num_clauses'):
        measured_size_rows = [
            row for row in size_rows
            if row.get(metric) is not None and row[metric] > 0
        ]
        matched_size_rows = common(
            measured_size_rows,
            'encoding',
            SAT,
            lambda row: (stratum(row, 'p1'), row['first_k']),
        )

        plt.figure(figsize=(9, 5))
        for encoding in SAT:
            encoding_rows = [
                row for row in matched_size_rows
                if row['encoding'] == encoding
                and row.get(metric) is not None
            ]
            rows_by_vertex_count = grouped(
                encoding_rows,
                lambda row: row['vertices'],
            )
            vertex_counts = sorted(rows_by_vertex_count)
            median_sizes = [
                median([row[metric] for row in rows_by_vertex_count[vertex_count]])
                for vertex_count in vertex_counts
            ]

            style = {
                'SAT': dict(linestyle='--', marker='s', markerfacecolor='none',
                            markersize=8, zorder=3),
                'POP': dict(marker='o', zorder=2),
                'POHP': dict(marker='^', zorder=1),
            }.get(encoding, dict(marker='o'))
            plt.plot(
                vertex_counts,
                median_sizes,
                label=encoding,
                **style,
            )

        plt.xlabel('Vertices')
        plt.ylabel(metric)
        plt.title(
            title
            + '; k = greedy upper bound, matched graph and k; median at each n'
        )
        plt.legend()
        save(tag + '_' + metric)

    speed_rows = select(
        runs,
        'encoding',
        SAT,
        'p1',
        is_optimal_or_best_observed,
        metric='total_time',
    )
    paired(
        speed_rows,
        'encoding',
        SAT,
        'total_time',
        tag + '_paired_time',
        title + '; optimal or best-observed runs; k may differ',
        'p1',
    )