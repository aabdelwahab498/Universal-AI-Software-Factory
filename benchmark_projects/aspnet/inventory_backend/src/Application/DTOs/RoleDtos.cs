namespace InventoryBackend.Application.DTOs;

public record RoleDto(string Id, string Name, string Description);

public record CreateRoleDto(string Name, string Description);
