using System.Net;
using System.Net.Sockets;
using System.Text;
using Legacy.Maliev.ProcurementService.Api.Authorization;
using Legacy.Maliev.ProcurementService.Data;
using Legacy.Maliev.ProcurementService.Domain;
using Microsoft.AspNetCore.Hosting.Server;
using Microsoft.AspNetCore.Hosting.Server.Features;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace Legacy.Maliev.ProcurementService.Tests.Integration;

public sealed class ProcurementRawKestrelFileLiteralTests(ProcurementRuntimeFixture fixture)
    : IClassFixture<ProcurementRuntimeFixture>, IAsyncLifetime
{
    public Task InitializeAsync() => fixture.ResetAsync();
    public Task DisposeAsync() => Task.CompletedTask;

    [Fact]
    public async Task TerminalEncodedObjectNamePadding_RawKestrelRequestPreservesExactStoredIdentity()
    {
        await using var seed = fixture.Factory.Services.CreateAsyncScope();
        var database = seed.ServiceProvider.GetRequiredService<PurchaseOrderDbContext>();
        database.PurchaseOrders.Add(new PurchaseOrder { Id = 93 });
        await database.SaveChangesAsync();

        await using var factory = fixture.CreateFactory(true);
        factory.UseKestrel(options => options.Listen(IPAddress.Loopback, 0));
        using var signed = fixture.ClientAs(factory, "service:procurement-parity",
            ProcurementPermissions.FilesWrite, ProcurementPermissions.FilesRead);
        var addresses = factory.Services.GetRequiredService<IServer>().Features.Get<IServerAddressesFeature>();
        Assert.NotNull(addresses);
        var endpoint = new Uri(Assert.Single(addresses.Addresses));
        Assert.True(endpoint.IsLoopback);
        Assert.InRange(endpoint.Port, 1, 65535);
        var authorization = signed.DefaultRequestHeaders.Authorization!;
        const string bucket = "synthetic-private";
        const string objectName = "  drawings/ไทย +%?.step  ";
        var target = $"/purchaseorders/93/files?bucket={bucket}&objectName={Uri.EscapeDataString(objectName)}";
        Assert.EndsWith("%20%20", target, StringComparison.Ordinal);
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(20));
        using var socket = new TcpClient();
        await socket.ConnectAsync(endpoint.Host, endpoint.Port, timeout.Token);
        await using var stream = socket.GetStream();
        var http = $"POST {target} HTTP/1.1\r\nHost: {endpoint.Authority}\r\nAuthorization: {authorization}\r\nContent-Length: 0\r\nConnection: close\r\n\r\n";
        await stream.WriteAsync(Encoding.ASCII.GetBytes(http), timeout.Token);
        using var reader = new StreamReader(stream, Encoding.ASCII);
        var status = await reader.ReadLineAsync(timeout.Token);
        Assert.NotNull(status);
        Assert.StartsWith("HTTP/1.1 201 ", status, StringComparison.Ordinal);

        await using var scope = factory.Services.CreateAsyncScope();
        var saved = await scope.ServiceProvider.GetRequiredService<PurchaseOrderDbContext>()
            .Files.AsNoTracking().SingleAsync(row => row.PurchaseOrderId == 93);
        Assert.Equal(bucket, saved.Bucket);
        Assert.Equal(objectName, saved.ObjectName);
    }
}
