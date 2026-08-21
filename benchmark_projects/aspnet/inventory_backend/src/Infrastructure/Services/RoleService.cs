using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Infrastructure.Identity;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Infrastructure.Services;

public class RoleService : IRoleService
{
    private readonly RoleManager<ApplicationRole> _roleManager;

    public RoleService(RoleManager<ApplicationRole> roleManager)
    {
        _roleManager = roleManager;
    }

    public async Task<IReadOnlyList<RoleDto>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        var roles = await _roleManager.Roles.ToListAsync(cancellationToken);
        return roles.Select(r => new RoleDto(r.Id, r.Name!, r.Description)).ToList();
    }

    public async Task<RoleDto> GetByIdAsync(string id, CancellationToken cancellationToken = default)
    {
        var role = await _roleManager.FindByIdAsync(id);
        if (role == null)
        {
            throw new NotFoundException("Role", id);
        }

        return new RoleDto(role.Id, role.Name!, role.Description);
    }

    public async Task<RoleDto> CreateAsync(CreateRoleDto request, CancellationToken cancellationToken = default)
    {
        if (await _roleManager.RoleExistsAsync(request.Name))
        {
            throw new ConflictException($"Role '{request.Name}' already exists.");
        }

        var role = new ApplicationRole
        {
            Name = request.Name,
            Description = request.Description
        };

        var result = await _roleManager.CreateAsync(role);
        if (!result.Succeeded)
        {
            var errors = result.Errors.Select(e => e.Description).ToArray();
            throw new ValidationException(new Dictionary<string, string[]> { { "Role", errors } });
        }

        return new RoleDto(role.Id, role.Name, role.Description);
    }
}
