using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Enums;
using InventoryBackend.Domain.Interfaces;
using InventoryBackend.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Infrastructure.Services;

public class PurchaseOrderService : IPurchaseOrderService
{
    private readonly ApplicationDbContext _dbContext;
    private readonly IUnitOfWork _unitOfWork;
    private readonly IInventoryService _inventoryService;
    private readonly IAuditLogService _auditLogService;

    public PurchaseOrderService(
        ApplicationDbContext dbContext,
        IUnitOfWork unitOfWork,
        IInventoryService inventoryService,
        IAuditLogService auditLogService)
    {
        _dbContext = dbContext;
        _unitOfWork = unitOfWork;
        _inventoryService = inventoryService;
        _auditLogService = auditLogService;
    }

    public async Task<IReadOnlyList<PurchaseOrderDto>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        var orders = await _dbContext.PurchaseOrders
            .Include(p => p.Supplier)
            .Include(p => p.Items)
                .ThenInclude(i => i.Product)
            .AsNoTracking()
            .ToListAsync(cancellationToken);

        return orders.Select(MapToDto).ToList();
    }

    public async Task<PurchaseOrderDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var order = await _dbContext.PurchaseOrders
            .Include(p => p.Supplier)
            .Include(p => p.Items)
                .ThenInclude(i => i.Product)
            .AsNoTracking()
            .FirstOrDefaultAsync(p => p.Id == id, cancellationToken);

        if (order == null)
        {
            throw new NotFoundException("PurchaseOrder", id);
        }

        return MapToDto(order);
    }

    public async Task<PurchaseOrderDto> CreateAsync(CreatePurchaseOrderDto request, CancellationToken cancellationToken = default)
    {
        var supplier = await _unitOfWork.Repository<Supplier>().GetByIdAsync(request.SupplierId, cancellationToken);
        if (supplier == null) throw new NotFoundException("Supplier", request.SupplierId);

        var orderNumber = $"PO-{DateTime.UtcNow:yyyyMMdd}-{Guid.NewGuid().ToString()[..6].ToUpper()}";
        decimal totalAmount = 0;

        var items = new List<PurchaseOrderItem>();
        foreach (var itemDto in request.Items)
        {
            var product = await _unitOfWork.Repository<Product>().GetByIdAsync(itemDto.ProductId, cancellationToken);
            if (product == null) throw new NotFoundException("Product", itemDto.ProductId);

            var item = new PurchaseOrderItem
            {
                ProductId = itemDto.ProductId,
                QuantityOrdered = itemDto.QuantityOrdered,
                QuantityReceived = 0,
                UnitPrice = itemDto.UnitPrice
            };
            items.Add(item);
            totalAmount += item.TotalPrice;
        }

        var order = new PurchaseOrder
        {
            OrderNumber = orderNumber,
            SupplierId = request.SupplierId,
            Status = OrderStatus.Pending,
            OrderDate = DateTime.UtcNow,
            ExpectedDeliveryDate = request.ExpectedDeliveryDate,
            TotalAmount = totalAmount,
            Items = items
        };

        await _unitOfWork.Repository<PurchaseOrder>().AddAsync(order, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("PurchaseOrder", order.Id.ToString(), AuditAction.Create, $"Purchase Order {order.OrderNumber} created.", cancellationToken: cancellationToken);

        return await GetByIdAsync(order.Id, cancellationToken);
    }

    public async Task<PurchaseOrderDto> UpdateStatusAsync(Guid id, OrderStatus status, CancellationToken cancellationToken = default)
    {
        var order = await _dbContext.PurchaseOrders.FirstOrDefaultAsync(p => p.Id == id, cancellationToken);
        if (order == null) throw new NotFoundException("PurchaseOrder", id);

        order.Status = status;
        order.UpdatedAt = DateTime.UtcNow;

        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("PurchaseOrder", order.Id.ToString(), AuditAction.StatusChange, $"Purchase Order {order.OrderNumber} status changed to {status}.", cancellationToken: cancellationToken);

        return await GetByIdAsync(order.Id, cancellationToken);
    }

    public async Task<PurchaseOrderDto> ReceiveOrderAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var order = await _dbContext.PurchaseOrders
            .Include(p => p.Items)
            .FirstOrDefaultAsync(p => p.Id == id, cancellationToken);

        if (order == null) throw new NotFoundException("PurchaseOrder", id);

        if (order.Status == OrderStatus.Received)
        {
            throw new ConflictException("Purchase Order has already been received.");
        }

        foreach (var item in order.Items)
        {
            item.QuantityReceived = item.QuantityOrdered;

            var inventoryItem = await _dbContext.InventoryItems.FirstOrDefaultAsync(i => i.ProductId == item.ProductId, cancellationToken);
            if (inventoryItem != null)
            {
                await _inventoryService.RecordMovementAsync(new StockMovementDto(
                    inventoryItem.Id,
                    TransactionType.StockIn,
                    item.QuantityOrdered,
                    $"Received Purchase Order {order.OrderNumber}",
                    order.OrderNumber
                ), cancellationToken);
            }
        }

        order.Status = OrderStatus.Received;
        order.UpdatedAt = DateTime.UtcNow;

        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("PurchaseOrder", order.Id.ToString(), AuditAction.StatusChange, $"Purchase Order {order.OrderNumber} fully received into stock.", cancellationToken: cancellationToken);

        return await GetByIdAsync(order.Id, cancellationToken);
    }

    private static PurchaseOrderDto MapToDto(PurchaseOrder order)
    {
        return new PurchaseOrderDto(
            order.Id,
            order.OrderNumber,
            order.SupplierId,
            order.Supplier?.Name ?? "N/A",
            order.Status,
            order.OrderDate,
            order.ExpectedDeliveryDate,
            order.TotalAmount,
            order.Items.Select(i => new PurchaseOrderItemDto(
                i.Id,
                i.ProductId,
                i.Product?.Name ?? "N/A",
                i.Product?.SKU ?? "N/A",
                i.QuantityOrdered,
                i.QuantityReceived,
                i.UnitPrice,
                i.TotalPrice
            )).ToList()
        );
    }
}
