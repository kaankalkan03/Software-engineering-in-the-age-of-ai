# Event RSVP Application — Development & Engineering Writeup

## Project Overview
This project involves the development, testing, security hardening, and deployment preparation of an **Event RSVP and Management Application** generated via Bolt.new. The application enables users to create events, manage attendee capacity limits, submit RSVPs, and view event rosters.

---

## AI Generation & Prompts

### Iteration Count
- **Total Prompts / Iterations:** 2 generation prompts followed by targeted code reviews and security fixes.

### Actual Prompts
1. **Prompt 1 (Initial Scaffolding):**
   > "Create a full-stack Event RSVP application where users can create events with titles, descriptions, dates, and maximum attendee capacities, and allow participants to RSVP with their name and email. Include a dashboard view showing event details, attendee lists, and capacity indicators."

2. **Prompt 2 (Refinement & Security Hardening):**
   > "Refine the application to restrict public attendee email exposure in the public event view so only event organizers see sensitive contact details. Additionally, remove any misleading waitlist notification text when event capacity is reached, replacing it with a clear 'Event Full' status message."

---

## Issues & Security Fixes

### Issue 1: Public Attendee Email Exposure
- **Description:** The initial generated code exposed raw attendee email addresses in the public-facing event attendee list component.
- **Resolution:** Implemented database access restrictions and updated the frontend UI to shield private contact details from unauthenticated public viewers while preserving organizer access.

### Issue 2: Misleading Waitlist Message
- **Description:** When an event reached maximum capacity, the UI displayed a confirmation message implying that users were added to an automated waitlist, even though waitlist persistence and notification logic were not implemented.
- **Resolution:** Removed the unsupported feature claim and updated the UI to display an explicit "Event Full" notification.

---

## Testing & Verification

- **Execution & Dependencies:**
  - Exported the application into `event-rsvp/`.
  - Successfully executed `npm ci` to install dependencies.
  - Successfully ran `npm run dev`, serving the application locally at `http://localhost:5173`.
- **Functional Testing:**
  - Verified successful event creation and validation.
  - Verified RSVP submission and strict capacity enforcement.
  - Verified persistent database connectivity across server restarts.

---

## Learning Reflection

Building and refining the Event RSVP application highlighted the importance of rigorous security audits alongside AI-assisted code generation. While Bolt.new rapidly produced a functional full-stack prototype, security oversights like public PII exposure and placeholder UI claims required deliberate intervention and architectural fixes. This workflow demonstrated that AI tools excel at accelerating initial scaffolding, but human oversight remains essential for production readiness, data privacy enforcement, and feature integrity.
