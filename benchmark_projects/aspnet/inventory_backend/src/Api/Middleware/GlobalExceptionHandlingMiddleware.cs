using System.Net;
using System.Text.Json;
using InventoryBackend.Application.Exceptions;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Logging;

namespace InventoryBackend.Api.Middleware;

public class GlobalExceptionHandlingMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<GlobalExceptionHandlingMiddleware> _logger;

    public GlobalExceptionHandlingMiddleware(RequestDelegate next, ILogger<GlobalExceptionHandlingMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        try
        {
            await _next(context);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "An unhandled exception occurred: {Message}", ex.Message);
            await HandleExceptionAsync(context, ex);
        }
    }

    private static Task HandleExceptionAsync(HttpContext context, Exception exception)
    {
        context.Response.ContentType = "application/json";

        var statusCode = HttpStatusCode.InternalServerError;
        object response;

        switch (exception)
        {
            case NotFoundException notFoundEx:
                statusCode = HttpStatusCode.NotFound;
                response = new { title = "Not Found", status = (int)statusCode, detail = notFoundEx.Message };
                break;

            case ValidationException valEx:
                statusCode = HttpStatusCode.BadRequest;
                response = new { title = "Validation Failure", status = (int)statusCode, errors = valEx.Errors };
                break;

            case UnauthorizedException unauthEx:
                statusCode = HttpStatusCode.Unauthorized;
                response = new { title = "Unauthorized", status = (int)statusCode, detail = unauthEx.Message };
                break;

            case ConflictException conflictEx:
                statusCode = HttpStatusCode.Conflict;
                response = new { title = "Conflict", status = (int)statusCode, detail = conflictEx.Message };
                break;

            default:
                statusCode = HttpStatusCode.InternalServerError;
                response = new { title = "Server Error", status = (int)statusCode, detail = "An internal server error occurred." };
                break;
        }

        context.Response.StatusCode = (int)statusCode;
        return context.Response.WriteAsync(JsonSerializer.Serialize(response));
    }
}
