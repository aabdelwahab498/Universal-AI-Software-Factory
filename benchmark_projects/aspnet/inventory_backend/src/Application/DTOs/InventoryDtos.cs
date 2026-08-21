using InventoryBackend.Domain.Enums;

namespace InventoryBackend.Application.DTOs;

public record InventoryItemDto(
    Guid Id,
    Guid ProductId,
    string ProductSKU,
    string ProductName,
    int QuantityOnHand,
    int QuantityReserved,
    int QuantityAvailable,
    int ReorderLevel,
    bool IsLowStock,
    string Location,
    DateTime CreatedAt
);

public record StockMovementDto(
    Guid InventoryItemId,
    TransactionType Type,
    int Quantity,
    string Reason,
    string ReferenceNumber
);

public record StockAdjustmentDto(
    Guid InventoryItemId,
    int NewQuantityOnHand,
    string Reason
);

public record InventoryTransactionDto(
    Guid Id,
    Guid InventoryItemId,
    TransactionType Type,
    int Quantity,
    int PreviousQuantityOnHand,
    int NewQuantityOnHand,
    string Reason,
    string ReferenceNumber,
    DateTime CreatedAt,
    string? CreatedBy
);
