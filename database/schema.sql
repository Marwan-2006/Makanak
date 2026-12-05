-- Makanak – Relational schema (PostgreSQL 13+)
-- Design artefact derived from the ERD (diagrams/erd.mmd).

CREATE EXTENSION IF NOT EXISTS btree_gist;   -- needed for the anti-overlap constraint

CREATE TABLE campuses (
    campus_id   SERIAL       PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    city        VARCHAR(60)  NOT NULL,
    address     VARCHAR(200)
);

CREATE TABLE users (
    user_id        SERIAL       PRIMARY KEY,
    university_id  VARCHAR(20)  NOT NULL UNIQUE,
    full_name      VARCHAR(100) NOT NULL,
    email          VARCHAR(120) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    role           VARCHAR(10)  NOT NULL CHECK (role IN ('STUDENT','STAFF','ADMIN')),
    is_active      BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE students (
    user_id        INT      PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    faculty        VARCHAR(100) NOT NULL,
    academic_year  SMALLINT NOT NULL CHECK (academic_year BETWEEN 1 AND 7)
);

CREATE TABLE staff (
    user_id     INT          PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    department  VARCHAR(100) NOT NULL,
    job_title   VARCHAR(80)
);

CREATE TABLE spaces (
    space_id       SERIAL       PRIMARY KEY,
    campus_id      INT          NOT NULL REFERENCES campuses(campus_id),
    managed_by     INT          NOT NULL REFERENCES staff(user_id),
    name           VARCHAR(100) NOT NULL,
    space_type     VARCHAR(20)  NOT NULL
        CHECK (space_type IN ('STUDY_ROOM','MEETING_ROOM','COMPUTER_LAB','ACTIVITY_ROOM','HALL')),
    building       VARCHAR(80)  NOT NULL,
    floor_number   SMALLINT     NOT NULL DEFAULT 0,
    capacity       SMALLINT     NOT NULL CHECK (capacity > 0),
    facilities     VARCHAR(255),
    approval_mode  VARCHAR(20)  NOT NULL DEFAULT 'AUTO'
        CHECK (approval_mode IN ('AUTO','REQUIRES_APPROVAL')),
    is_active      BOOLEAN      NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_space_location UNIQUE (campus_id, building, name)
);

CREATE TABLE time_slots (
    slot_id      SERIAL      PRIMARY KEY,
    space_id     INT         NOT NULL REFERENCES spaces(space_id) ON DELETE CASCADE,
    day_of_week  VARCHAR(9)  NOT NULL
        CHECK (day_of_week IN ('MONDAY','TUESDAY','WEDNESDAY','THURSDAY','FRIDAY','SATURDAY','SUNDAY')),
    open_time    TIME        NOT NULL,
    close_time   TIME        NOT NULL,
    CONSTRAINT ck_slot_times CHECK (open_time < close_time),
    CONSTRAINT uq_slot UNIQUE (space_id, day_of_week, open_time)
);

CREATE TABLE bookings (
    booking_id       SERIAL       PRIMARY KEY,
    student_id       INT          NOT NULL REFERENCES students(user_id),
    space_id         INT          NOT NULL REFERENCES spaces(space_id),
    decided_by       INT          REFERENCES staff(user_id),
    start_datetime   TIMESTAMPTZ  NOT NULL,
    end_datetime     TIMESTAMPTZ  NOT NULL,
    purpose          VARCHAR(200) NOT NULL,
    attendees_count  SMALLINT     NOT NULL CHECK (attendees_count > 0),
    status           VARCHAR(10)  NOT NULL
        CHECK (status IN ('PENDING','CONFIRMED','REJECTED','CANCELLED')),
    created_at       TIMESTAMPTZ  NOT NULL DEFAULT now(),
    decided_at       TIMESTAMPTZ,
    cancelled_at     TIMESTAMPTZ,
    status_reason    VARCHAR(255),

    CONSTRAINT ck_booking_interval CHECK (end_datetime > start_datetime),
    CONSTRAINT ck_rejected_has_decision
        CHECK (status <> 'REJECTED' OR (decided_by IS NOT NULL AND status_reason IS NOT NULL)),
    CONSTRAINT ck_cancelled_has_time
        CHECK (status <> 'CANCELLED' OR cancelled_at IS NOT NULL),

    -- Double-booking prevention (D5, NFR-03): no two PENDING/CONFIRMED bookings
    -- of the same space may overlap. Half-open range [start, end) lets
    -- back-to-back bookings (10:00-11:00 then 11:00-12:00) coexist.
    CONSTRAINT ex_no_overlapping_bookings
        EXCLUDE USING gist (
            space_id WITH =,
            tstzrange(start_datetime, end_datetime, '[)') WITH &&
        ) WHERE (status IN ('PENDING','CONFIRMED'))
);

CREATE TABLE notifications (
    notification_id  SERIAL       PRIMARY KEY,
    user_id          INT          NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    booking_id       INT          REFERENCES bookings(booking_id) ON DELETE SET NULL,
    message          VARCHAR(255) NOT NULL,
    is_read          BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at       TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE activity_logs (
    log_id       BIGSERIAL    PRIMARY KEY,
    user_id      INT          REFERENCES users(user_id) ON DELETE SET NULL,
    action       VARCHAR(50)  NOT NULL,
    entity_type  VARCHAR(30)  NOT NULL,
    entity_id    INT,
    details      VARCHAR(500),
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE system_settings (
    setting_key    VARCHAR(50)  PRIMARY KEY,
    setting_value  VARCHAR(100) NOT NULL,
    description    VARCHAR(200),
    updated_by     INT          REFERENCES users(user_id) ON DELETE SET NULL,
    updated_at     TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Indexes supporting search and personal-booking queries
CREATE INDEX idx_spaces_search     ON spaces (campus_id, space_type, capacity) WHERE is_active;
CREATE INDEX idx_slots_space_day   ON time_slots (space_id, day_of_week);
CREATE INDEX idx_bookings_student  ON bookings (student_id, start_datetime);
CREATE INDEX idx_bookings_pending  ON bookings (space_id) WHERE status = 'PENDING';
CREATE INDEX idx_notif_user_unread ON notifications (user_id) WHERE NOT is_read;
CREATE INDEX idx_logs_created      ON activity_logs (created_at);

-- Default booking rules (decision D6)
INSERT INTO system_settings (setting_key, setting_value, description) VALUES
  ('MAX_BOOKING_HOURS',      '3',  'Maximum duration of one booking, in hours'),
  ('ADVANCE_DAYS',           '14', 'How many days ahead a booking may be made'),
  ('MAX_ACTIVE_BOOKINGS',    '3',  'Maximum PENDING/CONFIRMED future bookings per student'),
  ('CANCEL_DEADLINE_HOURS',  '2',  'Latest cancellation time before booking start, in hours');
