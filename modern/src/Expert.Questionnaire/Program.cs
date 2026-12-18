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
    client.Timeout = TimeSpan.FromSeconds(15);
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
app.MapPost("/questionnaire", async (AskQuestion request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => Results.Ok(await client.AskAsync(request.Text, ct, request.Locale))));
app.MapPost("/questionnaire/{id:guid}/answer", async (Guid id, AddAnswer request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { await client.AnswerAsync(id, request.Text, ct); return Results.NoContent(); }));
app.MapGet("/questionnaire/{id:guid}/review", async (Guid id, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { var candidate = await client.GetReviewCandidateAsync(id, ct); return candidate is null ? Results.NotFound() : Results.Ok(candidate); }));
app.MapPost("/questionnaire/{id:guid}/review", async (Guid id, ReviewDecision request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { await client.ReviewAsync(id, request.Revision, request.Approve, ct); return Results.NoContent(); }));
app.MapGet("/questionnaire/human-fallback", async (ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => Results.Ok(await client.ListHumanFallbacksAsync(ct))));
app.MapGet("/questionnaire/human-fallback/{id:guid}", async (Guid id, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { var outcome = await client.GetHumanFallbackAsync(id, ct); return outcome is null ? Results.NotFound() : Results.Ok(outcome); }));
app.MapPost("/questionnaire/human-fallback/{id:guid}/resolve", async (Guid id, ResolveHumanFallback request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { await client.ResolveHumanFallbackAsync(id, request.Revision, ct); return Results.NoContent(); }));
app.MapPost("/questionnaire/human-reassessment", async (RequestHumanReassessment request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => Results.Ok(await client.RequestHumanReassessmentAsync(request.QuestionId, request.SourceRevision, ct))));
app.MapGet("/questionnaire/human-reassessment", async (ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => Results.Ok(await client.ListHumanReassessmentsAsync(ct))));
app.MapGet("/questionnaire/human-reassessment/{id:guid}", async (Guid id, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { var result = await client.GetHumanReassessmentAsync(id, ct); return result is null ? Results.NotFound() : Results.Ok(result); }));
app.MapPost("/questionnaire/human-reassessment/{id:guid}/answer", async (Guid id, AddAnswer request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { await client.AnswerHumanReassessmentAsync(id, request.Text, ct); return Results.NoContent(); }));
app.MapPost("/questionnaire/human-reassessment/{id:guid}/review", async (Guid id, ReviewDecision request, ExpertClient client, CancellationToken ct) =>
    await Proxy(async () => { await client.ReviewHumanReassessmentAsync(id, request.Revision, request.Approve, ct); return Results.NoContent(); }));
app.Run();

static async Task<IResult> Proxy(Func<Task<IResult>> work)
{
    try { return await work(); }
    catch (HttpRequestException ex) when (ex.StatusCode is HttpStatusCode.BadRequest or HttpStatusCode.NotFound or HttpStatusCode.Conflict)
    { return Results.StatusCode((int)ex.StatusCode!.Value); }
    catch (HttpRequestException) { return Results.StatusCode(502); }
    catch (TaskCanceledException) { return Results.StatusCode(504); }
}
