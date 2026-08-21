# Inventory Management System Backend

Production-grade ASP.NET Core 9 Clean Architecture RESTful Backend API.

## Technology Stack
- **Framework**: ASP.NET Core 9
- **Database**: PostgreSQL / Entity Framework Core
- **Security**: ASP.NET Identity + JWT Access Tokens & Refresh Tokens
- **Authorization**: Role-Based Access Control (RBAC) - Admin, Manager, User
- **Documentation**: Swagger / OpenAPI 3.0
- **Testing**: xUnit, Moq, FluentAssertions, WebApplicationFactory
- **Containerization**: Docker & Docker Compose

## Modules Included
1. **Authentication**: Login, Registration, JWT generation, Refresh token rotation, Token revocation.
2. **Users**: User CRUD operations, status management, role assignment.
3. **Roles**: RBAC role definition and management.
4. **Categories**: Product category hierarchy.
5. **Suppliers**: Supplier directory and contact tracking.
6. **Products**: Product catalog with SKU, price, reorder thresholds.
7. **Inventory**: Real-time stock levels, stock movement history (IN/OUT/ADJUSTMENT), low-stock alerts.
8. **Purchase Orders**: Order placement to suppliers, status updates, receiving inventory into stock.
9. **Sales Orders**: Customer orders, stock reservation, fulfillment, stock reduction.
10. **Audit Logs**: Immutable audit log of all domain actions and system changes.

## Running Locally

```bash
dotnet restore
dotnet build InventoryBackend.slnx
dotnet test InventoryBackend.slnx
```

To run the API server:
```bash
cd src/Api
dotnet run
```

Access Swagger UI at `http://localhost:5000/swagger` or `http://localhost:5292/swagger`.

## Running with Docker Compose

```bash
docker compose up --build
```
