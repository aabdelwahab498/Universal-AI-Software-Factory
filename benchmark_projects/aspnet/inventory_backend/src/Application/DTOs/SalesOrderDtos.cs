using InventoryBackend.Domain.Enums;

namespace InventoryBackend.Application.DTOs;

public record SalesOrderDto(
    Guid Id,
    string OrderNumber,
    string CustomerName,
    string CustomerEmail,
    OrderStatus Status,
    DateTime OrderDate,
    decimal TotalAmount,
    List<SalesOrderItemDto> Items
);

public record SalesOrderItemDto(
    Guid Id,
    Guid ProductId,
    string ProductName,
    string ProductSKU,
    int Quantity,
    decimal UnitPrice,
    decimal TotalPrice
);

public record CreateSalesOrderDto(
    string CustomerName,
    string CustomerEmail,
    List<CreateSalesOrderItemDto> Items
);

public record CreateSalesOrderItemDto(
    Guid ProductId,
    int Quantity,
    decimal UnitPrice
);

public record UpdateSalesOrderStatusDto(
    OrderStatus Status
);
