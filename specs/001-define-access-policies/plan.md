# Implementation Plan: 004 — Sign-in and registration policies by application

**Branch**: `feature/speckit` (Git) · `001-define-access-policies` (Spec Kit) | **Date**: 2026-12-19 | **Spec**: [Card 004 specification](spec.md)

**Input**: `specs/001-define-access-policies/spec.md` with the initial clarifications and review follow-up.

## Summary

Deliver a versioned access contract in UserService that lets both client teams determine
the next action from a response. A verified administrator chooses one application at
a time. An employee can lose staff access and keep their customer account. Review these
decisions against synthetic examples before changing any service or client.

The first review covers customer compatibility, administrator grants and staff entry.
Count an accepted administrator for handover even while MFA is pending. Verify that
using the grant still requires MFA and application selection.

The second review covers recovery, renewal, logout and rollback. Check that any refresh
token reuse invalidates the entire affected session, including a newly issued pair.
After ADMIN logout, verify that the shared selector fails while other open sessions
remain usable.

A release candidate for the contract requires all 12 scenario groups, six success criteria
and both client walkthroughs.
Card 004 ends at contract publication. Runtime enforcement, data conversion and deployed
tests remain with the cards listed in the [migration guide](contracts/migration.md).

## Technical Context

| Dimension | Decision |
| --- | --- |
| Language/version | Markdown and JSON for this contract. UserService targets Java 25 and Spring Boot 3.5.6 in `pom.xml`. |
| Primary dependencies | Existing Spring MVC, Spring Security, Firebase Admin 9.7.1, JWT support and Jackson define the baseline. No new production dependency. |
| Storage | Git tracks the design and synthetic examples. PostgreSQL, Spring Data JPA and Flyway are existing integration constraints. No database writes. |
| Testing | Offline review with Python 3 standard library and client walkthroughs. Later service cards own JUnit, Spring Security and PostgreSQL integration tests. |
| Target platform | UserService HTTP clients, PedalPal Android, PedalPalStore Android/iOS and platform operators. |
| Project type | Existing Spring Boot web service, contract documentation in this feature. |
| Performance goals | No runtime load change. Acceptance measures decision coverage and isolation. The review must run offline without starting services. |
| Constraints | Preserve customer success envelopes, support existing accounts, protect credentials, use exact codes, separate verification from authorization. |
| Scale/scope | Four roles, three named contexts, multiple applications per administrator, 12 scenario groups, two mobile client teams. No workload sizing implied. |

## Constitution Check

[UserService constitution v1.0.0](../../.specify/memory/constitution.md). The entry check
covers scope. The exit check covers the proposed boundaries for follow-on work.

| Gate | Before research | After design |
| --- | --- | --- |
| I. Preserve packages | Pass. Documentation in one feature directory. | Pass. No package moves or new runtime layers. |
| II. HTTP boundary | Pass. Capture existing envelopes first. | Pass. Retain legacy customer shapes. New operations map request DTOs to commands in controllers and expose explicit payloads in `dto.result` without new `@JsonView` use. |
| III. Domain services | Pass. Define decisions before transport. | Pass. Domain services own validation, grant checks and command → domain → repository DTO → result mapping. Clients choose screens only. |
| IV. Domain and JPA | Pass. Logical model only. | Pass. Future domain classes stay annotation-free. The repository owns JPA conversion, takes domain writes and returns DTOs. Future schema changes need new versioned Flyway migrations per profile. |
| V. Custom API errors | Pass. Preserve stable public semantics. | Pass. Service failures map via custom exceptions and `ControllerExceptionAdvice` to safe `ApiResponse` errors. Security failures before MVC must use the same public contract. Intermediate steps are explicit results. |

## Project Structure

### Documentation (this feature)

```text
specs/001-define-access-policies/
├── spec.md
├── checklists/requirements.md
├── plan.md
├── research.md
├── data-model.md
├── contracts/
│   ├── access.md
│   ├── examples.json
│   ├── migration.md
│   └── review.md        # Created by T001 for publication evidence
└── quickstart.md
```

### Source Code (repository root)

```text
pom.xml
src/main/java/com/quetoquenana/userservice/
├── config/         SecurityConfig
├── controller/     AuthController, ApplicationController
├── dto/            ApiResponse, TokenResponse, CompleteRegistrationResponse
├── exception/      ControllerExceptionAdvice
├── service/impl/   Authentication, application and token decisions
├── model/          Persistence models
└── repository/     Spring Data JPA access
src/main/resources/db/migration/dev/
src/test/java/com/quetoquenana/userservice/
postman/collections/
```

**Structure decision** — Keep the draft contract and examples beside their source spec.
The paths above are evidence and future integration points. Card 004 publication will
link the reviewed contract from the repository documentation and align sanitized Postman
examples. No new controller, migration, production configuration or client change belongs
in this planning phase.

## Delivery and validation

1. **Phase 0** — [Research](research.md) reconciles the repository baseline with the
   customer client, verification policy and session lifecycle. Separate observed behavior
   from proposed defaults.
2. **Phase 1** — Review the [logical model](data-model.md), [wire contract](contracts/access.md)
   and [example cases](contracts/examples.json) as one version. Walk the [transition](contracts/migration.md)
   against a current and a corrected customer client.
3. **Publication handoff** — Run the [quickstart](quickstart.md). Collect the decisions of
   both client teams with messages hidden. Correct mismatches, align documentation and
   Postman and tag the agreed document version. Record either the verified client and
   service build IDs with evidence or an explicit unverified status with card 019 as
   owner. Publication requires a rollback procedure. Card 019 must verify the actual
   build pair and rollback rehearsal before promotion.

## Complexity Tracking

No constitutional exceptions. Additional services, protocol frameworks and database
changes are outside this design phase.
