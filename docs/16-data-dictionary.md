# P. Data Dictionary

Type notation follows PostgreSQL (`schema.sql`). PK = primary key, FK = foreign key, UQ = unique, NN = not null.

## campuses
| Column | Data type | Description | Constraints |
|---|---|---|---|
| campus_id | SERIAL | Unique campus identifier | PK |
| name | VARCHAR(100) | Campus name | NN, UQ |
| city | VARCHAR(60) | City of the campus | NN |
| address | VARCHAR(200) | Street address | Nullable |

## users
| Column | Data type | Description | Constraints |
|---|---|---|---|
| user_id | SERIAL | Unique account identifier | PK |
| university_id | VARCHAR(20) | University ID used to sign in | NN, UQ |
| full_name | VARCHAR(100) | Full name | NN |
| email | VARCHAR(120) | University e-mail | NN, UQ |
| password_hash | VARCHAR(255) | Salted password hash | NN |
| role | VARCHAR(10) | `STUDENT`, `STAFF` or `ADMIN` | NN, CHECK |
| is_active | BOOLEAN | Whether the account may sign in | NN, default TRUE |
| created_at | TIMESTAMPTZ | Creation time | NN, default now() |

## students
| Column | Data type | Description | Constraints |
|---|---|---|---|
| user_id | INT | Account of the student | PK, FK → users |
| faculty | VARCHAR(100) | Faculty (for example Engineering) | NN |
| academic_year | SMALLINT | Study year | NN, CHECK 1 to 7 |

## staff
| Column | Data type | Description | Constraints |
|---|---|---|---|
| user_id | INT | Account of the staff member | PK, FK → users |
| department | VARCHAR(100) | Department or unit | NN |
| job_title | VARCHAR(80) | Job title | Nullable |

## spaces
| Column | Data type | Description | Constraints |
|---|---|---|---|
| space_id | SERIAL | Unique space identifier | PK |
| campus_id | INT | Campus that hosts the space | NN, FK → campuses |
| managed_by | INT | Responsible staff member (D7) | NN, FK → staff |
| name | VARCHAR(100) | Space name (for example "Lab 3") | NN |
| space_type | VARCHAR(20) | `STUDY_ROOM`, `MEETING_ROOM`, `COMPUTER_LAB`, `ACTIVITY_ROOM`, `HALL` | NN, CHECK |
| building | VARCHAR(80) | Building name | NN |
| floor_number | SMALLINT | Floor (0 = ground) | NN, default 0 |
| capacity | SMALLINT | Maximum number of people | NN, CHECK > 0 |
| facilities | VARCHAR(255) | Short list of equipment | Nullable |
| approval_mode | VARCHAR(20) | `AUTO` or `REQUIRES_APPROVAL` | NN, CHECK, default `AUTO` |
| is_active | BOOLEAN | Whether the space can be searched and booked | NN, default TRUE |
| (campus_id, building, name) | – | A space name is unique within its building | UQ |

## time_slots
| Column | Data type | Description | Constraints |
|---|---|---|---|
| slot_id | SERIAL | Unique slot identifier | PK |
| space_id | INT | Space the slot belongs to | NN, FK → spaces (cascade) |
| day_of_week | VARCHAR(9) | `MONDAY` … `SUNDAY` | NN, CHECK |
| open_time | TIME | Opening time | NN |
| close_time | TIME | Closing time | NN, CHECK > open_time |
| (space_id, day_of_week, open_time) | – | No duplicate slot | UQ |

## bookings
| Column | Data type | Description | Constraints |
|---|---|---|---|
| booking_id | SERIAL | Unique booking identifier | PK |
| student_id | INT | Student who made the booking | NN, FK → students |
| space_id | INT | Booked space | NN, FK → spaces |
| decided_by | INT | Staff member who approved or rejected (null for auto-confirmed) | FK → staff |
| start_datetime | TIMESTAMPTZ | Start of the interval | NN |
| end_datetime | TIMESTAMPTZ | End of the interval | NN, CHECK > start |
| purpose | VARCHAR(200) | Reason for the booking | NN |
| attendees_count | SMALLINT | Number of people expected | NN, CHECK > 0 |
| status | VARCHAR(10) | `PENDING`, `CONFIRMED`, `REJECTED`, `CANCELLED` | NN, CHECK |
| created_at | TIMESTAMPTZ | Time the request was made | NN, default now() |
| decided_at | TIMESTAMPTZ | Time of approval or rejection | Nullable |
| cancelled_at | TIMESTAMPTZ | Time of cancellation | Required when `CANCELLED` |
| status_reason | VARCHAR(255) | Rejection or cancellation reason | Required when `REJECTED` |
| (space_id, time range) | – | No overlap among `PENDING`/`CONFIRMED` rows | EXCLUDE (gist) |

## notifications
| Column | Data type | Description | Constraints |
|---|---|---|---|
| notification_id | SERIAL | Unique notification identifier | PK |
| user_id | INT | Recipient | NN, FK → users (cascade) |
| booking_id | INT | Related booking | FK → bookings (set null) |
| message | VARCHAR(255) | Message text | NN |
| is_read | BOOLEAN | Read flag | NN, default FALSE |
| created_at | TIMESTAMPTZ | Creation time | NN, default now() |

## activity_logs
| Column | Data type | Description | Constraints |
|---|---|---|---|
| log_id | BIGSERIAL | Unique log entry identifier | PK |
| user_id | INT | User who performed the action | FK → users (set null) |
| action | VARCHAR(50) | Action code (for example `BOOKING_CREATED`) | NN |
| entity_type | VARCHAR(30) | Affected entity (for example `BOOKING`) | NN |
| entity_id | INT | Identifier of the affected record | Nullable |
| details | VARCHAR(500) | Extra information | Nullable |
| created_at | TIMESTAMPTZ | Time of the action | NN, default now() |

## system_settings
| Column | Data type | Description | Constraints |
|---|---|---|---|
| setting_key | VARCHAR(50) | Rule name (`MAX_BOOKING_HOURS`, `ADVANCE_DAYS`, `MAX_ACTIVE_BOOKINGS`, `CANCEL_DEADLINE_HOURS`) | PK |
| setting_value | VARCHAR(100) | Rule value | NN |
| description | VARCHAR(200) | Meaning of the rule | Nullable |
| updated_by | INT | Administrator who last changed it | FK → users (set null) |
| updated_at | TIMESTAMPTZ | Time of last change | NN, default now() |
