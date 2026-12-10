# The Gym Training Management web app

## Business Requirements

This project is building a Gym Training Management App. Key features:
- A user can sign in
- When signed in, the user sees a calendar with the current week showing days as columns
- The user can add workouts to a day according the their program
- The workouts on the calendar board can be moved with drag and drop, and edited
- The user can add comments on a particular workout day
- The user is able to add a new program with new workouts
- Workouts have a list of exercises with sets, reps and weight.
- The user should be able to set the weight he used that day for that exercise inside the workout

## Limitations

For the MVP, there will only be a user sign in (hardcoded to 'user' and 'password') but the database will support multiple users for future.

For the MVP, there will only be 1 training board per signed in user.

For the MVP, there will only be 1 training program with 4 workouts per signed in user.

For the MVP, this will run locally (in a docker container)

## Technical Decisions

- NextJS frontend
- Python FastAPI backend, including serving the static NextJS site at /
- Everything packaged into a Docker container
- Use "uv" as the package manager for python in the Docker container
- Use SQLLite local database for the database, creating a new db if it doesn't exist
- Start and Stop server scripts for Mac, PC, Linux in scripts/

## Starting Point

This is the starting point, the project is not yet designed for the Docker setup.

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