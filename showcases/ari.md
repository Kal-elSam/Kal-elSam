# ARI — Applied AI and business automation

**Role:** Independent product engineering · **Source:** Private

## Problem

Appointment-based businesses need to handle routine inquiries, qualify leads and coordinate scheduling across messaging and calendar services.

## Engineering approach

A conversation-to-action application connects conversational workflows with backend services, persistence and external integrations. The codebase is organized into an Express API and a Next.js dashboard, with separate areas for conversations, appointments, booking, authentication and notifications.

```mermaid
flowchart LR
    A[Messaging channel] --> B[Backend API]
    B --> C[Conversation and booking workflows]
    C --> D[Calendar integration]
    C --> E[(Application data)]
    F[Operations dashboard] --> B
```

Conceptual component diagram; implementation details are intentionally omitted.

## Technical decisions

- Separate conversational handling from business operations and integrations.
- Use PostgreSQL-backed persistence and a web dashboard for operational interaction.
- Integrate external messaging and calendar services rather than rebuilding them.
- Support local development with Docker Compose and automated API and dashboard testing commands.

## Engineering verification scope

- Conversation lifecycle: explicit conversation states and persisted context.
- Booking interactions: deterministic handling of confirmations, cancellations and rescheduling alongside AI-assisted conversation.
- Human handoff: application-level handling of requests for human assistance.
- Verification: Vitest commands for API and dashboard code; test coverage and end-to-end delivery status are not asserted here.

These are high-level implementation descriptions. The private codebase is not presented as independently reproducible public software, and no production reliability or customer outcome is claimed.

## Technology and evidence

Node.js, Express, Next.js, PostgreSQL, Docker, WhatsApp Cloud API, Google Calendar OAuth and Vitest. LangGraph is declared as an API dependency; this is not a claim of production graph orchestration. The repository contains application modules, integration code and test configuration. No customer data, credentials, deployment topology, source code or unverified business metrics are published.
