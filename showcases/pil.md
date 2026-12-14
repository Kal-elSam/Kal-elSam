# Private Income Lab — Financial software engineering

**Role:** Independent systems engineering · **Source:** Private · **Status:** Under development

## Problem

Financial records, rates and reporting need a consistent data model and precise arithmetic. The engineering objective is to separate financial calculations from persistence, external data and presentation.

## Engineering approach

The Rust workspace separates the financial domain, persistence, rate handling, reporting, security and the application entry point. The CLI and read API compose these modules; SQLite handles persistence.

```mermaid
flowchart TD
    A[CLI and read API] --> B[Financial domain]
    A --> C[Rate handling]
    A --> D[Reporting]
    A --> E[Persistence]
    E --> F[(SQLite)]
    A --> G[Security]
```

Conceptual view of module responsibilities, not a deployment or security topology.

## Technical decisions

- Represent monetary values in minor units and use decimal arithmetic for rates.
- Separate pure financial calculations from persistence and external interaction.
- Use Rust workspace boundaries to make responsibilities explicit.
- Keep a CI workflow and dependency/security-check configuration in the project.

## Technology and evidence

Rust, Cargo workspaces, SQLite, SQLx, Tokio and Axum. The source contains six workspace crates, manifests and CI configuration. The showcase does not publish personal financial data, source code, secrets, account details or claims of investment performance.
