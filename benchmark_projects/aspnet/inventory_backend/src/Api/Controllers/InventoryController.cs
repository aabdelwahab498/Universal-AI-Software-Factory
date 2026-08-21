using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace InventoryBackend.Api.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
[Authorize]
public class InventoryController : ControllerBase
{
    private readonly IInventoryService _inventoryService;

    public InventoryController(IInventoryService inventoryService)
    {
        _inventoryService = inventoryService;
    }

    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<InventoryItemDto>>> GetAll(CancellationToken cancellationToken)
    {
        var items = await _inventoryService.GetAllAsync(cancellationToken);
        return Ok(items);
    }

    [HttpGet("{id:guid}")]
    public async Task<ActionResult<InventoryItemDto>> GetById(Guid id, CancellationToken cancellationToken)
    {
        var item = await _inventoryService.GetByIdAsync(id, cancellationToken);
        return Ok(item);
    }

    [HttpGet("product/{productId:guid}")]
    public async Task<ActionResult<InventoryItemDto>> GetByProductId(Guid productId, CancellationToken cancellationToken)
    {
        var item = await _inventoryService.GetByProductIdAsync(productId, cancellationToken);
        return Ok(item);
    }

    [HttpGet("low-stock")]
    public async Task<ActionResult<IReadOnlyList<InventoryItemDto>>> GetLowStock(CancellationToken cancellationToken)
    {
        var items = await _inventoryService.GetLowStockItemsAsync(cancellationToken);
        return Ok(items);
    }

    [HttpPost("movement")]
    [Authorize(Roles = "Admin,Manager")]
    public async Task<ActionResult<InventoryItemDto>> RecordMovement([FromBody] StockMovementDto request, CancellationToken cancellationToken)
    {
        var item = await _inventoryService.RecordMovementAsync(request, cancellationToken);
        return Ok(item);
    }

    [HttpPost("adjust")]
    [Authorize(Roles = "Admin,Manager")]
    public async Task<ActionResult<InventoryItemDto>> AdjustStock([FromBody] StockAdjustmentDto request, CancellationToken cancellationToken)
    {
        var item = await _inventoryService.AdjustStockAsync(request, cancellationToken);
        return Ok(item);
    }

    [HttpGet("{inventoryItemId:guid}/transactions")]
    public async Task<ActionResult<IReadOnlyList<InventoryTransactionDto>>> GetTransactions(Guid inventoryItemId, CancellationToken cancellationToken)
    {
        var transactions = await _inventoryService.GetTransactionsByInventoryItemIdAsync(inventoryItemId, cancellationToken);
        return Ok(transactions);
    }
}
