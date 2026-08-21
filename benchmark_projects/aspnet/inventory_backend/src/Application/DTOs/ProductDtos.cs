namespace InventoryBackend.Application.DTOs;

public record ProductDto(
    Guid Id,
    string SKU,
    string Name,
    string? Description,
    decimal UnitPrice,
    int ReorderLevel,
    Guid CategoryId,
    string CategoryName,
    Guid SupplierId,
    string SupplierName,
    int QuantityOnHand,
    DateTime CreatedAt
);

public record CreateProductDto(
    string SKU,
    string Name,
    string? Description,
    decimal UnitPrice,
    int ReorderLevel,
    Guid CategoryId,
    Guid SupplierId,
    int InitialQuantityOnHand = 0,
    string Location = "Main Warehouse"
);

public record UpdateProductDto(
    string Name,
    string? Description,
    decimal UnitPrice,
    int ReorderLevel,
    Guid CategoryId,
    Guid SupplierId
);
