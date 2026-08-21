using InventoryBackend.Domain.Common;

namespace InventoryBackend.Domain.Entities;

public class InventoryItem : BaseEntity
{
    public Guid ProductId { get; set; }
    public Product? Product { get; set; }

    public int QuantityOnHand { get; set; }
    public int QuantityReserved { get; set; }
    public string Location { get; set; } = "Main Warehouse";

    public int QuantityAvailable => QuantityOnHand - QuantityReserved;
    public bool IsLowStock => QuantityAvailable <= (Product?.ReorderLevel ?? 0);

    public ICollection<InventoryTransaction> Transactions { get; set; } = new List<InventoryTransaction>();
}
