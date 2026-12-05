# N. Entity Relationship Diagram (ERD)

Source file: [`diagrams/erd.mmd`](../diagrams/erd.mmd) (renders natively on GitHub)

```mermaid
erDiagram
    CAMPUSES ||--o{ SPACES : hosts
    USERS ||--o| STUDENTS : "specialises as"
    USERS ||--o| STAFF : "specialises as"
    STAFF ||--o{ SPACES : "is responsible for"
    SPACES ||--o{ TIME_SLOTS : has
    STUDENTS ||--o{ BOOKINGS : makes
    SPACES ||--o{ BOOKINGS : "is reserved by"
    STAFF |o--o{ BOOKINGS : decides
    USERS ||--o{ NOTIFICATIONS : receives
    BOOKINGS |o--o{ NOTIFICATIONS : triggers
    USERS |o--o{ ACTIVITY_LOGS : performs
    USERS |o--o{ SYSTEM_SETTINGS : updates

    CAMPUSES {
        int campus_id PK
        string name UK
        string city
        string address
    }
    USERS {
        int user_id PK
        string university_id UK
        string full_name
        string email UK
        string password_hash
        string role
        boolean is_active
        datetime created_at
    }
    STUDENTS {
        int user_id PK, FK
        string faculty
        int academic_year
    }
    STAFF {
        int user_id PK, FK
        string department
        string job_title
    }
    SPACES {
        int space_id PK
        int campus_id FK
        int managed_by FK
        string name
        string space_type
        string building
        int floor_number
        int capacity
        string facilities
        string approval_mode
        boolean is_active
    }
    TIME_SLOTS {
        int slot_id PK
        int space_id FK
        string day_of_week
        time open_time
        time close_time
    }
    BOOKINGS {
        int booking_id PK
        int student_id FK
        int space_id FK
        int decided_by FK
        datetime start_datetime
        datetime end_datetime
        string purpose
        int attendees_count
        string status
        datetime created_at
        datetime decided_at
        datetime cancelled_at
        string status_reason
    }
    NOTIFICATIONS {
        int notification_id PK
        int user_id FK
        int booking_id FK
        string message
        boolean is_read
        datetime created_at
    }
    ACTIVITY_LOGS {
        int log_id PK
        int user_id FK
        string action
        string entity_type
        int entity_id
        string details
        datetime created_at
    }
    SYSTEM_SETTINGS {
        string setting_key PK
        string setting_value
        string description
        int updated_by FK
        datetime updated_at
    }
```

## Cardinality summary

| Relationship | Cardinality | Implemented by |
|---|---|---|
| USERS – STUDENTS | 1 : 0..1 | `students.user_id` is PK and FK to `users` |
| USERS – STAFF | 1 : 0..1 | `staff.user_id` is PK and FK to `users` |
| CAMPUSES – SPACES | 1 : M | `spaces.campus_id` |
| STAFF – SPACES | 1 : M | `spaces.managed_by` |
| SPACES – TIME_SLOTS | 1 : M | `time_slots.space_id` |
| STUDENTS – BOOKINGS | 1 : M | `bookings.student_id` |
| SPACES – BOOKINGS | 1 : M | `bookings.space_id` |
| STAFF – BOOKINGS (decides) | 0..1 : M | `bookings.decided_by` (nullable) |
| USERS – NOTIFICATIONS | 1 : M | `notifications.user_id` |
| BOOKINGS – NOTIFICATIONS | 0..1 : M | `notifications.booking_id` (nullable) |
| USERS – ACTIVITY_LOGS | 0..1 : M | `activity_logs.user_id` (nullable) |
| USERS – SYSTEM_SETTINGS | 0..1 : M | `system_settings.updated_by` (nullable) |
| STUDENTS – SPACES (derived) | **M : N** | Resolved by the associative entity BOOKINGS |

## Consistency with the Class Diagram
- Each class maps to one table, except `Administrator` (no extra attributes, stored as `users.role = 'ADMIN'`, decision D11) and `SearchCriteria` (a transient data type).
- Generalisation `User` → `Student`/`Staff` is implemented as class-table inheritance (shared key).
- Attribute names map from camelCase to snake_case (for example `startDateTime` → `start_datetime`).
