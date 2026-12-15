## Project Roadmap

### 1. Authentication
**Status:** Completed

- [x] Signup API
- [x] Password hashing with Argon2
- [x] Duplicate email handling
- [x] Request validation
- [x] Exception handling
- [x] Signup tests
- [x] Signin API
- [x] Password verification
- [x] JWT access token generation
- [x] JWT authentication dependency
- [x] Refresh token flow
    - [x] Refresh token rotation
    - [x] Revoked token rejection
    - [x] Consecutive refresh flow tests
- [x] Logout / refresh-token invalidation

### 2. RBAC
- [ ] Permission model and CRUD
- [ ] Role model and CRUD
- [ ] Assign permissions to roles
- [ ] Assign roles to users
- [ ] Resolve a user's permissions
- [ ] Authorization dependency to check permissions


### Continuous Integration (CI)

**Status:** Core CI pipeline implemented using GitHub Actions.

- [x] Create GitHub Actions workflow (`.github/workflows/ci.yml`)
- [x] Configure workflow triggers for `push` and `pull_request` events
- [x] Set up Python 3.13 runtime
- [x] Install project dependencies using Poetry
- [x] Configure PostgreSQL 17 as a CI service container
- [x] Configure PostgreSQL health checks
- [x] Configure CI environment variables (`DATABASE_URL`, `JWT_SECRET_KEY`)
- [x] Run Alembic database migrations (`alembic upgrade head`)
- [x] Execute automated test suite (`pytest -v`)
- [ ] Configure dependency caching for faster CI execution
- [ ] Add automated linting and formatting checks using Ruff
- [ ] Configure GitHub branch protection rules to require passing CI checks before merging pull requests
