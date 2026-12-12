# Copilot Instructions

## Project setup and commands

- This is a `uv` project. The project requires Python 3.14 (`.python-version` is `3.14`, and `pyproject.toml` requires `>=3.14`).
- From this project directory, install/synchronize the environment with:

  ```bash
  uv sync
  ```

- Run the interactive application with:

  ```bash
  uv run python src/index.py
  ```

- Run the web application with:

  ```bash
  uv run python src/web_app.py
  ```

- The web application listens on `127.0.0.1:5001`. Set `FLASK_SECRET_KEY` in the environment when a stable session key is needed; without it, a temporary key is generated at startup.
- Run the standard-library tests with:

  ```bash
  PYTHONPATH=src uv run python -m unittest discover -s tests
  ```

- Run the Robot Framework web tests with:

  ```bash
  PYTHONPATH=src uv run robot tests/robot
  ```

- Robot tests use Flask's test client, so the web server does not need to be running. Robot reports are written to `output.xml`, `log.html`, and `report.html` in the project root; these generated files are ignored by Git.

- There is no package build command, test configuration, linter, or formatter configuration in this project. Do not assume `pytest`, coverage, or lint commands exist.

## Architecture

- `src/index.py` is the executable entry point. It displays the mode menu and repeatedly creates a game until the user exits.
- `src/luo_peli.py` is the mode factory: `a` creates two-human mode, `b` creates a basic AI mode, and `c` creates the memory-based AI mode.
- `src/kivi_paperi_sakset.py` contains the shared game loop and acts as the base class for all modes.
- `src/web_app.py` contains the Flask application, browser-session game state, and web routes. It reuses the game classes and referee rather than duplicating game rules.
- `src/templates/` and `src/static/` contain the server-rendered HTML and CSS for the web interface.
- `tests/` contains the `unittest` suite and `tests/robot/` contains Robot Framework web-flow tests backed by Flask's test client.
- `src/tuomari.py` owns score and draw tracking and decides the winner of a move pair.
- `src/tekoaly.py` implements the repeating basic AI.
- `src/tekoaly_parannettu.py` implements the memory-based AI and stores the player's recent moves in a bounded list.
- The concrete mode classes in `src/kps_pelaaja_vs_pelaaja.py`, `src/kps_tekoaly.py`, and `src/kps_parempi_tekoaly.py` only specialize the second-player move behavior.

## Code conventions

- The source layout is intentionally flat: application modules live directly under `src/`, and imports are module-local rather than package-qualified (for example, `from kivi_paperi_sakset import KiviPaperiSakset`).
- Names and user-facing text are primarily in Finnish. Preserve existing Finnish class, method, parameter, and prompt naming where extending the game.
- `KiviPaperiSakset` uses the template-method pattern: `pelaa()` owns the round loop, `_ensimmaisen_siirto()` obtains the first move, and subclasses override `_toisen_siirto()` for the second move.
- `kirjaa_kierros()` is the shared non-interactive round boundary. It validates both moves and records the result through `Tuomari`; keep browser input handling in the Flask layer.
- Valid moves are exactly `k`, `p`, and `s`. A move outside those values terminates the active game loop.
- A match ends once either player has at least three wins and leads by at least two wins. Draws do not count toward the win limit.
- AI and referee objects are stateful. Keep second-player AI state in the subclass/AI object and keep round scores in `Tuomari`; do not move state management into `luo_peli()` or `index.py`.
- The game is interactive and currently uses `input()` and `print()` directly, so changes to prompts or loop control affect the console behavior as well as the underlying classes.
- Reuse the existing game classes and logic when adding features; do not reimplement gameplay rules or the game loop.
- Do not use port 5000. It is reserved on macOS; if network functionality is ever added, select another port.
