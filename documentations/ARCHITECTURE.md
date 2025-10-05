# Architecture Overview

Edu-markaz is a modular platform with the following main components:

- **edumanage_backend**: Handles education center, teacher, student, and group management
- **edumarkaz_backend**: Manages users, courses, notifications, and parent/student relationships
- **eduquiz_backend**: Provides quiz and assessment functionality
- **bot**: Integrates with Telegram for notifications and user interaction
- **shared**: Contains shared models, utilities, and services
- **infra**: Example infrastructure configs (e.g., nginx)

## Interactions
- All backends communicate via REST/GraphQL APIs
- The bot interacts with users and backends via HTTP
- Shared code is reused across services for consistency

## Deployment
- All services are containerized and orchestrated via Docker Compose
- Environment variables are used for configuration (see `.env.example` files)

## Security
- No secrets or credentials are included in this public version
- All sensitive logic and infrastructure details are omitted
