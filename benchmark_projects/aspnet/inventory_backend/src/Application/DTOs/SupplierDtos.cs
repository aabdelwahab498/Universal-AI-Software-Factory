namespace InventoryBackend.Application.DTOs;

public record SupplierDto(
    Guid Id,
    string Name,
    string ContactPerson,
    string Email,
    string Phone,
    string Address,
    DateTime CreatedAt
);

public record CreateSupplierDto(
    string Name,
    string ContactPerson,
    string Email,
    string Phone,
    string Address
);

public record UpdateSupplierDto(
    string Name,
    string ContactPerson,
    string Email,
    string Phone,
    string Address
);
