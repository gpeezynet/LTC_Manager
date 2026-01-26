# {{TITLE}} - Build Tickets

<!--
BUILD_TICKETS.md is your implementation roadmap.
Each ticket should be something a developer can START immediately.

Rules for good tickets:
1. SPECIFIC: "Add login endpoint" not "Build auth"
2. SMALL: 1-3 days max per ticket
3. TESTABLE: DoD answers "is this done?" with yes/no
4. ORDERED: Dependencies flow top-to-bottom within phases
-->

## Phase 0: Project Setup
**Goal**: Development environment ready, CI/CD pipeline working

<!--
Phase 0 is always the same: get the project runnable.
Don't skip this - a broken dev setup wastes everyone's time.
-->

### T0.1: Repository Setup
- [ ] Initialize repository with .gitignore
- [ ] Set up branch protection rules
- [ ] Create README with setup instructions
- **DoD**: New developer can clone and run in <15 minutes

### T0.2: Development Environment
- [ ] TODO: Define dependencies (language version, packages)
- [ ] TODO: Create dev container or setup script
- [ ] TODO: Document local setup steps
- **DoD**: `make setup && make run` works (or equivalent)

### T0.3: CI/CD Pipeline
- [ ] TODO: Linting on PR
- [ ] TODO: Tests on PR
- [ ] TODO: Deploy to staging on merge (if applicable)
- **DoD**: Green PR required to merge

---

## Phase 1: Core Foundation
**Goal**: TODO - What's the minimal working system?

<!--
Phase 1 = "Hello World" for your app.
What's the smallest thing that proves the concept works?

Example goals:
- "Can upload a file and get a URL back"
- "Can create an account and log in"
- "Can process a single input and see output"
-->

### T1.1: TODO - First Ticket Title
<!--
Ticket format:
- Title: Verb + noun (e.g., "Implement user registration endpoint")
- Tasks: Checkbox items a dev can check off
- DoD: How we KNOW it's done (observable behavior)
- Acceptance: Edge cases and requirements
-->
- [ ] TODO: Specific implementation task
- [ ] TODO: Specific implementation task
- [ ] TODO: Write tests for above
- **DoD**: TODO - Observable behavior proving this works
- **Acceptance Criteria**:
  - [ ] TODO: Edge case or requirement
  - [ ] TODO: Edge case or requirement

### T1.2: TODO - Second Ticket Title
- [ ] TODO: Specific task
- [ ] TODO: Specific task
- **DoD**: TODO
- **Acceptance Criteria**:
  - [ ] TODO

---

## Phase 2: Feature Complete
**Goal**: TODO - All v1 features working

<!--
Phase 2 = everything from CONCEPT.md "in scope" is implemented.
Not polished, not optimized, but functionally complete.
-->

### T2.1: TODO
- [ ] TODO
- **DoD**: TODO

### T2.2: TODO
- [ ] TODO
- **DoD**: TODO

---

## Phase 3: Polish & Launch
**Goal**: Production-ready

<!--
Phase 3 = ready for real users.
Error handling, edge cases, documentation, performance.
-->

### T3.1: Error Handling & Edge Cases
- [ ] TODO: Identify edge cases from TEST_PLAN.md
- [ ] TODO: Add proper error handling
- [ ] TODO: User-friendly error messages
- **DoD**: No unhandled errors in logs during testing

### T3.2: Documentation
- [ ] TODO: API/usage documentation
- [ ] TODO: README with quick start
- [ ] TODO: Troubleshooting guide
- **DoD**: New user can get started without asking questions

### T3.3: Performance Audit
- [ ] TODO: Profile slow paths
- [ ] TODO: Optimize critical paths
- **DoD**: Meets performance criteria from CONCEPT.md

---

## Backlog (Future Phases)
<!--
Items from "Out of Scope" in CONCEPT.md live here.
Keeps them visible without cluttering active work.
-->
- TODO: Feature idea for v2
- TODO: Nice-to-have optimization
- TODO: Integration with X
