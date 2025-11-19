# Viva Voce: Potential Questions & Answers

### Q1: Why did you choose a microservices architecture? What are the pros and cons?

**Answer:**
I chose a microservices architecture because it offers better scalability, flexibility, and resilience compared to a monolith.

-   **Pros**:
    -   **Independent Deployment**: Each service (auth, NMS) can be updated and deployed independently without affecting others.
    -   **Technology Diversity**: We could have written the Auth Server in Node.js and the NMS in Python if we wanted to. It allows using the best tool for the job.
    -   **Resilience**: If the NMS service fails, the Auth Server can still operate, and the gateway can handle the failure gracefully (e.g., by returning a 503 error).
    -   **Scalability**: We can scale the NMS service to handle more traffic without needing to scale the Auth Server, and vice-versa.

-   **Cons**:
    -   **Operational Complexity**: It's more complex to manage multiple services, databases, and their interactions. Docker and Docker Compose help manage this, but it's still a challenge.
    -   **Network Latency**: Services communicate over the network, which is slower than in-process calls in a monolith.
    -   **Distributed Data Management**: Keeping data consistent across services can be difficult. In my project, I kept the data separate (auth data in PostgreSQL, NMS data in SQLite) to minimize this issue.

---

### Q2: You used Kong as an API Gateway. Why not build a custom gateway or use another tool like NGINX?

**Answer:**
I chose Kong for several reasons:

-   **Feature-Rich and Battle-Tested**: Kong is a mature, open-source project specifically designed as an API Gateway. It comes with a rich ecosystem of plugins for security, traffic control, logging, and more. Building this from scratch would be reinventing the wheel.
-   **Declarative Configuration**: Kong can be configured using a YAML or JSON file. This is a huge advantage for DevOps and GitOps practices. The entire gateway configuration can be version-controlled, reviewed, and deployed automatically.
-   **Performance**: Kong is built on top of NGINX, so it's extremely fast and efficient at proxying requests.
-   **Extensibility**: It's easy to write custom plugins in Lua if the existing ones don't meet the requirements.

While NGINX is a great reverse proxy, it doesn't have the same API-centric features out-of-the-box. You would need to add a lot of custom configuration and possibly use paid modules or OpenResty scripting to achieve what Kong provides easily.

---

### Q3: Explain your choice of RS256 for JWT signing. What is the advantage over HS256?

**Answer:**
RS256 is an **asymmetric** algorithm, while HS256 is a **symmetric** algorithm. This has a major security implication.

-   **HS256 (Symmetric)**: Uses the **same secret key** to both sign and verify the token. This means that any service that needs to validate a token must have a copy of the secret key. If that key leaks from any of your services, an attacker can forge new tokens.

-   **RS256 (Asymmetric)**: Uses a **private key** to sign the token and a **public key** to verify it.
    -   In my project, the **Auth Server** is the only component that has the private key. It's kept secret and is used only for signing new tokens.
    -   The **API Gateway (Kong)** only needs the public key to verify tokens. The public key is not a secret and can be shared openly. I exposed it via a `/.well-known/jwks.json` endpoint.

The key advantage is **security and separation of concerns**. The highly sensitive private key is kept in one secure location (the Auth Server). The other services don't need it, which significantly reduces the risk of it being compromised.

---

### Q4: How does the token revocation work, and why is it important?

**Answer:**
JWTs are stateless. Once a JWT is issued, it is valid until its expiration time (`exp` claim). This is efficient because you don't need to check a database on every request. However, it creates a problem: if a token is stolen, it can be used by an attacker until it expires.

My token revocation system solves this:
1.  **Unique Identifier**: When a new JWT is created, I add a unique ID to it, called a `jti` (JWT ID).
2.  **Revocation Endpoint**: I created a `/revoke` endpoint on the Auth Server. When this endpoint is called with a token, the server extracts the `jti` from the token and adds it to a "revocation list" in the database.
3.  **Introspection Check**: The `/introspect` endpoint, which is used to check a token's validity, now also checks if the token's `jti` is in the revocation list. If it is, the token is considered inactive, even if it hasn't expired.

This is important for security incidents. For example, if a user reports that their account was compromised, you can immediately revoke all their active tokens, logging them out and preventing further misuse.

---

### Q5: Your integration tests run inside the CI/CD pipeline. How does that work?

**Answer:**
The `build-and-integration-test` job in my GitHub Actions workflow is designed to test the system in an environment that is as close to production as possible.

1.  **Checkout Code**: The workflow starts by checking out the source code.
2.  **Build Docker Images**: It uses `docker-compose up --build -d` to build the Docker images for all services and start them in the background.
3.  **Wait for Services**: It includes a `sleep` command to wait for all the services and databases to initialize and become healthy. A more advanced setup would use a script that actively polls the health check endpoints.
4.  **Run Tests**: It then executes the `pytest tests/integration` command on the CI runner. These Python test scripts make real HTTP requests to `http://localhost:80`, which is the API Gateway running inside Docker.
5.  **Assert and Teardown**: The tests assert that the responses from the gateway are correct (e.g., a 200 OK for a valid request, a 401 for an invalid one). After the tests complete, the `docker-compose down` command is run to stop and clean up the services.

This approach gives me high confidence that all the services are configured correctly and can communicate with each other as expected.
