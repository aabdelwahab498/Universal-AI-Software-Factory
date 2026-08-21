namespace InventoryBackend.Application.DTOs;

public record CreateUserDto(string Email, string Password, string FirstName, string LastName, string Role = "User");

public record UpdateUserDto(string FirstName, string LastName);

public record AssignRoleDto(string UserId, string RoleName);

public record UserResponseDto(
    string Id,
    string Email,
    string FirstName,
    string LastName,
    List<string> Roles,
    bool IsActive,
    DateTime CreatedAt
);
