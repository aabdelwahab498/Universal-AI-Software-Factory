using InventoryBackend.Domain.Enums;

namespace InventoryBackend.Application.DTOs;

public record PurchaseOrderDto(
    Guid Id,
    string OrderNumber,
    Guid SupplierId,
    string SupplierName,
    OrderStatus Status,
    DateTime OrderDate,
    DateTime? ExpectedDeliveryDate,
    decimal TotalAmount,
    List<PurchaseOrderItemDto> Items
);

public record PurchaseOrderItemDto(
    Guid Id,
    Guid ProductId,
    string ProductName,
    string ProductSKU,
    int QuantityOrdered,
    int QuantityReceived,
    decimal UnitPrice,
    decimal TotalPrice
);

public record CreatePurchaseOrderDto(
    Guid SupplierId,
    DateTime? ExpectedDeliveryDate,
    List<CreatePurchaseOrderItemDto> Items
);

public record CreatePurchaseOrderItemDto(
    Guid ProductId,
    int QuantityOrdered,
    decimal UnitPrice
);

public record UpdatePurchaseOrderStatusDto(
    OrderStatus Status
);
