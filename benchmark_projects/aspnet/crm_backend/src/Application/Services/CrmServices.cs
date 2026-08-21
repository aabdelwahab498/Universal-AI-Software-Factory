using CrmBackend.Domain.Entities;

namespace CrmBackend.Application.Services;

public interface ICrmService
{
    Task<IReadOnlyList<Lead>> GetLeadsAsync();
    Task<Lead> CreateLeadAsync(Lead lead);
}

public class CrmService : ICrmService
{
    private static readonly List<Lead> _leads = new()
    {
        new Lead { Name = "Acme Corp", Company = "Acme Inc", Email = "contact@acme.com", Phone = "+1-555-9999" }
    };

    public Task<IReadOnlyList<Lead>> GetLeadsAsync() => Task.FromResult<IReadOnlyList<Lead>>(_leads);

    public Task<Lead> CreateLeadAsync(Lead lead)
    {
        _leads.Add(lead);
        return Task.FromResult(lead);
    }
}
