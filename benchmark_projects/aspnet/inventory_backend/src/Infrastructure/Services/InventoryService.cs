using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Enums;
using InventoryBackend.Domain.Interfaces;
using InventoryBackend.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Infrastructure.Services;

public class InventoryService : IInventoryService
{
    private readonly ApplicationDbContext _dbContext;
    private readonly IUnitOfWork _unitOfWork;
    private readonly IAuditLogService _auditLogService;

    public InventoryService(ApplicationDbContext dbContext, IUnitOfWork unitOfWork, IAuditLogService auditLogService)
    {
        _dbContext = dbContext;
        _unitOfWork = unitOfWork;
        _auditLogService = auditLogService;
    }

    public async Task<IReadOnlyList<InventoryItemDto>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        var items = await _dbContext.InventoryItems
            .Include(i => i.Product)
            .AsNoTracking()
            .ToListAsync(cancellationToken);

        return items.Select(MapToDto).ToList();
    }

    public async Task<InventoryItemDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var item = await _dbContext.InventoryItems
            .Include(i => i.Product)
            .AsNoTracking()
            .FirstOrDefaultAsync(i => i.Id == id, cancellationToken);

        if (item == null)
        {
            throw new NotFoundException("InventoryItem", id);
        }

        return MapToDto(item);
    }

    public async Task<InventoryItemDto> GetByProductIdAsync(Guid productId, CancellationToken cancellationToken = default)
    {
        var item = await _dbContext.InventoryItems
            .Include(i => i.Product)
            .AsNoTracking()
            .FirstOrDefaultAsync(i => i.ProductId == productId, cancellationToken);

        if (item == null)
        {
            throw new NotFoundException("InventoryItem for product", productId);
        }

        return MapToDto(item);
    }

    public async Task<IReadOnlyList<InventoryItemDto>> GetLowStockItemsAsync(CancellationToken cancellationToken = default)
    {
        var items = await _dbContext.InventoryItems
            .Include(i => i.Product)
            .AsNoTracking()
            .ToListAsync(cancellationToken);

        return items.Where(i => i.IsLowStock).Select(MapToDto).ToList();
    }

    public async Task<InventoryItemDto> RecordMovementAsync(StockMovementDto request, CancellationToken cancellationToken = default)
    {
        var item = await _dbContext.InventoryItems
            .Include(i => i.Product)
            .FirstOrDefaultAsync(i => i.Id == request.InventoryItemId, cancellationToken);

        if (item == null)
        {
            throw new NotFoundException("InventoryItem", request.InventoryItemId);
        }

        int previousQty = item.QuantityOnHand;
        int newQty = previousQty;

        if (request.Type == TransactionType.StockIn)
        {
            newQty += request.Quantity;
        }
        else if (request.Type == TransactionType.StockOut)
        {
            if (item.QuantityAvailable < request.Quantity)
            {
                throw new ValidationException("Quantity", $"Insufficient available stock. Available: {item.QuantityAvailable}, Requested: {request.Quantity}");
            }
            newQty -= request.Quantity;
        }

        item.QuantityOnHand = newQty;
        item.UpdatedAt = DateTime.UtcNow;

        var transaction = new InventoryTransaction
        {
            InventoryItemId = item.Id,
            Type = request.Type,
            Quantity = request.Quantity,
            PreviousQuantityOnHand = previousQty,
            NewQuantityOnHand = newQty,
            Reason = request.Reason,
            ReferenceNumber = request.ReferenceNumber
        };

        await _unitOfWork.Repository<InventoryTransaction>().AddAsync(transaction, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("InventoryItem", item.Id.ToString(), AuditAction.Update, $"Stock movement recorded: {request.Type} {request.Quantity} units.", cancellationToken: cancellationToken);

        return MapToDto(item);
    }

    public async Task<InventoryItemDto> AdjustStockAsync(StockAdjustmentDto request, CancellationToken cancellationToken = default)
    {
        var item = await _dbContext.InventoryItems
            .Include(i => i.Product)
            .FirstOrDefaultAsync(i => i.Id == request.InventoryItemId, cancellationToken);

        if (item == null)
        {
            throw new NotFoundException("InventoryItem", request.InventoryItemId);
        }

        int previousQty = item.QuantityOnHand;
        item.QuantityOnHand = request.NewQuantityOnHand;
        item.UpdatedAt = DateTime.UtcNow;

        var transaction = new InventoryTransaction
        {
            InventoryItemId = item.Id,
            Type = TransactionType.Adjustment,
            Quantity = Math.Abs(request.NewQuantityOnHand - previousQty),
            PreviousQuantityOnHand = previousQty,
            NewQuantityOnHand = request.NewQuantityOnHand,
            Reason = request.Reason,
            ReferenceNumber = $"ADJ-{Guid.NewGuid().ToString()[..8].ToUpper()}"
        };

        await _unitOfWork.Repository<InventoryTransaction>().AddAsync(transaction, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("InventoryItem", item.Id.ToString(), AuditAction.Update, $"Stock adjusted from {previousQty} to {request.NewQuantityOnHand}.", cancellationToken: cancellationToken);

        return MapToDto(item);
    }

    public async Task<IReadOnlyList<InventoryTransactionDto>> GetTransactionsByInventoryItemIdAsync(Guid inventoryItemId, CancellationToken cancellationToken = default)
    {
        var transactions = await _dbContext.InventoryTransactions
            .Where(t => t.InventoryItemId == inventoryItemId)
            .OrderByDescending(t => t.CreatedAt)
            .AsNoTracking()
            .ToListAsync(cancellationToken);

        return transactions.Select(t => new InventoryTransactionDto(
            t.Id,
            t.InventoryItemId,
            t.Type,
            t.Quantity,
            t.PreviousQuantityOnHand,
            t.NewQuantityOnHand,
            t.Reason,
            t.ReferenceNumber,
            t.CreatedAt,
            t.CreatedBy
        )).ToList();
    }

    private static InventoryItemDto MapToDto(InventoryItem item)
    {
        return new InventoryItemDto(
            item.Id,
            item.ProductId,
            item.Product?.SKU ?? "N/A",
            item.Product?.Name ?? "N/A",
            item.QuantityOnHand,
            item.QuantityReserved,
            item.QuantityAvailable,
            item.Product?.ReorderLevel ?? 0,
            item.IsLowStock,
            item.Location,
            item.CreatedAt
        );
    }
}
