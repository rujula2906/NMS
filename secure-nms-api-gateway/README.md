# Secure API Gateway for NMS Northbound Interfaces (NBI)

This project provides a secure, scalable, and production-ready API Gateway for a Network Management System (NMS). It acts as a single, controlled entry point for all northbound client applications, enforcing security, monitoring, and traffic management policies.

The solution is built on a microservices architecture, is fully containerized with Docker, and includes a complete CI/CD pipeline using GitHub Actions.

## Table of Contents
- [Architecture](#architecture)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Local Development Setup](#local-development-setup)
- [Usage](#usage)
  - [Frontend Dashboard](#frontend-dashboard)
  - [API Endpoints](#api-endpoints)
- [Security](#security)
  - [Threat Model (STRIDE)](#threat-model-stride)
- [Testing](#testing)
- [CI/CD Pipeline](#cicd-pipeline)
- [Project Structure](#project-structure)

## Architecture

### Component Diagram
```
+-----------------+      +-----------------+      +----------------------+      +-----------------+
|                 |      |                 |      |                      |      |                 |
|  Client Apps    |----->|   API Gateway   |----->|    Auth Server       |----->|   Auth DB       |
| (Postman, UI)   |      |     (Kong)      |      | (FastAPI, OAuth2)    |      |  (PostgreSQL)   |
|                 |      |                 |      |                      |      |                 |
+-----------------+      +-------+---------+      +----------------------+      +-----------------+
                                 |
                                 |
                  +--------------v--------------+      +-----------------+
                  |                             |      |                 |
                  |      Mock NMS Service       |----->|   NMS Data DB   |
                  |         (FastAPI)           |      |    (SQLite)     |
                  |                             |      |                 |
                  +-----------------------------+      +-----------------+
```

### Data Flow (JWT Authentication)
1.  **Client requests a token**: The client sends its credentials (either user password or client credentials) to the `/auth/token` endpoint on the API Gateway.
2.  **Gateway forwards to Auth Server**: Kong routes the request to the Auth Server.
3.  **Auth Server validates credentials**: The Auth Server checks the credentials against its database.
4.  **Auth Server issues JWT**: If valid, the Auth Server creates a JWT, signs it with its private RS256 key, and returns it to the client.
5.  **Client calls NMS API**: The client includes the JWT in the `Authorization: Bearer <token>` header when making requests to protected NMS endpoints (e.g., `/nms/devices`).
6.  **Gateway validates JWT**: Kong intercepts the request. The JWT plugin inspects the token.
7.  **Kong verifies signature**: The plugin fetches the public key from the Auth Server's `/.well-known/jwks.json` endpoint (this is cached) and verifies the token's signature. It also checks the expiration time (`exp` claim).
8.  **Gateway proxies to NMS Service**: If the token is valid, Kong forwards the request to the Mock NMS service.
9.  **NMS Service responds**: The NMS service processes the request and sends the response back through the gateway to the client.

## Features
- **OAuth2 Authentication**: Secure `client_credentials` and `password` grant types.
- **JWT Protection**: All NMS API endpoints are protected using JSON Web Tokens (JWT) signed with RS256.
- **Declarative API Gateway**: Kong is configured declaratively for easy management and version control.
- **Rate Limiting**: Protects backend services from being overwhelmed.
- **Containerized Services**: Fully containerized with Docker and orchestrated with Docker Compose.
- **Developer Experience**: Comes with VS Code launch and task configurations for easy debugging and development.
- **CI/CD**: Automated linting, testing, and building with GitHub Actions.
- **Monitoring Dashboard**: A simple Streamlit frontend to interact with the API and view service health.

## Technology Stack
- **Backend**: Python, FastAPI
- **API Gateway**: Kong
- **Databases**: PostgreSQL (Auth), SQLite (Mock NMS)
- **Frontend**: Streamlit
- **Containerization**: Docker, Docker Compose
- **CI/CD**: GitHub Actions
- **Testing**: Pytest, Locust

## Getting Started

### Prerequisites
- [Docker](https://www.docker.com/get-started) and Docker Compose
- [Visual Studio Code](https://code.visualstudio.com/) with the [Docker](https://marketplace.visualstudio.com/items?itemName=ms-azuretools.vscode-docker) and [Python](https://marketplace.visualstudio.com/items?itemName=ms-python.python) extensions.
- A copy of this repository.

### Local Development Setup
1.  **Clone the repository**
    ```bash
    git clone <your-repo-url>
    cd secure-nms-api-gateway
    ```

2.  **Create Environment File**
    Copy the example environment file. No changes are needed for local development with default settings.
    ```bash
    cp .env.example .env
    ```

3.  **Generate Certificates**
    For HTTPS and JWT signing, you need to generate local certificates.
    ```bash
    mkdir dev-certs
    openssl req -x509 -newkey rsa:4096 -keyout dev-certs/jwt-private.pem -out dev-certs/jwt-public.pem -sha256 -days 365 -nodes -subj "/CN=NMSSecureGateway/O=Dev/C=US"
    openssl req -x509 -newkey rsa:4096 -keyout dev-certs/localhost.key -out dev-certs/localhost.crt -sha256 -days 365 -nodes -subj "/CN=localhost"
    ```
    *(Note: On Windows, you may need to use `openssl` via Git Bash or WSL.)*

4.  **Build and Run with Docker Compose**
    You can use the integrated VS Code task to start the environment.
    - Open the command palette (`Ctrl+Shift+P`) and select `Tasks: Run Build Task`.
    - Choose `Start Dev Environment`.
    
    Alternatively, use the command line:
    ```bash
    docker-compose up --build -d
    ```

5.  **Verify Services are Running**
    - **Frontend Dashboard**: Open [http://localhost:8501](http://localhost:8501)
    - **Kong Admin API**: [http://localhost:8001](http://localhost:8001)
    - **Mock NMS API Docs**: [http://localhost:8002/docs](http://localhost:8002/docs)
    - **Auth Server API Docs**: [http://localhost:8003/docs](http://localhost:8003/docs)

## Usage

### Frontend Dashboard
The dashboard at [http://localhost:8501](http://localhost:8501) is the easiest way to interact with the system. You can:
1.  Get an access token using either client credentials or a user password.
2.  View the decoded JWT.
3.  Make authenticated calls to the NMS API via the gateway.
4.  Check the health status of the services.

### API Endpoints
All endpoints are accessed through the API Gateway at `http://localhost:80`.

| Method | Path                  | Description                               | Authentication |
|--------|-----------------------|-------------------------------------------|----------------|
| POST   | `/auth/token`         | Get an OAuth2 access token.               | None           |
| POST   | `/auth/introspect`    | Validate a token (for resource servers).  | Bearer Token   |
| POST   | `/auth/revoke`        | Revoke a token.                           | Bearer Token   |
| GET    | `/nms/devices`        | Get a list of simulated devices.          | Bearer Token   |
| GET    | `/nms/alarms`         | Get a list of simulated alarms.           | Bearer Token   |
| GET    | `/nms/metrics`        | Get a list of simulated metrics.          | Bearer Token   |
| POST   | `/nms/simulate`       | Regenerate the mock NMS data.             | Bearer Token   |

## Security

### Threat Model (STRIDE)

| Category      | Threat                                      | Mitigation                                                                                             |
|---------------|---------------------------------------------|--------------------------------------------------------------------------------------------------------|
| **S**poofing  | Attacker impersonates a valid user/client.  | **OAuth2**: Strong credentials and token-based auth. Clients are authenticated.                        |
| **T**ampering | Attacker modifies data in transit.          | **TLS/HTTPS**: Communication with the gateway is encrypted. **JWT Signature**: RS256 signature prevents token tampering. |
| **R**epudiation| A user denies performing an action.         | **Audit Logging**: Kong can be configured to log all requests to a database, providing an audit trail. |
| **I**nformation Disclosure | Attacker sniffs tokens or sensitive data. | **TLS/HTTPS**: Encrypts all traffic. **Token Introspection**: Resource servers don't need to decode JWTs themselves. |
| **D**enial of Service | Attacker floods the API with requests. | **Rate Limiting Plugin**: Kong limits the number of requests a client can make in a given time.      |
| **E**levation of Privilege | A user accesses resources they shouldn't. | **Scopes (Future)**: OAuth2 scopes can be used to limit what a token can be used for. Not yet implemented. |

## Testing
The project includes a full suite of tests.

- **Unit Tests**: Test individual components in isolation.
  ```bash
  pytest tests/unit
  ```
- **Integration Tests**: Test the entire stack running together.
  ```bash
  # Make sure the environment is running
  docker-compose up -d
  pytest tests/integration
  ```
- **Load Tests**: A Locust file is provided for basic load testing.
  ```bash
  locust -f locust/locustfile.py --host http://localhost:80
  ```

## CI/CD Pipeline
The CI pipeline is defined in `.github/workflows/ci.yml` and runs on every push/pull request to `main`. It performs:
1.  **Linting**: Checks code style with `flake8`.
2.  **Unit Testing**: Runs `pytest` on the `tests/unit` directory.
3.  **Build & Integration Test**: Builds all Docker images, starts the full stack, and runs integration tests against the live gateway.

## Project Structure
```
/
├── .github/            # GitHub Actions workflows
├── .vscode/            # VS Code settings
├── api-gateway/        # Kong declarative config
├── auth-server/        # OAuth2 server (FastAPI)
├── dev-certs/          # Self-signed certs for dev
├── docs/               # Project documentation
├── frontend/           # Streamlit dashboard
├── locust/             # Load testing scripts
├── mock-nms/           # Mock NMS service (FastAPI)
├── postman/            # Postman collection
├── tests/              # Unit and integration tests
├── .env.example        # Environment variable template
├── docker-compose.yml  # Main Docker Compose file
└── README.md           # This file
```
