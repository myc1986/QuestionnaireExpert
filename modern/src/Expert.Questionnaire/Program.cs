using Expert.Sdk;
using System.Net;

var builder = WebApplication.CreateBuilder(args);
if (!builder.Environment.IsDevelopment())
    throw new InvalidOperationException("This unauthenticated local demonstration is not authorized for production.");
builder.WebHost.ConfigureKestrel(options =>
{
    options.ListenLocalhost(5081);
    options.Limits.MaxRequestBodySize = 32768;
});
builder.Services.AddHttpClient<ExpertClient>(client =>
{
    client.BaseAddress = new Uri("http://127.0.0.1:5080/");
    client.Timeout = TimeSpan.FromSeconds(10);
});
builder.Services.AddProblemDetails();
var app = builder.Build();
app.UseExceptionHandler();
app.Use(async (context, next) =>
{
    context.Response.Headers.ContentSecurityPolicy = "default-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'";
    context.Response.Headers.XContentTypeOptions = "nosniff";
    // Local demo only. Disallow cross-origin requests that carry a browser origin.
    var origin = context.Request.Headers.Origin.ToString();
    if (origin.Length > 0 && origin != "http://127.0.0.1:5081" && origin != "http://localhost:5081")
    {
        context.Response.StatusCode = 403;
        return;
    }
    await next();
});
app.UseDefaultFiles();
app.UseStaticFiles();

app.MapGet("/health/live", () => Results.Ok(new { status = "live" }));
app.MapGet("/questionnaire", async (ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => Results.Ok(await client.ListAsync(cancellationToken: ct))));
app.MapPost("/questionnaire", async (CreateQuestion request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => Results.Ok(await client.AskAsync(request.Text, ct))));
app.MapPost("/questionnaire/{id:guid}/answer", async (Guid id, AddAnswer request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { await client.AnswerAsync(id, request.Text, ct); return Results.NoContent(); }));
app.MapGet("/questionnaire/{id:guid}/review", async (Guid id, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { var candidate = await client.GetReviewCandidateAsync(id, ct); return candidate is null ? Results.NotFound() : Results.Ok(candidate); }));
app.MapPost("/questionnaire/{id:guid}/review", async (Guid id, ReviewDecision request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { await client.ReviewAsync(id, request.Revision, request.Approve, ct); return Results.NoContent(); }));
app.Run();

static async Task<IResult> Proxy(Func<Task<IResult>> work)
{
    try { return await work(); }
    catch (HttpRequestException ex) when (ex.StatusCode is HttpStatusCode.BadRequest or HttpStatusCode.NotFound or HttpStatusCode.Conflict)
    { return Results.StatusCode((int)ex.StatusCode!.Value); }
    catch (HttpRequestException) { return Results.StatusCode(502); }
    catch (TaskCanceledException) { return Results.StatusCode(504); }
}
