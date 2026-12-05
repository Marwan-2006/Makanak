# L. Sequence Diagrams

Participants follow a boundary / control / entity / database structure. Entity participants (`Space`, `Booking`, `SystemSetting`, `Notification`, `SearchCriteria`) are classes of the Class Diagram, and every message to them is an operation defined there.

## L.1 Search Available Spaces
Source file: [`diagrams/sequence-search.puml`](../diagrams/sequence-search.puml)

```plantuml
@startuml Makanak_Sequence_Search_Available_Spaces
title Sequence Diagram – Search Available Spaces (UC-01)
skinparam shadowing false
skinparam sequenceMessageAlign left
autonumber

actor Student
boundary ":SearchPage" as UI
control ":SearchController" as Ctrl
entity ":SearchCriteria" as Crit
entity ":Space" as Space
database ":Database" as DB

Student -> UI : enterCriteria(date, fromTime, toTime,\nspaceType, minCapacity, building)
activate UI
UI -> Ctrl : searchSpaces(criteria)
activate Ctrl
Ctrl -> Crit : validate()
activate Crit
Crit --> Ctrl : isValid
deactivate Crit

alt criteria invalid
  Ctrl --> UI : validationError(message)
  UI --> Student : display validation message
else criteria valid
  Ctrl -> Space : findAvailable(criteria)
  activate Space
  Space -> DB : SELECT active spaces matching\nspace_type, capacity, building
  activate DB
  DB --> Space : candidate spaces
  deactivate DB
  Space -> DB : SELECT time_slots of candidates\nfor the requested day
  activate DB
  DB --> Space : time slots
  deactivate DB
  Space -> DB : SELECT bookings overlapping the interval\nWHERE status IN (PENDING, CONFIRMED)
  activate DB
  DB --> Space : overlapping bookings
  deactivate DB
  Space -> Space : keep spaces covered by a TimeSlot\nand free of overlapping bookings
  Space --> Ctrl : availableSpaces
  deactivate Space

  alt availableSpaces not empty
    Ctrl --> UI : availableSpaces
    UI --> Student : display results list
    opt student opens a space
      Student -> UI : selectSpace(spaceId)
      UI -> Ctrl : getSpaceDetails(spaceId)
      Ctrl -> Space : getTimeSlots(day), getBookingsOn(date)
      activate Space
      Space -> DB : SELECT space, time_slots, bookings
      activate DB
      DB --> Space : space data
      deactivate DB
      Space --> Ctrl : details and free times
      deactivate Space
      Ctrl --> UI : spaceDetails
      UI --> Student : display details and available times
    end
  else no spaces found
    Ctrl --> UI : emptyResult
    UI --> Student : display "No spaces available"
  end
end
deactivate Ctrl
deactivate UI
@enduml
```

## L.2 Book a Space
Source file: [`diagrams/sequence-book.puml`](../diagrams/sequence-book.puml)

```plantuml
@startuml Makanak_Sequence_Book_a_Space
title Sequence Diagram – Book a Space (UC-02)
skinparam shadowing false
skinparam sequenceMessageAlign left
autonumber

actor Student
boundary ":BookingPage" as UI
control ":BookingController" as Ctrl
entity ":Space" as Space
entity ":SystemSetting" as Set
entity ":Booking" as Bk
entity ":Notification" as Notif
database ":Database" as DB

Student -> UI : selectSpace(spaceId),\nselectInterval(start, end)
activate UI
UI -> Ctrl : checkAvailability(spaceId, start, end)
activate Ctrl
Ctrl -> Space : isAvailable(start, end)
activate Space
Space -> DB : SELECT time_slots of the space\nfor the day
DB --> Space : time slots
Space -> DB : SELECT overlapping bookings\nWHERE status IN (PENDING, CONFIRMED)
DB --> Space : overlapping bookings
Space --> Ctrl : available
deactivate Space

alt interval not available
  Ctrl --> UI : unavailable
  UI --> Student : display "Interval not available"
else interval available
  Ctrl --> UI : available
  UI --> Student : display booking form
  Student -> UI : enter purpose, attendeesCount;\nsubmit
  UI -> Ctrl : submitBooking(spaceId, start, end,\npurpose, attendeesCount)
  Ctrl -> Set : getBookingRules()
  activate Set
  Set -> DB : SELECT system_settings
  DB --> Set : rule values
  Set --> Ctrl : rules
  deactivate Set
  Ctrl -> Bk : create(student, space, start, end,\npurpose, attendeesCount)
  activate Bk
  Bk -> Bk : validateRules(rules)
  Bk -> DB : SELECT COUNT of the student's active bookings
  DB --> Bk : activeCount

  alt a rule is violated
    Bk --> Ctrl : ruleViolation(reason)
    Ctrl --> UI : error(reason)
    UI --> Student : display the violated rule
  else rules satisfied
    alt space.approvalMode = AUTO
      Bk -> Bk : confirm()
    else space.approvalMode = REQUIRES_APPROVAL
      Bk -> Bk : markPending()
    end
    Bk -> DB : INSERT booking (status)
    alt overlap rejected by database constraint
      DB --> Bk : constraint violation
      Bk --> Ctrl : conflict
      Ctrl --> UI : error("Space was just booked")
      UI --> Student : display conflict message
    else saved
      DB --> Bk : bookingId
      Bk -> Notif : create(recipient, booking, message)
      activate Notif
      note right of Notif
        recipient = student (CONFIRMED)
        recipient = responsible staff (PENDING)
      end note
      Notif -> DB : INSERT notification
      DB --> Notif : ok
      Notif --> Bk : notification
      deactivate Notif
      Bk -> DB : INSERT activity_logs (BOOKING_CREATED)
      DB --> Bk : ok
      Bk --> Ctrl : booking
      deactivate Bk
      Ctrl --> UI : bookingResult(status)
      UI --> Student : display booking confirmation\n(CONFIRMED or PENDING)
    end
  end
end
deactivate Ctrl
deactivate UI
@enduml
```

**Note:** the staff decision for a `PENDING` booking (`Staff.approveBooking` / `Staff.rejectBooking`) is shown in the Activity Diagram K.2; this sequence ends when the booking is saved and the recipient is notified.
