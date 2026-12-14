# Copilot instructions

## Scope

These instructions apply to this `query-language` exercise. Run project
commands from this directory.

## Build, run, and test commands

The project uses `uv` and targets Python 3.14 (`requires-python = ">=3.14"`).

```bash
# Restore the project environment
uv sync

# Run the NHL query example
uv run python src/index.py
```

There is no configured test runner or lint command in `pyproject.toml`, and the
project currently has no test directory or pytest dependency. Do not present
pytest or lint commands as available without first adding that tooling.

## Architecture

`src/` is a flat-module query-language example:

- `index.py` is the executable entry point. It builds a `PlayerReader`,
  creates `Statistics`, constructs matchers, and prints matching players.
- `player_reader.py` fetches tab-separated NHL player data from a URL and
  converts each row into a `Player`.
- `player.py` is the player data model. `points` is computed as goals plus
  assists.
- `statistics.py` owns the loaded player list and provides search, team
  filtering, top-scorer sorting, and matcher filtering.
- `matchers.py` contains both individual matchers and the fluent
  `QueryBuilder`.

Filtering follows the matcher protocol: each matcher implements `test(player)`
and returns a boolean. `Statistics.matches(matcher)` passes a matcher to
`filter(...)` and returns the resulting player list.

The query builder is immutable in usage: each method returns a new
`QueryBuilder` whose build function combines with the existing matcher.
`one_of(...)` turns each supplied builder into a matcher and combines them with
`Or`; `build()` produces the final matcher. `And` and `All` provide the
identity and conjunction behavior.

## Repository conventions

- Preserve direct, flat imports such as `from statistics import Statistics`.
  The project has no package directories or relative-import setup.
- Keep network access in `PlayerReader`; add parsing or model changes through
  `player.py`/`player_reader.py`, rather than embedding URL or parsing logic in
  `index.py`.
- Keep query composition in `QueryBuilder` and reusable predicates in
  `matchers.py`. Matchers must implement `test(player)`.
- `Player.team`, `Player.goals`, and `Player.assists` are direct fields;
  `Player.points` is a computed property.
- The CLI entry point is guarded by `if __name__ == "__main__": main()`.
- The application currently reads live remote data, so the printed result may
  change when the upstream NHL statistics file changes.
