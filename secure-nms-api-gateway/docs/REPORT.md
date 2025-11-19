# Secure API Gateway for NMS Northbound Interfaces: A Microservices-Based Implementation

**Author**: [Your Name]
**Date**: November 19, 2025

## Abstract

This report details the design, implementation, and evaluation of a secure API Gateway for a Network Management System's (NMS) Northbound Interface (NBI). The primary objective is to provide a robust, centralized, and secure entry point for all external clients interacting with the NMS. The solution leverages a microservices architecture, containerization with Docker, and modern security standards like OAuth2 and JSON Web Tokens (JWT). The system includes a declarative API Gateway (Kong), a dedicated authentication server, a mock backend service, and a monitoring dashboard, demonstrating a production-ready pattern for secure API exposure.

## 1. Introduction

Network Management Systems are critical for monitoring and controlling network infrastructure. Their Northbound Interfaces (NBIs) expose data and operational capabilities to a wide range of clients, from automated scripts to operator dashboards. As networks become more complex and automated, securing these NBIs is paramount. An unsecured NBI can lead to unauthorized access, data breaches, and potentially catastrophic network misconfigurations.

This project addresses this challenge by implementing a secure API Gateway pattern. The gateway acts as a reverse proxy and a policy enforcement point, decoupling security concerns from the backend NMS services.

### 1.1. Problem Statement

Directly exposing NMS services to clients introduces significant security risks and operational overhead. Each service would need to implement its own authentication, authorization, rate limiting, and logging, leading to code duplication and inconsistent security policies. The goal of this project is to design and build a centralized gateway that externalizes these cross-cutting concerns.

### 1.2. Project Objectives

-   **Centralized Security**: Implement a single point of entry where security policies are enforced.
-   **Modern Authentication**: Utilize OAuth2 and JWTs for secure, token-based access.
-   **Scalability & Resilience**: Employ a containerized, microservices-based architecture.
-   **Observability**: Implement logging and health monitoring.
-   **Developer-Friendliness**: Ensure the system is easy to set up, run, and test for local development.

## 2. System Design and Architecture

The system is composed of several independent but interconnected services, orchestrated by Docker Compose.

### 2.1. Architectural Diagram

*(See main README for diagram)*

### 2.2. Component Breakdown

-   **API Gateway (Kong)**: The public-facing entry point. It is responsible for routing requests, validating JWTs, enforcing rate limits, and logging. It is configured declaratively using a `kong.yml` file, which allows its configuration to be version-controlled.

-   **Authentication Server (FastAPI)**: A dedicated OAuth2 server. It handles user and client authentication, issues signed JWTs (using RS256), and provides endpoints for token introspection and revocation. It uses a PostgreSQL database to store user/client data and a token revocation list.

-   **Mock NMS Service (FastAPI)**: A backend service that simulates a real NMS. It exposes endpoints for typical NMS data like devices, alarms, and metrics, and uses a simple SQLite database for data persistence.

-   **Frontend Dashboard (Streamlit)**: A web-based UI that provides a simple way to interact with the system, including obtaining tokens and making API calls.

-   **Databases (PostgreSQL, SQLite)**: PostgreSQL is used for the authentication server due to its robustness, while SQLite is sufficient for the mock NMS service.

## 3. Security Implementation

Security is the cornerstone of this project. The following features were implemented to create a defense-in-depth posture.

### 3.1. Authentication with OAuth2 and JWT

The system uses the OAuth2 framework to manage access.
-   **RS256 Signature**: JWTs are signed using an asymmetric algorithm (RS256). The Auth Server signs tokens with a private key, and the API Gateway (or any other service) can verify them with a public key. This is more secure than symmetric algorithms (like HS256) because the private key never needs to be shared.
-   **JWKS Endpoint**: The Auth Server exposes a `/.well-known/jwks.json` endpoint. This allows the API Gateway to dynamically fetch the public key for JWT validation, avoiding the need to hardcode keys in the gateway configuration.
-   **Token Revocation**: A token revocation list is maintained. If a token is compromised, it can be revoked before its natural expiry time.

### 3.2. API Gateway Security Policies

Kong enforces several security policies at the edge:
-   **JWT Validation**: The `jwt` plugin automatically validates the token on every request to a protected service.
-   **Rate Limiting**: The `rate-limiting` plugin prevents abuse and ensures fair usage.
-   **IP Whitelisting**: The `ip-restriction` plugin can be configured to only allow requests from trusted IP addresses.

### 3.3. Threat Model (STRIDE)

A STRIDE analysis was performed to identify and mitigate potential threats.

| Category      | Threat & Mitigation                                                                                             |
|---------------|-----------------------------------------------------------------------------------------------------------------|
| **S**poofing  | **Threat**: An attacker could try to impersonate a legitimate client. <br> **Mitigation**: OAuth2 requires clients to authenticate with a secret. User accounts have strong password hashing (bcrypt). |
| **T**ampering | **Threat**: An attacker could modify a JWT to gain higher privileges. <br> **Mitigation**: The RS256 signature on the JWT makes any tampering detectable, as the signature would become invalid. |
| **R**epudiation| **Threat**: A legitimate user could deny making a malicious API call. <br> **Mitigation**: The API Gateway can be configured to create an immutable audit log of all requests, including the identity (from the JWT `sub` or `client_id` claim) of the caller. |
| **I**nformation Disclosure | **Threat**: An attacker could intercept a token in transit. <br> **Mitigation**: Enforcing TLS/HTTPS on the gateway encrypts all traffic between the client and the gateway. |
| **D**enial of Service | **Threat**: An attacker could overwhelm the backend services with a flood of requests. <br> **Mitigation**: The rate-limiting plugin on the gateway throttles requests from abusive clients. |
| **E**levation of Privilege | **Threat**: A user with limited permissions could try to access an admin-only endpoint. <br> **Mitigation**: This is handled by authorization. While not fully implemented in this project, the foundation is laid with OAuth2 `scopes`. A backend service would inspect the `scope` claim in the JWT to make authorization decisions. |

## 4. Testing and Evaluation

A multi-layered testing strategy was employed to ensure correctness and robustness.

-   **Unit Tests**: `pytest` was used to test the business logic of the `auth-server` and `mock-nms` services in isolation. This includes testing database operations and helper functions.
-   **Integration Tests**: A suite of integration tests, also written with `pytest`, tests the entire system as a whole. These tests run against a live, containerized environment, making real HTTP requests to the API Gateway and verifying the end-to-end flows.
-   **Load Tests**: A `locustfile.py` was created to simulate user traffic and measure the performance of the system under load.

## 5. Conclusion and Future Work

This project successfully demonstrates the implementation of a secure API Gateway for an NMS NBI. By centralizing security concerns and leveraging a modern, containerized architecture, the solution provides a scalable and maintainable pattern for exposing APIs securely.

### 5.1. Future Work

-   **Implement Authorization with Scopes**: Enhance the Auth Server to issue tokens with specific scopes (e.g., `read:alarms`, `write:devices`) and enforce these scopes in the backend services.
-   **Distributed Tracing**: Integrate a distributed tracing solution like Jaeger or Zipkin to trace requests as they travel through the microservices.
-   **Enhanced Audit Logging**: Implement a more robust audit logging mechanism, where Kong logs to a dedicated, high-throughput logging service (e.g., Fluentd) which then writes to a secure database.
-   **Automated Key Rotation**: Implement a process for automatically rotating the JWT signing keys.
