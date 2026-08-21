using LogisticsBackend.Application.Services;
using LogisticsBackend.Domain.Entities;
using FluentAssertions;
using Xunit;

namespace LogisticsBackend.UnitTests;

public class LogisticsTests
{
    private readonly LogisticsService _service = new();

    [Fact]
    public async Task GetShipmentsAsync_ReturnsShipments()
    {
        var list = await _service.GetShipmentsAsync();
        list.Should().NotBeEmpty();
    }

    [Fact]
    public async Task CreateShipmentAsync_AddsShipment()
    {
        var shipment = new Shipment { TrackingNumber = "TRK-2002", Origin = "Seattle", Destination = "LA" };
        var created = await _service.CreateShipmentAsync(shipment);
        created.Should().NotBeNull();
        created.TrackingNumber.Should().Be("TRK-2002");
    }
}
