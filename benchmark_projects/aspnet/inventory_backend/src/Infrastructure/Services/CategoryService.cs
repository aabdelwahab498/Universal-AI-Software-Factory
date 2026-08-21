using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Enums;
using InventoryBackend.Domain.Interfaces;

namespace InventoryBackend.Infrastructure.Services;

public class CategoryService : ICategoryService
{
    private readonly IUnitOfWork _unitOfWork;
    private readonly IAuditLogService _auditLogService;

    public CategoryService(IUnitOfWork unitOfWork, IAuditLogService auditLogService)
    {
        _unitOfWork = unitOfWork;
        _auditLogService = auditLogService;
    }

    public async Task<IReadOnlyList<CategoryDto>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        var repository = _unitOfWork.Repository<Category>();
        var categories = await repository.GetAllAsync(cancellationToken);
        return categories.Select(c => new CategoryDto(c.Id, c.Name, c.Description, c.CreatedAt)).ToList();
    }

    public async Task<CategoryDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var repository = _unitOfWork.Repository<Category>();
        var category = await repository.GetByIdAsync(id, cancellationToken);
        if (category == null)
        {
            throw new NotFoundException("Category", id);
        }

        return new CategoryDto(category.Id, category.Name, category.Description, category.CreatedAt);
    }

    public async Task<CategoryDto> CreateAsync(CreateCategoryDto request, CancellationToken cancellationToken = default)
    {
        var repository = _unitOfWork.Repository<Category>();
        var exists = await repository.ExistsAsync(c => c.Name == request.Name, cancellationToken);
        if (exists)
        {
            throw new ConflictException($"Category with name '{request.Name}' already exists.");
        }

        var category = new Category
        {
            Name = request.Name,
            Description = request.Description
        };

        await repository.AddAsync(category, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("Category", category.Id.ToString(), AuditAction.Create, $"Category '{category.Name}' created.", cancellationToken: cancellationToken);

        return new CategoryDto(category.Id, category.Name, category.Description, category.CreatedAt);
    }

    public async Task<CategoryDto> UpdateAsync(Guid id, UpdateCategoryDto request, CancellationToken cancellationToken = default)
    {
        var repository = _unitOfWork.Repository<Category>();
        var category = await repository.GetByIdAsync(id, cancellationToken);
        if (category == null)
        {
            throw new NotFoundException("Category", id);
        }

        category.Name = request.Name;
        category.Description = request.Description;
        category.UpdatedAt = DateTime.UtcNow;

        await repository.UpdateAsync(category, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("Category", category.Id.ToString(), AuditAction.Update, $"Category '{category.Name}' updated.", cancellationToken: cancellationToken);

        return new CategoryDto(category.Id, category.Name, category.Description, category.CreatedAt);
    }

    public async Task DeleteAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var repository = _unitOfWork.Repository<Category>();
        var category = await repository.GetByIdAsync(id, cancellationToken);
        if (category == null)
        {
            throw new NotFoundException("Category", id);
        }

        await repository.DeleteAsync(category, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("Category", id.ToString(), AuditAction.Delete, $"Category '{category.Name}' deleted.", cancellationToken: cancellationToken);
    }
}
