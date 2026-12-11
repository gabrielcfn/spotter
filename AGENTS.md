# The Gym Training Management web app

## Business Requirements

This project is building a Gym Training Management App. Key features:
- A user can sign in
- When signed in, the user sees a calendar with the current week showing days as columns
- The user can add workouts to a day according the their program
- The workouts on the calendar board can be moved with drag and drop, and edited
- The user can add comments on a particular workout day
- Each program contains multiple workouts, and each workout contains multiple exercises.
- A user can own multiple programs, with at most one active. Schedule complete workouts, not individual exercises, only from the active program for today or a future date.
- Switching the active program requires confirmation to remove the previous program's entries from tomorrow onward; preserve today and history. Canceling changes nothing.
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

The board is a weekly view of the user's scheduled workouts and notes, not a separate database entity.

For the initial MVP, provide one mock program, initially active with workouts A, B, C and D. The database must already support multiple programs per user, at most one active, and at most 26 non-deleted workouts per program. Creating and managing additional programs, including activation controls, belongs to the dedicated final stage 9, not the initial MVP.

For the MVP, this will run locally (in a docker container)

Initially expose the app only on the host computer. Local network access belongs to dedicated stage 8 after the initial MVP stages; program management follows in stage 9. Do not expose the app to the internet.

## Technical Decisions

- NextJS frontend
- Python FastAPI backend, including serving the static NextJS site at /
- Everything packaged into a Docker container
- Use "uv" as the package manager for python in the Docker container
- Use SQLLite local database for the database, creating a new db if it doesn't exist
- Start and Stop server scripts for Mac, PC, Linux in scripts/

## Starting Point

Stage 7 implementation integrates the static Next.js frontend with authenticated training/calendar/notes APIs: scheduling, daily records, program templates, confirmed deletion, drag and drop with date-control alternative, and notes. SQLite remains schema version 2; no migration was needed. See `docs/API.md` and the stage 7.6 validation status in `docs/PLAN.md`. Docker runtime remains Python-only.

Stage 3 modeling in `docs/schema.json` and `docs/DATABASE.md` was conceptually approved by the user. The JSON is a relational design document, not an executable migration or JSON Schema. Stage 6 was accepted and stage 7 authorized; do not begin stage 8 without approval. Preserve all existing data through explicit migrations; never reset the database or volume to work around a schema issue.

Commands from the repository root:
- Linux/macOS: `./scripts/start.sh` and `./scripts/stop.sh`.
- Windows PowerShell: `.\scripts\start.ps1` and `.\scripts\stop.ps1`.
- Compose configuration: `docker compose config --quiet`.
- Backend checks from `backend/`: `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`.
- Frontend commands from `frontend/` (Node 26 LTS): `npm ci`, `npm run build`, `npm test`, `npm run lint`, `npm run typecheck`.
- Browser checks from `frontend/`, with the app running on port 8000: `npx playwright install chromium`, then `npm run test:browser`.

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

## MVP testing policy

- Test only the main flows and critical rules: authentication, persistence and history preservation.
- Avoid tests for trivial visual details and redundant variations.
- Run targeted tests during development and the complete suite at the end of each stage.

## Working documentation

All documents for planning and executing this project will be in the docs/ directory.
Please review the docs/PLAN.md document before proceeding.

Work one stage at a time. Record changes, verification results, limitations and the next starting point in `docs/PLAN.md`. At the end of each stage, stop and wait for the user's confirmation before starting the next. The database model also requires explicit approval before implementation.

For stage 7, follow the smaller sequential internal blocks in `docs/PLAN.md`. Record progress and run targeted checks after each block; intermediate approvals are not required. Run the complete suite at the final block, then stop for user approval before stage 8. This does not bypass the approval required to start stage 7.
