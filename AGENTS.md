# Agent Execution & Testing Rules

## Environment & Tooling
- **Do NOT use the built-in Pyodide Python execution sandbox** for running application code or tests. The Pyodide runtime lacks local dependencies (`flask`, `pytest`) and does not reflect the local macOS environment.
- **Always use the Shell / Terminal tool** to execute Python scripts, package commands, and test suites on the host machine.

## Virtual Environment
- This project uses a local Python virtual environment located at `./.venv` inside `expense_tracker_web_app`.
- Never rely on global `python`, `python3`, `pip`, or `pytest` binaries (Homebrew blocks global installs).
- Invoke Python and `pip` directly using the virtual environment binary:
  - Run scripts: `./.venv/bin/python <script.py>`
  - Install packages: `./.venv/bin/python -m pip install <package>`

## Running Tests
- Always run the test suite using the shell tool with the following command:
  ```bash
  cd /Users/gjorta/Development/expense_tracker_web_app && ./.venv/bin/python -m pytest
  ```
- After modifying any route, model, or test file, run `./expense_tracker_web_app/.venv/bin/python -m pytest` to verify all tests pass before concluding your response.
