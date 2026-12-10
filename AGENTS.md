# The Gym Training Management web app

## Business Requirements

This project is building a Gym Training Management App. Key features:
- A user can sign in
- When signed in, the user sees a calendar with the current week showing days as columns
- The user can add workouts to a day according the their program
- The workouts on the calendar board can be moved with drag and drop, and edited
- The user can add comments on a particular workout day
- Each program contains multiple workouts, and each workout contains multiple exercises.
- Start with a mock program containing workouts A, B, C and D; these are initial data, not a limit of four workouts.
- Suggest the first available alphabet letter for new workout names (A through Z), filling gaps. Renaming A to "Peito" makes A available again. Allow at most 26 workouts per program; disable creation at the limit and enforce it in the backend. The user can freely edit names and exercises.
- Workouts provide suggested exercises, sets, reps and weight. Calendar entries allow recording the actual exercises, reps and weight for that day.
- Weight is recorded per set, in whole kilograms, and can be zero. Repetitions are a fixed integer, not a range.
- Editing a program workout updates only entries from tomorrow onward, never today's or past entries. Apply updates per field of each exercise/set: preserve individual changes to untouched fields; the most recent change wins for conflicting fields. Removing an exercise/set from the program also removes it from future entries, even if customized.
- Past workout records cannot be edited, deleted or moved. Do not create backdated entries or move today's/future entries into the past. While the workout date has not passed, daily records allow adding/removing sets and recording different repetitions and weights per set.
- A day can contain multiple distinct workouts, ordered without a time or period field. The same program workout cannot be scheduled twice on the same date. Drag and drop moves a scheduled workout; it does not copy it.
- Deleting a program workout requires confirmation and removes the template and entries from tomorrow onward, without affecting other workouts. Preserve past history and today's entry; today's data remain editable normally. Canceling the confirmation makes no changes.
- Each date has a daily note, including dates without workouts. Once the date has passed, lock the original note and allow a separate editable field labeled "Anotações posteriores" for that date, not a list of individual addenda.
- Weeks start on Monday, use the browser's local date as reference, and support navigation between weeks.

## Limitations

For the MVP, there will only be a user sign in (hardcoded to 'user' and 'password') but the database will support multiple users for future.

For the MVP, there will only be 1 training board per signed in user.

For the MVP, there will only be 1 training program per signed in user, initially populated with 4 mock workouts (A, B, C and D), with at most 26 workouts.

For the MVP, this will run locally (in a docker container)

Initially expose the app only on the host computer. Local network access must be implemented in a separate, dedicated stage after all other planned stages are complete; do not expose it to the internet.

## Technical Decisions

- NextJS frontend
- Python FastAPI backend, including serving the static NextJS site at /
- Everything packaged into a Docker container
- Use "uv" as the package manager for python in the Docker container
- Use SQLLite local database for the database, creating a new db if it doesn't exist
- Start and Stop server scripts for Mac, PC, Linux in scripts/

## Starting Point

Stage 2 infrastructure is implemented: FastAPI in `backend/`, temporary HTML and assets, Dockerfile, Compose and start/stop scripts. No database, authentication or Next.js frontend yet. Docker runtime verification remains blocked by unavailable WSL integration; see `docs/PLAN.md`.

Commands from the repository root:
- Linux/macOS: `./scripts/start.sh` and `./scripts/stop.sh`.
- Windows PowerShell: `.\scripts\start.ps1` and `.\scripts\stop.ps1`.
- Compose configuration: `docker compose config --quiet`.
- Backend checks from `backend/`: `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`.

## Color Scheme

Accent / highlights - Warm Amber: #F2A93B
Primary actions / key sections - Deep Teal: #0E7C7B
Critical actions / submit - Earthy Coral: #E4572E
Main headings - Slate Navy: #1F2A44
Supporting text / labels - Stone Gray: #6B7280

## Coding standards

1. Use latest versions of libraries and idiomatic approaches as of today
2. Keep it simple - NEVER over-engineer, ALWAYS simplify, NO unnecessary defensive programming. No extra features - focus on simplicity.
3. Be concise. Keep README minimal. IMPORTANT: no emojis ever
4. When hitting issues, always identify root cause before trying a fix. Do not guess. Prove with evidence, then fix the root cause.

## Working documentation

All documents for planning and executing this project will be in the docs/ directory.
Please review the docs/PLAN.md document before proceeding.

Work one stage at a time. Record changes, verification results, limitations and the next starting point in `docs/PLAN.md`. At the end of each stage, stop and wait for the user's confirmation before starting the next. The database model also requires explicit approval before implementation.
