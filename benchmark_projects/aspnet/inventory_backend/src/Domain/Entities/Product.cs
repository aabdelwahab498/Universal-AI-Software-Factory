using InventoryBackend.Domain.Common;

namespace InventoryBackend.Domain.Entities;

public class Product : BaseEntity
{
    public string SKU { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string? Description { get; set; }
    public decimal UnitPrice { get; set; }
    public int ReorderLevel { get; set; }

    public Guid CategoryId { get; set; }
    public Category? Category { get; set; }

    public Guid SupplierId { get; set; }
    public Supplier? Supplier { get; set; }

    public InventoryItem? InventoryItem { get; set; }
}
