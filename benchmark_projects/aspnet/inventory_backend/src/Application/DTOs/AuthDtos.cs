namespace InventoryBackend.Application.DTOs;

public record LoginRequestDto(string Email, string Password);

public record RegisterRequestDto(string Email, string Password, string FirstName, string LastName, string Role = "User");

public record RefreshTokenRequestDto(string AccessToken, string RefreshToken);

public record RevokeTokenRequestDto(string RefreshToken);

public record TokenResponseDto(
    string AccessToken,
    string RefreshToken,
    DateTime ExpiresAt,
    UserDto User
);

public record UserDto(
    string Id,
    string Email,
    string FirstName,
    string LastName,
    List<string> Roles
);
