using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Enums;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace InventoryBackend.Api.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
[Authorize]
public class PurchaseOrdersController : ControllerBase
{
    private readonly IPurchaseOrderService _purchaseOrderService;

    public PurchaseOrdersController(IPurchaseOrderService purchaseOrderService)
    {
        _purchaseOrderService = purchaseOrderService;
    }

    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<PurchaseOrderDto>>> GetAll(CancellationToken cancellationToken)
    {
        var orders = await _purchaseOrderService.GetAllAsync(cancellationToken);
        return Ok(orders);
    }

    [HttpGet("{id:guid}")]
    public async Task<ActionResult<PurchaseOrderDto>> GetById(Guid id, CancellationToken cancellationToken)
    {
        var order = await _purchaseOrderService.GetByIdAsync(id, cancellationToken);
        return Ok(order);
    }

    [HttpPost]
    [Authorize(Roles = "Admin,Manager")]
    public async Task<ActionResult<PurchaseOrderDto>> Create([FromBody] CreatePurchaseOrderDto request, CancellationToken cancellationToken)
    {
        var order = await _purchaseOrderService.CreateAsync(request, cancellationToken);
        return CreatedAtAction(nameof(GetById), new { id = order.Id }, order);
    }

    [HttpPatch("{id:guid}/status")]
    [Authorize(Roles = "Admin,Manager")]
    public async Task<ActionResult<PurchaseOrderDto>> UpdateStatus(Guid id, [FromBody] UpdatePurchaseOrderStatusDto request, CancellationToken cancellationToken)
    {
        var order = await _purchaseOrderService.UpdateStatusAsync(id, request.Status, cancellationToken);
        return Ok(order);
    }

    [HttpPost("{id:guid}/receive")]
    [Authorize(Roles = "Admin,Manager")]
    public async Task<ActionResult<PurchaseOrderDto>> Receive(Guid id, CancellationToken cancellationToken)
    {
        var order = await _purchaseOrderService.ReceiveOrderAsync(id, cancellationToken);
        return Ok(order);
    }
}
