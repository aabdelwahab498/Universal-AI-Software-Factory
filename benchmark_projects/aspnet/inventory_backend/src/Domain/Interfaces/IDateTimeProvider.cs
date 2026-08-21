namespace InventoryBackend.Domain.Interfaces;

public interface IDateTimeProvider
{
    DateTime UtcNow { get; }
}
