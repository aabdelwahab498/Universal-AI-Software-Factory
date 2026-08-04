var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();

var app = builder.Build();
app.MapGet("/healthz", () => Results.Ok(new { status = "healthy", service = "Backend Factory Demo API" }));
app.Run();
