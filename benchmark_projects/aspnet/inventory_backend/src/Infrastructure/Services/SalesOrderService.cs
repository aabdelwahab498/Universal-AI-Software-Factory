using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Enums;
using InventoryBackend.Domain.Interfaces;
using InventoryBackend.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Infrastructure.Services;

public class SalesOrderService : ISalesOrderService
{
    private readonly ApplicationDbContext _dbContext;
    private readonly IUnitOfWork _unitOfWork;
    private readonly IInventoryService _inventoryService;
    private readonly IAuditLogService _auditLogService;

    public SalesOrderService(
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

    public async Task<IReadOnlyList<SalesOrderDto>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        var orders = await _dbContext.SalesOrders
            .Include(s => s.Items)
                .ThenInclude(i => i.Product)
            .AsNoTracking()
            .ToListAsync(cancellationToken);

        return orders.Select(MapToDto).ToList();
    }

    public async Task<SalesOrderDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var order = await _dbContext.SalesOrders
            .Include(s => s.Items)
                .ThenInclude(i => i.Product)
            .AsNoTracking()
            .FirstOrDefaultAsync(s => s.Id == id, cancellationToken);

        if (order == null)
        {
            throw new NotFoundException("SalesOrder", id);
        }

        return MapToDto(order);
    }

    public async Task<SalesOrderDto> CreateAsync(CreateSalesOrderDto request, CancellationToken cancellationToken = default)
    {
        var orderNumber = $"SO-{DateTime.UtcNow:yyyyMMdd}-{Guid.NewGuid().ToString()[..6].ToUpper()}";
        decimal totalAmount = 0;

        var items = new List<SalesOrderItem>();
        foreach (var itemDto in request.Items)
        {
            var product = await _unitOfWork.Repository<Product>().GetByIdAsync(itemDto.ProductId, cancellationToken);
            if (product == null) throw new NotFoundException("Product", itemDto.ProductId);

            var inventoryItem = await _dbContext.InventoryItems.FirstOrDefaultAsync(i => i.ProductId == itemDto.ProductId, cancellationToken);
            if (inventoryItem == null || inventoryItem.QuantityAvailable < itemDto.Quantity)
            {
                throw new ValidationException("Quantity", $"Insufficient available stock for product '{product.Name}'. Available: {inventoryItem?.QuantityAvailable ?? 0}, Requested: {itemDto.Quantity}");
            }

            var item = new SalesOrderItem
            {
                ProductId = itemDto.ProductId,
                Quantity = itemDto.Quantity,
                UnitPrice = itemDto.UnitPrice
            };
            items.Add(item);
            totalAmount += item.TotalPrice;

            // Reserve stock
            inventoryItem.QuantityReserved += itemDto.Quantity;
        }

        var order = new SalesOrder
        {
            OrderNumber = orderNumber,
            CustomerName = request.CustomerName,
            CustomerEmail = request.CustomerEmail,
            Status = OrderStatus.Pending,
            OrderDate = DateTime.UtcNow,
            TotalAmount = totalAmount,
            Items = items
        };

        await _unitOfWork.Repository<SalesOrder>().AddAsync(order, cancellationToken);
        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("SalesOrder", order.Id.ToString(), AuditAction.Create, $"Sales Order {order.OrderNumber} created for {order.CustomerName}.", cancellationToken: cancellationToken);

        return await GetByIdAsync(order.Id, cancellationToken);
    }

    public async Task<SalesOrderDto> UpdateStatusAsync(Guid id, OrderStatus status, CancellationToken cancellationToken = default)
    {
        var order = await _dbContext.SalesOrders.FirstOrDefaultAsync(s => s.Id == id, cancellationToken);
        if (order == null) throw new NotFoundException("SalesOrder", id);

        order.Status = status;
        order.UpdatedAt = DateTime.UtcNow;

        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("SalesOrder", order.Id.ToString(), AuditAction.StatusChange, $"Sales Order {order.OrderNumber} status changed to {status}.", cancellationToken: cancellationToken);

        return await GetByIdAsync(order.Id, cancellationToken);
    }

    public async Task<SalesOrderDto> FulfillOrderAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var order = await _dbContext.SalesOrders
            .Include(s => s.Items)
            .FirstOrDefaultAsync(s => s.Id == id, cancellationToken);

        if (order == null) throw new NotFoundException("SalesOrder", id);

        if (order.Status == OrderStatus.Fulfilled)
        {
            throw new ConflictException("Sales Order has already been fulfilled.");
        }

        foreach (var item in order.Items)
        {
            var inventoryItem = await _dbContext.InventoryItems.FirstOrDefaultAsync(i => i.ProductId == item.ProductId, cancellationToken);
            if (inventoryItem != null)
            {
                // Release reserved stock and record stock out movement
                inventoryItem.QuantityReserved -= item.Quantity;
                if (inventoryItem.QuantityReserved < 0) inventoryItem.QuantityReserved = 0;

                await _inventoryService.RecordMovementAsync(new StockMovementDto(
                    inventoryItem.Id,
                    TransactionType.StockOut,
                    item.Quantity,
                    $"Fulfilled Sales Order {order.OrderNumber}",
                    order.OrderNumber
                ), cancellationToken);
            }
        }

        order.Status = OrderStatus.Fulfilled;
        order.UpdatedAt = DateTime.UtcNow;

        await _unitOfWork.SaveChangesAsync(cancellationToken);

        await _auditLogService.LogAsync("SalesOrder", order.Id.ToString(), AuditAction.StatusChange, $"Sales Order {order.OrderNumber} fulfilled.", cancellationToken: cancellationToken);

        return await GetByIdAsync(order.Id, cancellationToken);
    }

    private static SalesOrderDto MapToDto(SalesOrder order)
    {
        return new SalesOrderDto(
            order.Id,
            order.OrderNumber,
            order.CustomerName,
            order.CustomerEmail,
            order.Status,
            order.OrderDate,
            order.TotalAmount,
            order.Items.Select(i => new SalesOrderItemDto(
                i.Id,
                i.ProductId,
                i.Product?.Name ?? "N/A",
                i.Product?.SKU ?? "N/A",
                i.Quantity,
                i.UnitPrice,
                i.TotalPrice
            )).ToList()
        );
    }
}
