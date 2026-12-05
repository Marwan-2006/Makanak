# G. Non-Functional Requirements

| ID | Category | Description |
|---|---|---|
| **NFR-01** | Security | Passwords shall be stored hashed and salted. All traffic shall use HTTPS. Access shall be enforced on the server by role. |
| **NFR-02** | Performance | Search results shall appear within 3 seconds and a booking shall be processed within 3 seconds under normal load (up to 200 concurrent users). |
| **NFR-03** | Reliability and Data Integrity | The system shall guarantee that two overlapping active bookings for the same space cannot be saved, even when two students submit at the same moment. This is enforced by a database constraint. |
| **NFR-04** | Availability | The system shall be available at least 99% of the time during university hours (08:00 to 22:00); maintenance shall be scheduled outside those hours. |
| **NFR-05** | Usability | A first-time student shall complete a booking without training. The interface shall support Arabic and English, including right-to-left layout. |
| **NFR-06** | Scalability | The design shall support at least 10,000 users and 500 spaces without architectural change. |
| **NFR-07** | Maintainability | The system shall use a modular, layered design so that booking rules change through settings rather than code. |
| **NFR-08** | Auditability | Booking and administrative actions shall be logged with user and timestamp and retained for at least one academic year. |
