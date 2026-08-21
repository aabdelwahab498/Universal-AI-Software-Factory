using InventoryBackend.Domain.Enums;

namespace InventoryBackend.Application.DTOs;

public record AuditLogDto(
    Guid Id,
    string EntityName,
    string EntityId,
    AuditAction Action,
    string UserId,
    string UserName,
    string Details,
    string? IpAddress,
    DateTime CreatedAt
);
