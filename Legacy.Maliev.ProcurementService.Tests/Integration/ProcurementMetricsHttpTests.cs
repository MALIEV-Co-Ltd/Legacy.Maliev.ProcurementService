using System.Diagnostics.Metrics;
using System.Globalization;
using System.Net;
using System.Security.Cryptography;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Extensions.DependencyInjection;
using OpenTelemetry.Metrics;

namespace Legacy.Maliev.ProcurementService.Tests.Integration;

public sealed class ProcurementMetricsHttpTests
{
    [Fact]
    public async Task ProcurementMetrics_ServesCounterGaugeAndHistogramValues()
    {
        // Use the real Program and in-memory cache without starting either PostgreSQL fixture.
        using var signingKey = RSA.Create(2048);
        await using var factory = new ProcurementRuntimeFactory(
            "Host=127.0.0.1;Port=1;Database=unused_supplier;Username=unused;Pooling=false",
            "Host=127.0.0.1;Port=1;Database=unused_purchase_order;Username=unused;Pooling=false",
            signingKey, new ProcurementFaultCache(), TimeProvider.System, optIn: false)
        {
            WorkloadSettings = new Dictionary<string, string?>
            {
                ["Services:Auth:BaseUrl"] = "https://auth.procurement-metrics.invalid",
                ["Services:IAMService:BaseUrl"] = "https://iam.procurement-metrics.invalid",
                ["CORS:AllowedOrigins:0"] = "https://procurement-metrics.invalid",
                ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "",
            },
        };
        var prefix = $"procurement_probe_{Guid.NewGuid():N}";
        using var meter = new Meter(prefix);
        await using var host = factory.WithWebHostBuilder(builder =>
            builder.ConfigureTestServices(services =>
                services.ConfigureOpenTelemetryMeterProvider(metrics => metrics.AddMeter(meter.Name))));
        using var client = host.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });

        meter.CreateCounter<long>($"{prefix}_requests").Add(5);
        meter.CreateGauge<double>($"{prefix}_ratio").Record(0.625);
        meter.CreateHistogram<double>($"{prefix}_duration").Record(1.75);

        using var deadline = new CancellationTokenSource(TimeSpan.FromSeconds(20));
        client.DefaultRequestHeaders.Accept.ParseAdd("text/plain; version=0.0.4");
        using var response = await client.GetAsync("/procurement/metrics", deadline.Token);
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync(deadline.Token);
        Assert.NotEmpty(body);
        Assert.Equal("text/plain", response.Content.Headers.ContentType?.MediaType);
        var lines = body.Split('\n', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);
        AssertSample($"{prefix}_requests_total", 5);
        AssertSample($"{prefix}_ratio", 0.625);
        AssertSample($"{prefix}_duration_count", 1);
        AssertSample($"{prefix}_duration_sum", 1.75);

        void AssertSample(string name, double expected)
        {
            var line = Assert.Single(lines, row => row.StartsWith(name + " ", StringComparison.Ordinal)
                || row.StartsWith(name + "{", StringComparison.Ordinal));
            // A scrape may include scope labels before the sample and a timestamp after it.
            int offset = line[name.Length] == '{' ? line.IndexOf('}') + 1 : name.Length;
            string sample = line[offset..].TrimStart().Split(' ', 2)[0];
            Assert.Equal(expected, double.Parse(sample, CultureInfo.InvariantCulture));
        }
    }
}
