var builder = DistributedApplication.CreateBuilder(args);

var cache = builder.AddRedis("cache");

var configPath = Path.GetFullPath(Path.Combine( "sqlserverconfig"));
var scriptsPath = Path.GetFullPath(Path.Combine( "sqlserver"));

var saPassword = builder.AddParameter("sqlserverpassword",secret: true);

var sqlServer = builder.AddSqlServer("sqlserver", saPassword)
                         .WithBindMount(configPath, "/usr/config")
                         .WithBindMount(scriptsPath, "/docker-entrypoint-initdb.d")
                         .WithEntrypoint("/usr/config/entrypoint.sh")
                         .WithLifetime(ContainerLifetime.Persistent)
                         .WithDataVolume();

var database = sqlServer.AddDatabase("database","WeatherDB");

var apiService = builder.AddProject<Projects.SecondAspire_ApiService>("apiservice")
    .WithReference(database)
    .WaitFor(database)
    .WithHttpHealthCheck("/health");

builder.AddProject<Projects.SecondAspire_Web>("webfrontend")
    .WithExternalHttpEndpoints()
    .WithHttpHealthCheck("/health")
    .WithReference(cache)
    .WaitFor(cache)
    .WithReference(apiService)
    .WaitFor(apiService);

builder.Build().Run();
