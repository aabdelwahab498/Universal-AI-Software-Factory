using InventoryBackend.Domain.Common;
using InventoryBackend.Domain.Enums;

namespace InventoryBackend.Domain.Entities;

public class InventoryTransaction : BaseEntity
{
    public Guid InventoryItemId { get; set; }
    public InventoryItem? InventoryItem { get; set; }

    public TransactionType Type { get; set; }
    public int Quantity { get; set; }
    public int PreviousQuantityOnHand { get; set; }
    public int NewQuantityOnHand { get; set; }
    public string Reason { get; set; } = string.Empty;
    public string ReferenceNumber { get; set; } = string.Empty;
}
