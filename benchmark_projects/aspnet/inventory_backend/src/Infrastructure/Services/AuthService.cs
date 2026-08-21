using System.Security.Claims;
using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Enums;
using InventoryBackend.Domain.Interfaces;
using InventoryBackend.Infrastructure.Identity;
using InventoryBackend.Infrastructure.Security;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Infrastructure.Services;

public class AuthService : IAuthService
{
    private readonly UserManager<ApplicationUser> _userManager;
    private readonly RoleManager<ApplicationRole> _roleManager;
    private readonly IJwtTokenGenerator _jwtTokenGenerator;
    private readonly IUnitOfWork _unitOfWork;
    private readonly ICurrentUserService _currentUserService;
    private readonly IAuditLogService _auditLogService;

    public AuthService(
        UserManager<ApplicationUser> userManager,
        RoleManager<ApplicationRole> roleManager,
        IJwtTokenGenerator jwtTokenGenerator,
        IUnitOfWork unitOfWork,
        ICurrentUserService currentUserService,
        IAuditLogService auditLogService)
    {
        _userManager = userManager;
        _roleManager = roleManager;
        _jwtTokenGenerator = jwtTokenGenerator;
        _unitOfWork = unitOfWork;
        _currentUserService = currentUserService;
        _auditLogService = auditLogService;
    }

    public async Task<TokenResponseDto> LoginAsync(LoginRequestDto request, CancellationToken cancellationToken = default)
    {
        var user = await _userManager.FindByEmailAsync(request.Email);
        if (user == null || !user.IsActive)
        {
            throw new UnauthorizedException("Invalid credentials or inactive user account.");
        }

        var isPasswordValid = await _userManager.CheckPasswordAsync(user, request.Password);
        if (!isPasswordValid)
        {
            throw new UnauthorizedException("Invalid credentials.");
        }

        var roles = await _userManager.GetRolesAsync(user);
        var (accessToken, expiresAt) = _jwtTokenGenerator.GenerateAccessToken(user, roles);
        var refreshTokenValue = _jwtTokenGenerator.GenerateRefreshToken();

        var refreshToken = new RefreshToken
        {
            UserId = user.Id,
            Token = refreshTokenValue,
            ExpiresAt = DateTime.UtcNow.AddDays(7)
        };

        var refreshTokenRepo = _unitOfWork.Repository<RefreshToken>();
        await refreshTokenRepo.AddAsync(refreshToken, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("User", user.Id, AuditAction.Login, $"User {user.Email} logged in.", cancellationToken: cancellationToken);

        var userDto = new UserDto(user.Id, user.Email!, user.FirstName, user.LastName, roles.ToList());
        return new TokenResponseDto(accessToken, refreshTokenValue, expiresAt, userDto);
    }

    public async Task<TokenResponseDto> RegisterAsync(RegisterRequestDto request, CancellationToken cancellationToken = default)
    {
        var existingUser = await _userManager.FindByEmailAsync(request.Email);
        if (existingUser != null)
        {
            throw new ConflictException("User with this email already exists.");
        }

        var user = new ApplicationUser
        {
            UserName = request.Email,
            Email = request.Email,
            FirstName = request.FirstName,
            LastName = request.LastName,
            IsActive = true,
            CreatedAt = DateTime.UtcNow
        };

        var result = await _userManager.CreateAsync(user, request.Password);
        if (!result.Succeeded)
        {
            var errors = result.Errors.Select(e => e.Description).ToArray();
            throw new ValidationException(new Dictionary<string, string[]> { { "Password", errors } });
        }

        // Ensure role exists
        if (!await _roleManager.RoleExistsAsync(request.Role))
        {
            await _roleManager.CreateAsync(new ApplicationRole { Name = request.Role, Description = $"{request.Role} Role" });
        }

        await _userManager.AddToRoleAsync(user, request.Role);
        var roles = new List<string> { request.Role };

        var (accessToken, expiresAt) = _jwtTokenGenerator.GenerateAccessToken(user, roles);
        var refreshTokenValue = _jwtTokenGenerator.GenerateRefreshToken();

        var refreshToken = new RefreshToken
        {
            UserId = user.Id,
            Token = refreshTokenValue,
            ExpiresAt = DateTime.UtcNow.AddDays(7)
        };

        var refreshTokenRepo = _unitOfWork.Repository<RefreshToken>();
        await refreshTokenRepo.AddAsync(refreshToken, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("User", user.Id, AuditAction.Create, $"User {user.Email} registered with role {request.Role}.", cancellationToken: cancellationToken);

        var userDto = new UserDto(user.Id, user.Email!, user.FirstName, user.LastName, roles);
        return new TokenResponseDto(accessToken, refreshTokenValue, expiresAt, userDto);
    }

    public async Task<TokenResponseDto> RefreshTokenAsync(RefreshTokenRequestDto request, CancellationToken cancellationToken = default)
    {
        var principal = _jwtTokenGenerator.GetPrincipalFromExpiredToken(request.AccessToken);
        if (principal == null)
        {
            throw new UnauthorizedException("Invalid access token.");
        }

        var userId = principal.FindFirstValue(ClaimTypes.NameIdentifier);
        if (string.IsNullOrEmpty(userId))
        {
            throw new UnauthorizedException("Invalid token claims.");
        }

        var user = await _userManager.FindByIdAsync(userId);
        if (user == null || !user.IsActive)
        {
            throw new UnauthorizedException("User not found or inactive.");
        }

        var refreshTokenRepo = _unitOfWork.Repository<RefreshToken>();
        var tokens = await refreshTokenRepo.FindAsync(t => t.Token == request.RefreshToken && t.UserId == userId, cancellationToken);
        var storedToken = tokens.FirstOrDefault();

        if (storedToken == null || !storedToken.IsActive)
        {
            throw new UnauthorizedException("Invalid or expired refresh token.");
        }

        // Revoke current refresh token
        storedToken.IsRevoked = true;
        storedToken.RevokedAt = DateTime.UtcNow;

        var newRefreshTokenValue = _jwtTokenGenerator.GenerateRefreshToken();
        storedToken.ReplacedByToken = newRefreshTokenValue;
        await refreshTokenRepo.UpdateAsync(storedToken, cancellationToken);

        var newRefreshToken = new RefreshToken
        {
            UserId = user.Id,
            Token = newRefreshTokenValue,
            ExpiresAt = DateTime.UtcNow.AddDays(7)
        };

        await refreshTokenRepo.AddAsync(newRefreshToken, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        var roles = await _userManager.GetRolesAsync(user);
        var (accessToken, expiresAt) = _jwtTokenGenerator.GenerateAccessToken(user, roles);

        var userDto = new UserDto(user.Id, user.Email!, user.FirstName, user.LastName, roles.ToList());
        return new TokenResponseDto(accessToken, newRefreshTokenValue, expiresAt, userDto);
    }

    public async Task RevokeTokenAsync(RevokeTokenRequestDto request, CancellationToken cancellationToken = default)
    {
        var refreshTokenRepo = _unitOfWork.Repository<RefreshToken>();
        var tokens = await refreshTokenRepo.FindAsync(t => t.Token == request.RefreshToken, cancellationToken);
        var storedToken = tokens.FirstOrDefault();

        if (storedToken == null)
        {
            throw new NotFoundException("Refresh token not found.");
        }

        storedToken.IsRevoked = true;
        storedToken.RevokedAt = DateTime.UtcNow;
        await refreshTokenRepo.UpdateAsync(storedToken, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);
    }

    public async Task<UserDto> GetCurrentUserAsync(CancellationToken cancellationToken = default)
    {
        var userId = _currentUserService.UserId;
        if (string.IsNullOrEmpty(userId))
        {
            throw new UnauthorizedException("User is not authenticated.");
        }

        var user = await _userManager.FindByIdAsync(userId);
        if (user == null)
        {
            throw new NotFoundException("User", userId);
        }

        var roles = await _userManager.GetRolesAsync(user);
        return new UserDto(user.Id, user.Email!, user.FirstName, user.LastName, roles.ToList());
    }
}
