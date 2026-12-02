## Project Roadmap

### 1. Authentication
**Status:** Signup completed

- [x] Signup API
- [x] Password hashing with Argon2
- [x] Duplicate email handling
- [x] Request validation
- [x] Exception handling
- [x] Signup tests
- [ ] Signin API
- [ ] Password verification
- [ ] JWT access token generation
- [ ] JWT authentication dependency
- [ ] Refresh token flow
- [ ] Logout / refresh-token invalidation

### 2. RBAC
- [ ] Permission model and CRUD
- [ ] Role model and CRUD
- [ ] Assign permissions to roles
- [ ] Assign roles to users
- [ ] Resolve a user's permissions
- [ ] Authorization dependency to check permissions

### 3. RAG Application
- [ ] PDF/TXT upload API
- [ ] Text extraction
- [ ] Text chunking
- [ ] Generate embeddings
- [ ] PostgreSQL + pgvector setup
- [ ] Store document chunks and embeddings
- [ ] Semantic search
- [ ] Question-answering API
- [ ] Integrate with central Auth/RBAC service

