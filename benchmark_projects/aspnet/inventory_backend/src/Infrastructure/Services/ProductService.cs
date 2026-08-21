using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Enums;
using InventoryBackend.Domain.Interfaces;
using InventoryBackend.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Infrastructure.Services;

public class ProductService : IProductService
{
    private readonly IUnitOfWork _unitOfWork;
    private readonly ApplicationDbContext _dbContext;
    private readonly IAuditLogService _auditLogService;

    public ProductService(IUnitOfWork unitOfWork, ApplicationDbContext dbContext, IAuditLogService auditLogService)
    {
        _unitOfWork = unitOfWork;
        _dbContext = dbContext;
        _auditLogService = auditLogService;
    }

    public async Task<IReadOnlyList<ProductDto>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        var products = await _dbContext.Products
            .Include(p => p.Category)
            .Include(p => p.Supplier)
            .Include(p => p.InventoryItem)
            .AsNoTracking()
            .ToListAsync(cancellationToken);

        return products.Select(p => new ProductDto(
            p.Id,
            p.SKU,
            p.Name,
            p.Description,
            p.UnitPrice,
            p.ReorderLevel,
            p.CategoryId,
            p.Category?.Name ?? "N/A",
            p.SupplierId,
            p.Supplier?.Name ?? "N/A",
            p.InventoryItem?.QuantityOnHand ?? 0,
            p.CreatedAt
        )).ToList();
    }

    public async Task<ProductDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var product = await _dbContext.Products
            .Include(p => p.Category)
            .Include(p => p.Supplier)
            .Include(p => p.InventoryItem)
            .AsNoTracking()
            .FirstOrDefaultAsync(p => p.Id == id, cancellationToken);

        if (product == null)
        {
            throw new NotFoundException("Product", id);
        }

        return new ProductDto(
            product.Id,
            product.SKU,
            product.Name,
            product.Description,
            product.UnitPrice,
            product.ReorderLevel,
            product.CategoryId,
            product.Category?.Name ?? "N/A",
            product.SupplierId,
            product.Supplier?.Name ?? "N/A",
            product.InventoryItem?.QuantityOnHand ?? 0,
            product.CreatedAt
        );
    }

    public async Task<ProductDto> CreateAsync(CreateProductDto request, CancellationToken cancellationToken = default)
    {
        var productRepo = _unitOfWork.Repository<Product>();
        var skuExists = await productRepo.ExistsAsync(p => p.SKU == request.SKU, cancellationToken);
        if (skuExists)
        {
            throw new ConflictException($"Product with SKU '{request.SKU}' already exists.");
        }

        var category = await _unitOfWork.Repository<Category>().GetByIdAsync(request.CategoryId, cancellationToken);
        if (category == null) throw new NotFoundException("Category", request.CategoryId);

        var supplier = await _unitOfWork.Repository<Supplier>().GetByIdAsync(request.SupplierId, cancellationToken);
        if (supplier == null) throw new NotFoundException("Supplier", request.SupplierId);

        var product = new Product
        {
            SKU = request.SKU,
            Name = request.Name,
            Description = request.Description,
            UnitPrice = request.UnitPrice,
            ReorderLevel = request.ReorderLevel,
            CategoryId = request.CategoryId,
            SupplierId = request.SupplierId
        };

        await productRepo.AddAsync(product, cancellationToken);

        var inventoryItem = new InventoryItem
        {
            ProductId = product.Id,
            QuantityOnHand = request.InitialQuantityOnHand,
            QuantityReserved = 0,
            Location = request.Location
        };
        await _unitOfWork.Repository<InventoryItem>().AddAsync(inventoryItem, cancellationToken);

        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("Product", product.Id.ToString(), AuditAction.Create, $"Product '{product.Name}' (SKU: {product.SKU}) created.", cancellationToken: cancellationToken);

        return new ProductDto(
            product.Id,
            product.SKU,
            product.Name,
            product.Description,
            product.UnitPrice,
            product.ReorderLevel,
            product.CategoryId,
            category.Name,
            product.SupplierId,
            supplier.Name,
            inventoryItem.QuantityOnHand,
            product.CreatedAt
        );
    }

    public async Task<ProductDto> UpdateAsync(Guid id, UpdateProductDto request, CancellationToken cancellationToken = default)
    {
        var product = await _dbContext.Products
            .Include(p => p.Category)
            .Include(p => p.Supplier)
            .Include(p => p.InventoryItem)
            .FirstOrDefaultAsync(p => p.Id == id, cancellationToken);

        if (product == null)
        {
            throw new NotFoundException("Product", id);
        }

        var category = await _unitOfWork.Repository<Category>().GetByIdAsync(request.CategoryId, cancellationToken);
        if (category == null) throw new NotFoundException("Category", request.CategoryId);

        var supplier = await _unitOfWork.Repository<Supplier>().GetByIdAsync(request.SupplierId, cancellationToken);
        if (supplier == null) throw new NotFoundException("Supplier", request.SupplierId);

        product.Name = request.Name;
        product.Description = request.Description;
        product.UnitPrice = request.UnitPrice;
        product.ReorderLevel = request.ReorderLevel;
        product.CategoryId = request.CategoryId;
        product.SupplierId = request.SupplierId;
        product.UpdatedAt = DateTime.UtcNow;

        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("Product", product.Id.ToString(), AuditAction.Update, $"Product '{product.Name}' updated.", cancellationToken: cancellationToken);

        return new ProductDto(
            product.Id,
            product.SKU,
            product.Name,
            product.Description,
            product.UnitPrice,
            product.ReorderLevel,
            product.CategoryId,
            category.Name,
            product.SupplierId,
            supplier.Name,
            product.InventoryItem?.QuantityOnHand ?? 0,
            product.CreatedAt
        );
    }

    public async Task DeleteAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var product = await _unitOfWork.Repository<Product>().GetByIdAsync(id, cancellationToken);
        if (product == null)
        {
            throw new NotFoundException("Product", id);
        }

        await _unitOfWork.Repository<Product>().DeleteAsync(product, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("Product", id.ToString(), AuditAction.Delete, $"Product '{product.Name}' deleted.", cancellationToken: cancellationToken);
    }
}
