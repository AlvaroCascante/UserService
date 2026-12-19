<!--
Sync Impact Report
Version change: Unversioned scaffold → 1.0.0 (initial ratification)
Modified principles: None. All five principles are new.
Added principles:
  I. Preserve the Spring Boot package structure
  II. Keep HTTP contracts in controllers and DTOs
  III. Group business logic by domain in services
  IV. Separate domain objects from JPA models
  V. Handle API errors through custom exceptions
Added sections: Request and response flow, Database migrations, Governance
Removed sections: None
Deferred items: None
-->

# UserService Constitution

## Core Principles

### I. Preserve the Spring Boot package structure

Changes MUST follow the existing package structure under
`com.quetoquenana.userservice`. Keep Spring configuration in `config`, service
interfaces in `service`, and their implementations in `service.impl`.

These rules apply to new code and to the parts of an existing flow explicitly
being refactored. Existing service methods may continue accepting request DTOs,
and existing endpoints may retain `@JsonView` until refactored. A change to one
operation does not require migrating the rest of its controller or service.

### II. Keep HTTP contracts in controllers and DTOs

The `controller` package is the entry point for web services. Controllers MUST
bind request bodies to `*Request` classes in `dto`, map request data and relevant
path or query parameters to a `*Command` in `command`, and call a service.
Controllers MUST leave business decisions and repository access to services.

New success payloads MUST use explicit `*Result` classes in `dto.result`.
Each result defines exactly which fields the client receives. New code MUST
NOT use `@JsonView` or serialize JPA models, domain objects, or repository DTOs
directly. Controllers may wrap results in the existing `ApiResponse` envelope
where the API contract calls for it. Bodyless responses need no result class.

### III. Group business logic by domain in services

Service methods implement use cases. Group related operations in the service
for their business domain. New use cases MUST accept their inputs as commands.
Services MUST perform business validation, enforce domain rules, and retrieve
data through repositories or other services. They MUST map commands to domain
objects for persistence and map returned DTOs to results for the controller.
This keeps business decisions independent of HTTP binding and response formatting.

### IV. Separate domain objects from JPA models

New components MUST represent domain concepts with annotation-free Java classes.
Keep JPA mappings and other persistence annotations on data models in `model`.
Existing annotated models may remain in place.

Repositories in `repository` MUST use Spring Data JPA. New repository operations
exposed to services MUST accept domain objects for writes and return DTOs for
data they provide. Keep conversions between domain objects, JPA models, and
repository DTOs inside the repository package. Spring Data methods that work
with entities can remain internal to that implementation. This keeps persistence
details out of new business logic.

### V. Handle API errors through custom exceptions

Every error returned by a new or refactored web operation MUST be represented
by a custom exception in `exception`. Reuse an existing exception when its
meaning matches the failure. Services MUST raise these exceptions for business
rule violations. `exception.ControllerExceptionAdvice` MUST translate them into
the appropriate HTTP status and `ApiResponse` error body.

Map framework and persistence failures to custom exceptions before rendering
the response. Controllers MUST NOT build ad hoc error bodies. Error responses
MUST NOT expose raw exception messages to clients.

## Request and response flow

For a write that returns data, each layer owns a specific mapping.

| Layer | Input | Output |
| --- | --- | --- |
| Controller | Request and HTTP parameters | Command for the service |
| Service | Command | Domain object after business validation |
| Repository | Domain object | DTO from the JPA operation |
| Service | Repository DTO | Result for the controller |
| Controller | Result | HTTP response |

A read can use lookup criteria from the command without constructing an object
to persist. The service still maps the returned DTO to a result.

## Database migrations

Database schema changes MUST use versioned Flyway migrations under
`src/main/resources/db/migration/` in the locations configured for the affected
Spring profiles. Add a new migration for changes to an already applied version
so existing databases and fresh installations follow the same migration history.

## Governance

This constitution governs new work when legacy examples differ. During the
Spec Kit Constitution Check and code review, verify the affected mappings,
business validation, custom error handling, and any required migrations.
Identify any legacy behavior deliberately retained within the change.

Propose amendments with their rationale and impact on existing code. On
maintainer approval, update this document, its version, and the amendment date.
Use a major release for incompatible rule changes or removals, a minor release
for new or materially expanded guidance, and a patch for clarifications.

**Version**: 1.0.0 | **Ratified**: 2026-12-19 | **Last Amended**: 2026-12-19
