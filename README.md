# Makanak (مَكانك) – University Space Booking System

Software Engineering **Analysis and Design** project: a centralized system that lets students at Egyptian universities find and book study rooms, meeting rooms, computer labs, activity rooms and halls, and lets staff and administrators manage them.

This repository contains the analysis and design documents, plus a simple **Python console application** that implements the design (see [`app/`](app/README.md)). It contains no test cases or UI designs.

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

## Folder structure

```
makanak/
├── README.md
├── docs/        numbered sections (Markdown)
├── diagrams/    PlantUML (.puml) and Mermaid (.mmd) sources
├── database/    schema.sql (PostgreSQL schema design)
└── app/         Python console application (SQLite)
```

## Rendering the diagrams

- **PlantUML** (`diagrams/*.puml`): use the *PlantUML* extension in VS Code, [plantuml.com/plantuml](https://www.plantuml.com/plantuml), or `java -jar plantuml.jar diagrams/*.puml`. GitHub does not render PlantUML code blocks directly.
- **Mermaid** (`diagrams/erd.mmd`): renders natively on GitHub inside `docs/14-erd.md`.

## Key design decisions (summary)

- Booking is **instant** for `AUTO` spaces and requires **staff approval** only for `REQUIRES_APPROVAL` spaces.
- Booking statuses: `PENDING`, `CONFIRMED`, `REJECTED`, `CANCELLED`.
- Double booking is prevented by an overlap check in the application and a PostgreSQL exclusion constraint in the database.

## Run the application

```bash
cd app
python main.py
```

Demo accounts and details are in [app/README.md](app/README.md).

## Web App (GitHub Pages)

`index.html` is a complete browser-based version of Makanak (Arabic + English): sign up, sign in, search, book, approve/reject, and admin tools. Data is stored in the browser (localStorage). Open `index.html` or use the GitHub Pages link of this repository.

Demo accounts: `A0001` / `admin123` (admin), `S1001` / `staff123` (staff), `20240001` / `student123` (student).
