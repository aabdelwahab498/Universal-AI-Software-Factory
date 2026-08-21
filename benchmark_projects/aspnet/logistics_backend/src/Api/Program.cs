using LogisticsBackend.Application.Services;
using LogisticsBackend.Domain.Entities;
using Microsoft.AspNetCore.Mvc;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddSingleton<ILogisticsService, LogisticsService>();

var app = builder.Build();
app.UseSwagger();
app.UseSwaggerUI();

app.MapGet("/health", () => Results.Ok(new { status = "Healthy", service = "Logistics & Fleet Management API" }));
app.MapGet("/api/v1/shipments", async (ILogisticsService service) => await service.GetShipmentsAsync());
app.MapPost("/api/v1/shipments", async (ILogisticsService service, [FromBody] Shipment shipment) => 
{
    var created = await service.CreateShipmentAsync(shipment);
    return Results.Created($"/api/v1/shipments/{created.Id}", created);
});

app.Run();
public partial class Program { }
