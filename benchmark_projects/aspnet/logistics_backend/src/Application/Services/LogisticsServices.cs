using LogisticsBackend.Domain.Entities;

namespace LogisticsBackend.Application.Services;

public interface ILogisticsService
{
    Task<IReadOnlyList<Shipment>> GetShipmentsAsync();
    Task<Shipment> CreateShipmentAsync(Shipment shipment);
}

public class LogisticsService : ILogisticsService
{
    private static readonly List<Shipment> _shipments = new()
    {
        new Shipment { TrackingNumber = "TRK-1001", Origin = "Chicago", Destination = "New York" }
    };

    public Task<IReadOnlyList<Shipment>> GetShipmentsAsync() => Task.FromResult<IReadOnlyList<Shipment>>(_shipments);

    public Task<Shipment> CreateShipmentAsync(Shipment shipment)
    {
        _shipments.Add(shipment);
        return Task.FromResult(shipment);
    }
}
