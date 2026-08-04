# Service Template Specification

Standard layout for new backend microservices or AI services:

```
service-name/
├── src/
│   ├── api/             # Controllers, routes, and request/response DTOs
│   ├── core/            # Domain models and business logic rules
│   ├── infrastructure/  # DB contexts, HTTP clients, third-party integrations
│   └── main.cs / main.py# Application bootstrap & dependency injection
├── tests/               # Unit and integration test suites
├── Dockerfile           # Multi-stage production container build
├── README.md            # Service documentation
└── service-config.yml   # Service runtime configuration
```
