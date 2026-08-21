using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace InventoryBackend.Api.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
[Authorize(Roles = "Admin")]
public class AuditLogsController : ControllerBase
{
    private readonly IAuditLogService _auditLogService;

    public AuditLogsController(IAuditLogService auditLogService)
    {
        _auditLogService = auditLogService;
    }

    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<AuditLogDto>>> GetAll(CancellationToken cancellationToken)
    {
        var logs = await _auditLogService.GetAllAsync(cancellationToken);
        return Ok(logs);
    }

    [HttpGet("{entityName}/{entityId}")]
    public async Task<ActionResult<IReadOnlyList<AuditLogDto>>> GetByEntity(string entityName, string entityId, CancellationToken cancellationToken)
    {
        var logs = await _auditLogService.GetByEntityAsync(entityName, entityId, cancellationToken);
        return Ok(logs);
    }
}
