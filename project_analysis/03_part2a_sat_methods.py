if __package__:
    from .reports_common import (
        SAT, best_observed_sources, boxes, heat, paired, plt, save, select,
    )
else:
    from reports_common import (
        SAT, best_observed_sources, boxes, heat, paired, plt, save, select,
    )

METHODS = ('Incremental', 'Repeated', 'Binary')

def part2a(runs, exploratory):
    for encoding in SAT:
        tag = 'p2a_' + encoding
        if exploratory:
            tag += '_exploratory'

        rows = select(
            runs,
            'method',
            METHODS,
            'p2a',
            lambda row: row['encoding'] == encoding,
            exploratory=exploratory,
        )
        best_sources = best_observed_sources(rows, 'p2a')

        def is_included_for_runtime(row):
            return (
                row['encoding'] == encoding
                and (row['proof'] == 'optimal' or row['source'] in best_sources)
            )

        speed_rows = select(
            runs,
            'method',
            METHODS,
            'p2a',
            is_included_for_runtime,
            metric='total_time',
            exploratory=exploratory,
        )

        if exploratory:
            title = encoding
        else:
            title = 'Verified; ' + encoding

        boxes(
            speed_rows,
            lambda row: row['group'] + ' / ' + row['method'],
            'total_time',
            title + '; common proven-optimal or best-observed runs; k may differ',
            tag + '_total_time',
        )
        heat(rows, 'method', title, tag + '_timeout')

        paired(
            rows,
            'method',
            METHODS,
            'best_k',
            tag + '_best_colors',
            title,
            'p2a',
        )

        plt.figure(figsize=(8, 5))
        for method in METHODS:
            method_rows = [
                row for row in rows
                if row['method'] == method
                and row.get('attempts') is not None
                and row['total_time'] is not None
            ]

            for did_timeout, marker in ((False, 'o'), (True, 'x')):
                matching_rows = [
                    row for row in method_rows
                    if row['timeout'] == did_timeout
                ]
                plt.scatter(
                    [row['attempts'] for row in matching_rows],
                    [row['total_time'] for row in matching_rows],
                    marker=marker,
                    label=method + ' timeout' if did_timeout else method,
                    alpha=0.6,
                )

        plt.yscale('symlog', linthresh=1)
        plt.xlabel('attempts')
        plt.ylabel('Observed runtime (s), not time to solution for timeout')
        plt.title(title)
        plt.legend(fontsize=7)
        save(tag + '_attempts_time')