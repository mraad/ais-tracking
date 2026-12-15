"""Check the fixed previous-error rule on February 7–9 without model selection."""

from pathlib import Path

import numpy as np

from february import daily_scores
from study_data import load_february
from policy import BOXES, load_history


def compare(name):
    train = np.vstack([load_history(name, d) for d in (1, 2)])
    later = [load_february(name, day) for day in range(4, 10)]
    scores = daily_scores(train, later, previous_only=True)
    pairs = [np.column_stack((a, b)) for a, b in zip(scores['Motion'], scores['Previous error'])]
    lines = [name]
    for label, rows in zip(('7', '8', '9', 'Pooled'), [*pairs, np.vstack(pairs)]):
        a, r, q, b, s, p = rows.mean(axis=0)
        lines.append(f'{label} ({len(rows)}): coverage {a:.2%} -> {b:.2%}, '
                     f'radius {r:.2f} -> {s:.2f} m, loss {q:.3f} -> {p:.3f} m')
    return lines


if __name__ == '__main__':
    result = [line for name in [*BOXES, 'Miami'] for line in compare(name)]
    Path('docs/holdout.txt').write_text('\n'.join(result)+'\n')
    print(*result, sep='\n')
