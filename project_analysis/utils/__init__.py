def is_proven_or_best_observed(row, best_sources=None):
    return row['proof'] == 'optimal' or (
        best_sources is not None and row['source'] in best_sources
    )