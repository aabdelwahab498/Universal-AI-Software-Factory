using CrmBackend.Application.Services;
using CrmBackend.Domain.Entities;
using FluentAssertions;
using Xunit;

namespace CrmBackend.UnitTests;

public class CrmTests
{
    private readonly CrmService _service = new();

    [Fact]
    public async Task GetLeadsAsync_ReturnsInitialLeads()
    {
        var leads = await _service.GetLeadsAsync();
        leads.Should().NotBeEmpty();
    }

    [Fact]
    public async Task CreateLeadAsync_AddsLead()
    {
        var lead = new Lead { Name = "Tech Corp", Company = "Tech Inc", Email = "lead@tech.com", Phone = "+1-555-1234" };
        var created = await _service.CreateLeadAsync(lead);
        created.Should().NotBeNull();
        created.Name.Should().Be("Tech Corp");
    }
}
