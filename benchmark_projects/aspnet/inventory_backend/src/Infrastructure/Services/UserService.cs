using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Enums;

using InventoryBackend.Infrastructure.Identity;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Infrastructure.Services;

public class UserService : IUserService
{
    private readonly UserManager<ApplicationUser> _userManager;
    private readonly RoleManager<ApplicationRole> _roleManager;
    private readonly IAuditLogService _auditLogService;

    public UserService(
        UserManager<ApplicationUser> userManager,
        RoleManager<ApplicationRole> roleManager,
        IAuditLogService auditLogService)
    {
        _userManager = userManager;
        _roleManager = roleManager;
        _auditLogService = auditLogService;
    }

    public async Task<IReadOnlyList<UserResponseDto>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        var users = await _userManager.Users.ToListAsync(cancellationToken);
        var userDtos = new List<UserResponseDto>();

        foreach (var user in users)
        {
            var roles = await _userManager.GetRolesAsync(user);
            userDtos.Add(new UserResponseDto(
                user.Id,
                user.Email!,
                user.FirstName,
                user.LastName,
                roles.ToList(),
                user.IsActive,
                user.CreatedAt
            ));
        }

        return userDtos;
    }

    public async Task<UserResponseDto> GetByIdAsync(string id, CancellationToken cancellationToken = default)
    {
        var user = await _userManager.FindByIdAsync(id);
        if (user == null)
        {
            throw new NotFoundException("User", id);
        }

        var roles = await _userManager.GetRolesAsync(user);
        return new UserResponseDto(
            user.Id,
            user.Email!,
            user.FirstName,
            user.LastName,
            roles.ToList(),
            user.IsActive,
            user.CreatedAt
        );
    }

    public async Task<UserResponseDto> CreateAsync(CreateUserDto request, CancellationToken cancellationToken = default)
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

        if (!await _roleManager.RoleExistsAsync(request.Role))
        {
            await _roleManager.CreateAsync(new ApplicationRole { Name = request.Role, Description = $"{request.Role} Role" });
        }

        await _userManager.AddToRoleAsync(user, request.Role);
        var roles = new List<string> { request.Role };

        await _auditLogService.LogAsync("User", user.Id, AuditAction.Create, $"User {user.Email} created.", cancellationToken: cancellationToken);

        return new UserResponseDto(user.Id, user.Email!, user.FirstName, user.LastName, roles, user.IsActive, user.CreatedAt);
    }

    public async Task<UserResponseDto> UpdateAsync(string id, UpdateUserDto request, CancellationToken cancellationToken = default)
    {
        var user = await _userManager.FindByIdAsync(id);
        if (user == null)
        {
            throw new NotFoundException("User", id);
        }

        user.FirstName = request.FirstName;
        user.LastName = request.LastName;

        await _userManager.UpdateAsync(user);
        var roles = await _userManager.GetRolesAsync(user);

        await _auditLogService.LogAsync("User", user.Id, AuditAction.Update, $"User {user.Email} updated.", cancellationToken: cancellationToken);

        return new UserResponseDto(user.Id, user.Email!, user.FirstName, user.LastName, roles.ToList(), user.IsActive, user.CreatedAt);
    }

    public async Task DeleteAsync(string id, CancellationToken cancellationToken = default)
    {
        var user = await _userManager.FindByIdAsync(id);
        if (user == null)
        {
            throw new NotFoundException("User", id);
        }

        user.IsActive = false;
        await _userManager.UpdateAsync(user);

        await _auditLogService.LogAsync("User", user.Id, AuditAction.Delete, $"User {user.Email} deactivated.", cancellationToken: cancellationToken);
    }

    public async Task AssignRoleAsync(AssignRoleDto request, CancellationToken cancellationToken = default)
    {
        var user = await _userManager.FindByIdAsync(request.UserId);
        if (user == null)
        {
            throw new NotFoundException("User", request.UserId);
        }

        if (!await _roleManager.RoleExistsAsync(request.RoleName))
        {
            throw new NotFoundException("Role", request.RoleName);
        }

        if (!await _userManager.IsInRoleAsync(user, request.RoleName))
        {
            await _userManager.AddToRoleAsync(user, request.RoleName);
            await _auditLogService.LogAsync("User", user.Id, AuditAction.Update, $"Assigned role {request.RoleName} to {user.Email}.", cancellationToken: cancellationToken);
        }
    }
}
