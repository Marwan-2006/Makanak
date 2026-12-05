# H. Actor Identification

## H.1 Student
- **Role:** the main end user, who needs a space for study, teamwork or activities.
- **Responsibilities:** provide accurate booking details, respect booking rules, cancel bookings that will not be used.
- **Interactions:** Search Available Spaces (UC-01), View Space Details (UC-05), Book a Space (UC-02), View My Bookings (UC-06), Cancel Booking (UC-07).

## H.2 University Staff
- **Role:** employees such as lab supervisors, faculty administrators and student-activity officers who are responsible for spaces.
- **Responsibilities:** keep space information and schedules correct and review pending bookings promptly.
- **Interactions:** Manage Spaces (UC-03) with Set Availability Schedule (UC-08); Manage Bookings (UC-09) with Approve or Reject Booking (UC-10).

## H.3 Administrator
- **Role:** the system owner, usually from the university's IT or student-affairs department.
- **Responsibilities:** account provisioning, role and permission assignment, booking-rule configuration and oversight of system activity.
- **Interactions:** Manage Users and Permissions (UC-11, covering FR-02 and FR-03), Manage System Settings (UC-12), Monitor System Activity (UC-13).

## H.4 Actor Relationship Note
In the Use Case Diagram Student, Staff and Administrator are three independent actors, as required. In the Class Diagram they are specialisations of the abstract `User` class, because they share sign-in and account attributes.
