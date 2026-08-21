using CrmBackend.Application.Services;
using CrmBackend.Domain.Entities;
using Microsoft.AspNetCore.Mvc;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddSingleton<ICrmService, CrmService>();

var app = builder.Build();
app.UseSwagger();
app.UseSwaggerUI();

app.MapGet("/health", () => Results.Ok(new { status = "Healthy", service = "CRM System API" }));
app.MapGet("/api/v1/leads", async (ICrmService service) => await service.GetLeadsAsync());
app.MapPost("/api/v1/leads", async (ICrmService service, [FromBody] Lead lead) => 
{
    var created = await service.CreateLeadAsync(lead);
    return Results.Created($"/api/v1/leads/{created.Id}", created);
});

app.Run();
public partial class Program { }
