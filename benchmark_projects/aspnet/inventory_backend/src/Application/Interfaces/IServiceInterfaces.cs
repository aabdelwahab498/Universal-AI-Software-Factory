using InventoryBackend.Application.DTOs;
using InventoryBackend.Domain.Enums;

namespace InventoryBackend.Application.Interfaces;

public interface IAuthService
{
    Task<TokenResponseDto> LoginAsync(LoginRequestDto request, CancellationToken cancellationToken = default);
    Task<TokenResponseDto> RegisterAsync(RegisterRequestDto request, CancellationToken cancellationToken = default);
    Task<TokenResponseDto> RefreshTokenAsync(RefreshTokenRequestDto request, CancellationToken cancellationToken = default);
    Task RevokeTokenAsync(RevokeTokenRequestDto request, CancellationToken cancellationToken = default);
    Task<UserDto> GetCurrentUserAsync(CancellationToken cancellationToken = default);
}

public interface IUserService
{
    Task<IReadOnlyList<UserResponseDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<UserResponseDto> GetByIdAsync(string id, CancellationToken cancellationToken = default);
    Task<UserResponseDto> CreateAsync(CreateUserDto request, CancellationToken cancellationToken = default);
    Task<UserResponseDto> UpdateAsync(string id, UpdateUserDto request, CancellationToken cancellationToken = default);
    Task DeleteAsync(string id, CancellationToken cancellationToken = default);
    Task AssignRoleAsync(AssignRoleDto request, CancellationToken cancellationToken = default);
}

public interface IRoleService
{
    Task<IReadOnlyList<RoleDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<RoleDto> GetByIdAsync(string id, CancellationToken cancellationToken = default);
    Task<RoleDto> CreateAsync(CreateRoleDto request, CancellationToken cancellationToken = default);
}

public interface ICategoryService
{
    Task<IReadOnlyList<CategoryDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<CategoryDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<CategoryDto> CreateAsync(CreateCategoryDto request, CancellationToken cancellationToken = default);
    Task<CategoryDto> UpdateAsync(Guid id, UpdateCategoryDto request, CancellationToken cancellationToken = default);
    Task DeleteAsync(Guid id, CancellationToken cancellationToken = default);
}

public interface ISupplierService
{
    Task<IReadOnlyList<SupplierDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<SupplierDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<SupplierDto> CreateAsync(CreateSupplierDto request, CancellationToken cancellationToken = default);
    Task<SupplierDto> UpdateAsync(Guid id, UpdateSupplierDto request, CancellationToken cancellationToken = default);
    Task DeleteAsync(Guid id, CancellationToken cancellationToken = default);
}

public interface IProductService
{
    Task<IReadOnlyList<ProductDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<ProductDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<ProductDto> CreateAsync(CreateProductDto request, CancellationToken cancellationToken = default);
    Task<ProductDto> UpdateAsync(Guid id, UpdateProductDto request, CancellationToken cancellationToken = default);
    Task DeleteAsync(Guid id, CancellationToken cancellationToken = default);
}

public interface IInventoryService
{
    Task<IReadOnlyList<InventoryItemDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<InventoryItemDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<InventoryItemDto> GetByProductIdAsync(Guid productId, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<InventoryItemDto>> GetLowStockItemsAsync(CancellationToken cancellationToken = default);
    Task<InventoryItemDto> RecordMovementAsync(StockMovementDto request, CancellationToken cancellationToken = default);
    Task<InventoryItemDto> AdjustStockAsync(StockAdjustmentDto request, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<InventoryTransactionDto>> GetTransactionsByInventoryItemIdAsync(Guid inventoryItemId, CancellationToken cancellationToken = default);
}

public interface IPurchaseOrderService
{
    Task<IReadOnlyList<PurchaseOrderDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<PurchaseOrderDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<PurchaseOrderDto> CreateAsync(CreatePurchaseOrderDto request, CancellationToken cancellationToken = default);
    Task<PurchaseOrderDto> UpdateStatusAsync(Guid id, OrderStatus status, CancellationToken cancellationToken = default);
    Task<PurchaseOrderDto> ReceiveOrderAsync(Guid id, CancellationToken cancellationToken = default);
}

public interface ISalesOrderService
{
    Task<IReadOnlyList<SalesOrderDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<SalesOrderDto> GetByIdAsync(Guid id, CancellationToken cancellationToken = default);
    Task<SalesOrderDto> CreateAsync(CreateSalesOrderDto request, CancellationToken cancellationToken = default);
    Task<SalesOrderDto> UpdateStatusAsync(Guid id, OrderStatus status, CancellationToken cancellationToken = default);
    Task<SalesOrderDto> FulfillOrderAsync(Guid id, CancellationToken cancellationToken = default);
}

public interface IAuditLogService
{
    Task<IReadOnlyList<AuditLogDto>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<IReadOnlyList<AuditLogDto>> GetByEntityAsync(string entityName, string entityId, CancellationToken cancellationToken = default);
    Task LogAsync(string entityName, string entityId, AuditAction action, string details, string? ipAddress = null, CancellationToken cancellationToken = default);
}
