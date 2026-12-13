# Event RSVP Application

A modern, full-stack Event RSVP and Management application built with AI assistance (Bolt.new) and verified through rigorous testing, security audits, and code reviews.

---

## Prerequisites

- **Node.js**: Version 18.x or higher (`node -v`)
- **npm**: Version 9.x or higher (`npm -v`)
- **Database**: PostgreSQL (or configured persistent database backend)

---

## Installation

1. Clone the repository and navigate to the project directory:
   ```bash
   cd event-rsvp
   ```
2. Install dependencies:
   ```bash
   npm ci
   ```

---

## Environment Variables

Copy `.env.example` to `.env` and configure your local environment settings:
```bash
cp .env.example .env
```

| Variable | Description | Default / Example |
|---|---|---|
| `DATABASE_URL` | Connection string for the persistent database | `postgresql://postgres:password@localhost:5432/event_rsvp` |
| `PORT` | Local development port | `5173` |
| `NODE_ENV` | Environment mode | `development` |

---

## Database Setup

1. Ensure your PostgreSQL service is running.
2. Create the target database:
   ```sql
   CREATE DATABASE event_rsvp;
   ```
3. Run any required migration/initialization scripts (or let the application auto-migrate on startup).

---

## Local Execution

Start the development server:
```bash
npm run dev
```
Open your browser and navigate to:
```
http://localhost:5173
```

---

## Build & Verification

- **Build**: `npm run build`
- **Lint**: `npm run lint`
- **Type Check**: `npm run tsc` (or `npx tsc --noEmit`)
