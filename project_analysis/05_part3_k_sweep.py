if __package__:
    from .analysis_core import PROCESSED_DIR, grouped, number, read_csv
    from .reports_common import graph_id_sort_key, no_data, plt, save
else:
    from analysis_core import PROCESSED_DIR, grouped, number, read_csv
    from reports_common import graph_id_sort_key, no_data, plt, save

def part3():
    sweep_rows = read_csv(PROCESSED_DIR / 'k_sweep.csv')

    numeric_fields = (
        'k',
        'total_time',
        'solving_time',
        'encoding_time',
    )
    for row in sweep_rows:
        for field in numeric_fields:
            row[field] = number(row[field])

    rows_by_graph = grouped(
        sweep_rows,
        lambda row: row['graph_id'],
    )

    for graph_id, graph_rows in sorted(
        rows_by_graph.items(),
        key=lambda item: graph_id_sort_key(item[0]),
    ):
        graph_rows = sorted(
            graph_rows,
            key=lambda row: row['k'],
        )
        plt.figure(figsize=(9, 5))

        timing_lines = (
            ('encoding_time', 'Encoding time'),
            ('solving_time', 'Solving time'),
            ('total_time', 'Total runtime'),
        )
        for field, line_label in timing_lines:
            measured_rows = [
                row for row in graph_rows
                if row[field] is not None
            ]
            if not measured_rows:
                continue

            plt.plot(
                [row['k'] for row in measured_rows],
                [row[field] for row in measured_rows],
                alpha=0.7,
                label=line_label,
            )

        rows_with_total_time = [
            row for row in graph_rows
            if row['total_time'] is not None
        ]
        status_markers = (
            ('SAT', 'o'),
            ('UNSAT', 's'),
            ('TIMEOUT', 'x'),
            ('UNKNOWN', '^'),
        )
        for status, marker in status_markers:
            status_rows = [
                row for row in rows_with_total_time
                if row['status'] == status
            ]
            plt.scatter(
                [row['k'] for row in status_rows],
                [row['total_time'] for row in status_rows],
                marker=marker,
                label=status,
            )

        plt.yscale('symlog', linthresh=0.001)
        plt.xlabel('k')
        plt.ylabel('Runtime per k (s)')
        plt.title(
            graph_id
            + '; independent solves'
        )
        plt.legend()

        figure_name = (
            'p3_'
            + graph_id.replace('/', '_').replace('.col', '')
        )
        save(figure_name)

    if not rows_by_graph:
        no_data('Runtime by k')
    else:
        plt.figure(figsize=(10, 6))
        for graph_id, graph_rows in sorted(
            rows_by_graph.items(),
            key=lambda item: graph_id_sort_key(item[0]),
        ):
            total_time_rows = [
                row for row in graph_rows
                if row['total_time'] is not None
            ]
            total_time_rows = sorted(
                total_time_rows,
                key=lambda row: row['k'],
            )

            plt.plot(
                [row['k'] for row in total_time_rows],
                [row['total_time'] for row in total_time_rows],
                label=graph_id,
            )

        plt.xlabel('k')
        plt.ylabel('Runtime per k (s)')
        plt.yscale('symlog', linthresh=0.001)
        plt.legend(fontsize=7)
        plt.title(
            'Total runtime only; exploratory k sweep; one graph per bucket '
            'is not a population conclusion'
        )

    save('p3_runtime_k')