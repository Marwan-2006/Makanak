# Makanak  – University Space Booking System

Software Engineering **Analysis and Design** project: a centralized system that lets students at Egyptian universities find and book study rooms, meeting rooms, computer labs, activity rooms and halls, and lets staff and administrators manage them.

This repository contains the analysis and design documents, plus a working browser-based **web app** ([`index.html`](index.html)) and the **database design** ([`database/schema.sql`](database/schema.sql)).

## Contents

| # | Section | File |
|---|---|---|
| 0 | Core design decisions | [docs/00-design-decisions.md](docs/00-design-decisions.md) |
| A | Introduction and overview | [docs/01-introduction.md](docs/01-introduction.md) |
| B | Problem definition | [docs/02-problem-definition.md](docs/02-problem-definition.md) |
| C | Proposed solution | [docs/03-proposed-solution.md](docs/03-proposed-solution.md) |
| D | Objectives | [docs/04-objectives.md](docs/04-objectives.md) |
| E | Scope | [docs/05-scope.md](docs/05-scope.md) |
| F | Functional requirements | [docs/06-functional-requirements.md](docs/06-functional-requirements.md) |
| G | Non-functional requirements | [docs/07-non-functional-requirements.md](docs/07-non-functional-requirements.md) |
| H | Actors | [docs/08-actors.md](docs/08-actors.md) |
| I | Use case diagram | [docs/09-use-case-diagram.md](docs/09-use-case-diagram.md) |
| J | Use case descriptions | [docs/10-use-case-descriptions.md](docs/10-use-case-descriptions.md) |
| K | Activity diagrams | [docs/11-activity-diagrams.md](docs/11-activity-diagrams.md) |
| L | Sequence diagrams | [docs/12-sequence-diagrams.md](docs/12-sequence-diagrams.md) |
| M | Class diagram | [docs/13-class-diagram.md](docs/13-class-diagram.md) |
| N | ERD | [docs/14-erd.md](docs/14-erd.md) |
| O | Database design | [docs/15-database-design.md](docs/15-database-design.md) |
| P | Data dictionary | [docs/16-data-dictionary.md](docs/16-data-dictionary.md) |
| Q | Conclusion | [docs/17-conclusion.md](docs/17-conclusion.md) |
| – | Final consistency review | [docs/18-consistency-review.md](docs/18-consistency-review.md) |

## Live demo

Open the web app: **https://marwan-2006.github.io/Makanak/** (English by default, Arabic available with the language button).

To run it locally, download the repository and open `index.html` in any browser. No installation is needed.

Demo accounts:

| Role | University ID | Password |
|---|---|---|
| Administrator | `A0001` | `admin123` |
| Staff | `S1001` or `S1002` | `staff123` |
| Student | `20240001` or `20240002` | `student123` |

Students can also create their own account from the sign-up tab.

## Folder structure

```
Makanak/
├── README.md
├── index.html   Web app (HTML/CSS/JavaScript, runs in the browser)
├── docs/        Numbered analysis and design sections (Markdown)
├── diagrams/    PlantUML (.puml) and Mermaid (.mmd) diagram sources
└── database/    schema.sql (PostgreSQL schema design)
```

## Database

The database design lives in [`database/schema.sql`](database/schema.sql). It is explained in [docs/14-erd.md](docs/14-erd.md) (ERD), [docs/15-database-design.md](docs/15-database-design.md) and [docs/16-data-dictionary.md](docs/16-data-dictionary.md).

The web app follows the same data model. Each collection stored by the app maps to a table in the schema:

| Web app data | Database table |
|---|---|
| Users (role `STUDENT`, `STAFF`, `ADMIN`) | `users`, `students`, `staff` |
| Spaces | `spaces` (inside a `campuses` record) |
| Weekly availability slots | `time_slots` |
| Bookings (`CONFIRMED`, `PENDING`, `REJECTED`, `CANCELLED`) | `bookings` |
| Notifications | `notifications` |
| Activity log | `activity_logs` |
| Booking rules (max duration, advance window, max active bookings, cancellation deadline) | `system_settings` |

**Double booking.** In the schema, an `EXCLUDE USING gist` constraint on `bookings` rejects overlapping `PENDING` or `CONFIRMED` bookings for the same space, even if two students submit at the same moment. The web app applies the same rule in JavaScript before saving.

**Important limitation.** GitHub Pages hosts static files only, so the web app cannot connect to a PostgreSQL server. It stores its data in the browser (`localStorage`), which means each browser has its own separate data. `schema.sql` is the design for a real deployment: a backend service connected to PostgreSQL would replace the browser storage and make the data shared between all users.

To try the schema on its own:

```bash
createdb makanak
psql makanak -f database/schema.sql
```

## Rendering the diagrams

- **PlantUML** (`diagrams/*.puml`): use the *PlantUML* extension in VS Code, [plantuml.com/plantuml](https://www.plantuml.com/plantuml), or `java -jar plantuml.jar diagrams/*.puml`. GitHub does not render PlantUML code blocks directly.
- **Mermaid** (`diagrams/erd.mmd`): renders natively on GitHub inside `docs/14-erd.md`.

## Key design decisions (summary)

- Booking is **instant** for `AUTO` spaces and requires **staff approval** only for `REQUIRES_APPROVAL` spaces.
- Booking statuses: `PENDING`, `CONFIRMED`, `REJECTED`, `CANCELLED`.
- Availability is a weekly recurring schedule of time slots per space.
- System-wide booking rules are configurable by the Administrator.
- Notifications are in-app only.
