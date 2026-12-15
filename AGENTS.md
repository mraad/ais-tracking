# Repository Guidelines

## Project Structure

Python modules and their tests live at the repository root. Start with
`engine.py` for the sequential tracker, `tracking.py` for motion calculations,
and `forecast_data.py` for forecast inputs. Study scripts such as `horizons.py`
pair with plotting scripts such as `horizons_figure.py`.

`docs/` holds study notes, saved results, figures, and the offline harbor
replay. Keep downloaded AIS archives and local data tables in the ignored
`output/` directory. Follow the download steps in `README.md` before running
`harbor.py`.

## Local Development

Run commands from the repository root. The project pins Python 3.12 in
`.python-version` and uses `uv.lock` for reproducible installs.

- `uv sync --locked` creates or updates the virtual environment.
- `uv run python -m unittest -q` runs the full test suite.
- `uv run motion_trial.py` runs the simulated vessel experiment without AIS downloads.
- `uv run motion_figure.py` rebuilds the tracking chart from the saved report.

## Coding Style

Use four spaces for indentation, `snake_case` for functions and modules,
`PascalCase` for classes, and `UPPER_CASE` for constants. Import NumPy as
`np`. Keep east and north coordinates in that order and document units
where data enters a calculation. Follow nearby formatting. The project
configures no formatter or linter.

## Testing

Place `unittest.TestCase` classes in `test_<module>.py` and name methods
`test_<behavior>`. Run `uv run python -m unittest test_engine` for tracker
changes. Use small synthetic tracks and `np.testing.assert_allclose` for
floating-point comparisons. When changing forecasts, check that later
observations cannot affect earlier predictions. No coverage threshold is set.

## Commits and Pull Requests

The single existing commit uses a concise imperative subject. Follow that
pattern, for example, `Check forecast timing across report gaps`.

In pull requests, describe the behavior change, link any related issue,
and list tests run. For changes to reported results, include the study
command, sample dates, and before-and-after metrics. Attach a screenshot
for visible replay changes.
