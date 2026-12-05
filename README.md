## StrataTrade

A backend-focused stock trading platform built with Python.
StrataTrade is a simulated stock trading platform designed to explore the backend engineering behind financial systems, including authentication, wallet management, order execution, market data streaming and distributed services.

## Architecture

StrataTrade is being developed using a service-oriented architecture, with independently managed services and databases.

![StrataTrade Architecture](docs/stratatrade-architecture.png)

| Service | Responsibility |
| :--- | :--- |
| **User Service** | Registration, authentication and identity |
| **Account Service** | Wallets, transactions and financial ledger |
| **Trading Service** | Buy/sell orders and trade execution |
| **Market Data Service** | External market data, Redis caching and real-time updates |
| **Portfolio Service** | Holdings and portfolio management |
| **Payment Service** | Payment integration and payment processing |

## Technology Stack

Python

FastAPI

PostgreSQL

SQLAlchemy

Alembic

Redis

Docker

HTTPX

JWT Authentication

WebSockets — under development

## Current Features

User registration and authentication. 

JWT-based authentication.

Independent service databases.

Wallet creation and balance management.

Deposit and withdrawal operations.

Transaction history and financial ledger.

Database transactions and row-level locking.

Buy and sell order creation.

Partial trade execution simulation.

Alpaca market data integration.

Redis-based quote caching with TTL.

## Upcoming Features

WebSocket-based real-time market updates.

JWT revocation using Redis.

Asynchronous database operations.

Order idempotency and reservation management.

Payment integration.

Portfolio management.

AI-assisted market insights.

## Project Goals

The project focuses on learning and implementing:

Financial transaction consistency.

Distributed service communication.

Asynchronous Python programming.

Concurrency and race-condition prevention.

Real-time data delivery.

Backend security and authentication.

Note: StrataTrade is a learning and simulation project, not a live brokerage or investment platform.
