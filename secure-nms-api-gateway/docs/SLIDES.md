# Presentation: Secure API Gateway for NMS

---

### Slide 1: Title Slide

**Secure API Gateway for NMS Northbound Interfaces**

-   Your Name
-   Course/Project Name
-   Date

---

### Slide 2: Agenda

1.  Problem Statement
2.  Project Goals
3.  System Architecture
4.  Security Deep Dive
5.  Live Demonstration
6.  Testing Strategy
7.  Conclusion & Future Work
8.  Q&A

---

### Slide 3: The Problem: Unsecured NMS Interfaces

-   **What is an NMS NBI?**
    -   Northbound Interface: How external systems consume NMS data.
    -   Critical for automation, monitoring, and OSS/BSS integration.
-   **The Risks of Direct Exposure:**
    -   No central control point.
    -   Each service must handle its own security (duplication, inconsistency).
    -   Vulnerable to DoS attacks, unauthorized access, data tampering.
    -   Difficult to monitor and audit.

---

### Slide 4: Project Goals

-   **Build a "Digital Front Door"** for the NMS.
-   **Centralize Security**: Enforce authentication, authorization, and traffic policies in one place.
-   **Modernize Authentication**: Implement OAuth2 and JWT, the industry standard for APIs.
-   **Improve Scalability & Resilience**: Use a microservices and container-based architecture.
-   **Provide Observability**: Enable logging and monitoring of all API traffic.

---

### Slide 5: System Architecture

*(Show the architecture diagram)*

-   **Client**: Any application that needs NMS data.
-   **API Gateway (Kong)**: The single entry point. The "Security Guard".
-   **Auth Server (FastAPI)**: The "Identity Provider". Issues and validates credentials.
-   **Mock NMS (FastAPI)**: The backend service we are protecting.
-   **Databases**: PostgreSQL for auth data, SQLite for mock NMS data.
-   **Frontend**: A Streamlit dashboard for easy interaction.

---

### Slide 6: Security Deep Dive: Authentication Flow

*(Show the data flow diagram)*

1.  Client requests a token from the Auth Server (via Gateway).
2.  Auth Server validates credentials, issues a signed JWT.
3.  Client presents the JWT to the Gateway to access the NMS API.
4.  Gateway validates the JWT's signature and claims (e.g., expiry).
5.  If valid, the request is forwarded to the NMS service.

---

### Slide 7: Security Deep Dive: Key Features

-   **Asymmetric Signatures (RS256)**: Auth Server signs with a private key, Gateway verifies with a public key. The private key is never exposed.
-   **Dynamic Key Discovery (JWKS)**: Gateway automatically fetches the public key. Supports key rotation without downtime.
-   **Rate Limiting**: Prevents any single client from overwhelming the system.
-   **Defense-in-Depth**: Multiple layers of security (TLS, Gateway policies, Auth server).

---

### Slide 8: Live Demonstration

1.  **Show the running services** using `docker ps`.
2.  **Open the Streamlit Dashboard** (http://localhost:8501).
3.  **Attempt to call the NMS API** without a token (show it fails).
4.  **Get a token** using the Client Credentials flow.
5.  **Show the decoded JWT** and explain the claims (`sub`, `exp`, `jti`).
6.  **Call the NMS API** successfully with the token.
7.  **Show Kong logs** to demonstrate request logging.

---

### Slide 9: Testing Strategy

-   **Unit Tests (`pytest`)**:
    -   Tested business logic of each service in isolation.
    -   Used in-memory databases for speed.
-   **Integration Tests (`pytest` + `requests`)**:
    -   Tested the entire system running in Docker.
    -   Simulated real client-to-gateway interactions.
-   **Load Tests (`locust`)**:
    -   Simulated concurrent users to measure performance.
-   **CI/CD Pipeline (GitHub Actions)**:
    -   Automated all tests on every code change.

---

### Slide 10: Conclusion

-   **Successfully Implemented**: A secure, modern, and scalable API Gateway solution.
-   **Centralized Security**: Decoupled security from backend services, improving maintainability.
-   **Production-Ready Pattern**: The architecture is a blueprint for real-world secure API systems.

---

### Slide 11: Future Work

-   **Fine-grained Authorization**: Implement OAuth2 scopes to control access to specific endpoints or actions.
-   **Distributed Tracing**: Add Jaeger or Zipkin for end-to-end request tracing.
-   **Enhanced Auditing**: Log all API calls to a dedicated, secure audit database.
-   **Automated Key Rotation**: Build a mechanism to rotate JWT signing keys periodically.

---

### Slide 12: Q&A

**Thank you! Any questions?**
