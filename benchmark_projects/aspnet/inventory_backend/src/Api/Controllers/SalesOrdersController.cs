using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Enums;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace InventoryBackend.Api.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
[Authorize]
public class SalesOrdersController : ControllerBase
{
    private readonly ISalesOrderService _salesOrderService;

    public SalesOrdersController(ISalesOrderService salesOrderService)
    {
        _salesOrderService = salesOrderService;
    }

    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<SalesOrderDto>>> GetAll(CancellationToken cancellationToken)
    {
        var orders = await _salesOrderService.GetAllAsync(cancellationToken);
        return Ok(orders);
    }

    [HttpGet("{id:guid}")]
    public async Task<ActionResult<SalesOrderDto>> GetById(Guid id, CancellationToken cancellationToken)
    {
        var order = await _salesOrderService.GetByIdAsync(id, cancellationToken);
        return Ok(order);
    }

    [HttpPost]
    [Authorize(Roles = "Admin,Manager,User")]
    public async Task<ActionResult<SalesOrderDto>> Create([FromBody] CreateSalesOrderDto request, CancellationToken cancellationToken)
    {
        var order = await _salesOrderService.CreateAsync(request, cancellationToken);
        return CreatedAtAction(nameof(GetById), new { id = order.Id }, order);
    }

    [HttpPatch("{id:guid}/status")]
    [Authorize(Roles = "Admin,Manager")]
    public async Task<ActionResult<SalesOrderDto>> UpdateStatus(Guid id, [FromBody] UpdateSalesOrderStatusDto request, CancellationToken cancellationToken)
    {
        var order = await _salesOrderService.UpdateStatusAsync(id, request.Status, cancellationToken);
        return Ok(order);
    }

    [HttpPost("{id:guid}/fulfill")]
    [Authorize(Roles = "Admin,Manager")]
    public async Task<ActionResult<SalesOrderDto>> Fulfill(Guid id, CancellationToken cancellationToken)
    {
        var order = await _salesOrderService.FulfillOrderAsync(id, cancellationToken);
        return Ok(order);
    }
}
