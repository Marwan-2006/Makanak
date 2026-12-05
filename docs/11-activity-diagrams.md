# K. Activity Diagrams

## K.1 Search Available Spaces
Source file: [`diagrams/activity-search.puml`](../diagrams/activity-search.puml)

```plantuml
@startuml Makanak_Activity_Search_Available_Spaces
title Activity Diagram – Search Available Spaces (UC-01)
skinparam shadowing false
skinparam ActivityBackgroundColor #F7FBFF
skinparam ActivityBorderColor #2E5C8A

|Student|
start
:Open the Search Spaces page;

repeat
  :Enter search criteria\n(date, time range, optional type,\nminimum capacity, building);
  |System|
  :Validate criteria\n(date and time range present,\nstart time before end time,\ndate within booking window);
  if (Criteria valid?) then (no)
    :Display validation message;
  else (yes)
  endif
  |Student|
repeat while (Criteria valid?) is (no) not (yes)

|System|
:Query active spaces that match\ntype, capacity and building;

if (Data retrieved successfully?) then (no)
  :Display "Service temporarily unavailable";
  stop
else (yes)
endif

:Keep spaces whose TimeSlots cover the\nrequested interval and that have no\nPENDING or CONFIRMED overlapping booking;

if (At least one space available?) then (yes)
  :Display results (name, type, capacity,\nlocation, approval mode);
  |Student|
  if (Open a space's details?) then (yes)
    |System|
    :Display space details,\nfacilities and available times;
  else (no)
  endif
else (no)
  :Display "No spaces available" message\nand suggest changing the criteria;
endif

stop
@enduml
```

**Key points:** the criteria are validated in a loop until valid; the system filters by type, capacity and building, then keeps only spaces covered by a `TimeSlot` and free of overlapping `PENDING` or `CONFIRMED` bookings. Alternative paths cover a data-retrieval failure and an empty result.

## K.2 Book a Space
Source file: [`diagrams/activity-book.puml`](../diagrams/activity-book.puml)

```plantuml
@startuml Makanak_Activity_Book_a_Space
title Activity Diagram – Book a Space (UC-02)
skinparam shadowing false
skinparam ActivityBackgroundColor #F7FBFF
skinparam ActivityBorderColor #2E5C8A

|Student|
start
:Select a space and a\nstart and end date/time;

|System|
:Check availability of the interval\n(Include: Check Availability);

if (Interval inside a TimeSlot\nand free of overlaps?) then (no)
  :Display "Interval not available";
  stop
else (yes)
endif

|Student|
:Enter purpose and number of attendees;
:Submit booking request;

|System|
:Validate booking rules\n(capacity, maximum duration,\nadvance window, active-booking limit);

if (All rules satisfied?) then (no)
  :Display the violated rule;
  stop
else (yes)
endif

:Save booking inside a transaction\n(database re-checks overlap);

if (Overlap detected at save time?) then (yes)
  :Display "Space was just booked\nby someone else";
  stop
else (no)
endif

if (Space approval mode?) then (AUTO)
  :Create booking with status CONFIRMED;
else (REQUIRES_APPROVAL)
  :Create booking with status PENDING;
  :Notify the responsible staff member;
  |Staff|
  :Review the booking request;
  if (Approve request?) then (yes)
    |System|
    :Set status to CONFIRMED;
  else (no)
    |System|
    :Set status to REJECTED\nand record the reason;
    :Notify the student of the rejection;
    stop
  endif
endif

:Notify the student of the confirmation;
:Write the action to the activity log;

|Student|
:View booking confirmation;
stop
@enduml
```

**Key points:** there are four early exits (interval unavailable, rule violated, conflict at save time, rejection by staff). The decision on the space's approval mode (D1) produces either `CONFIRMED` directly or `PENDING` followed by the staff decision.
