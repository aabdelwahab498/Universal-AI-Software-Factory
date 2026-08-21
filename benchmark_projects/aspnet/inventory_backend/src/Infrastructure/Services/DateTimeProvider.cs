using InventoryBackend.Domain.Interfaces;

namespace InventoryBackend.Infrastructure.Services;

public class DateTimeProvider : IDateTimeProvider
{
    public DateTime UtcNow => DateTime.UtcNow;
}
