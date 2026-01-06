using System;
using System.Net.Http;
using System.Net.WebSockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;
using Microsoft.AspNetCore.Http;
using System.IO;

public class StreamingDemo
{
    private const string ServerUrl = "http://localhost:5000";

    public static async Task Main(string[] args)
    {
        Console.WriteLine("Starting Streaming Protocol Demonstration...");

        // Start the ASP.NET Core server in the background
        var serverTask = Task.Run(() => StartServer());

        // Wait a moment for the server to spin up
        await Task.Delay(2000);

        Console.WriteLine("Server is running. Starting Client Simulations:\n");

        // Run client simulations concurrently
        var wsTask = WebSocketSimulationAsync();
        var sseTask = HttpStreamingSimulationAsync();
        var hlsTask = HttpSegmentFetchSimulationAsync();

        try
        {
            await Task.WhenAll(wsTask, sseTask, hlsTask);
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Simulation error: {ex.Message}");
        }

        Console.WriteLine("\nAll streaming simulations complete. Press any key to exit.");
        Console.ReadKey();
    }

    /// <summary>
    /// Starts the ASP.NET Core server hosting all three endpoints.
    /// </summary>
    public static async Task StartServer()
    {
        var builder = WebApplication.CreateBuilder();
        builder.Logging.ClearProviders(); // Keep console clean for demo
        var app = builder.Build();
        
        // 1. Enable WebSockets
        app.UseWebSockets();

        // --- ENDPOINTS ---

        // 1. WebSocket Endpoint (Full-Duplex / Bi-directional)
        app.Map("/ws", async context =>
        {
            if (context.WebSockets.IsWebSocketRequest)
            {
                using var webSocket = await context.WebSockets.AcceptWebSocketAsync();
                Console.WriteLine("WS Server: Connection established.");

                // Start receiving messages from client
                _ = Task.Run(async () => await ReceiveMessagesAsync(webSocket));

                // Start sending simulated real-time data to client
                await SendRealTimeDataAsync(webSocket);
            }
            else
            {
                context.Response.StatusCode = StatusCodes.Status400BadRequest;
            }
        });

        // 2. HTTP Streaming / SSE-Style Endpoint (Unidirectional Push)
        app.Map("/sse-stream", async context =>
        {
            context.Response.ContentType = "text/event-stream";
            context.Response.Headers.Add("Cache-Control", "no-cache");
            context.Response.Headers.Add("Connection", "keep-alive");

            Console.WriteLine("SSE Server: Client connected. Starting data push...");

            for (int i = 0; i < 5; i++)
            {
                var data = $"Data: New Audio Frame {i + 1} at {DateTime.Now}\n\n";
                var bytes = Encoding.UTF8.GetBytes(data);
                
                // Write the chunk and flush it immediately to the client
                await context.Response.Body.WriteAsync(bytes, 0, bytes.Length);
                await context.Response.Body.FlushAsync();
                
                await Task.Delay(1000); // Simulate audio segment interval
            }
            Console.WriteLine("SSE Server: Data push finished.");
        });

        // 3. HTTP Segment Serving Endpoint (HLS/DASH Foundation)
        app.Map("/media/segment_1.ts", async context =>
        {
            context.Response.ContentType = "video/mp2t"; // MPEG Transport Stream type (common for HLS)
            context.Response.StatusCode = StatusCodes.Status200OK;
            
            // In a real scenario, this would read a file from disk/CDN
            var segmentContent = "Simulated Video Segment 1 Content (1.5MB of data).";
            var bytes = Encoding.UTF8.GetBytes(segmentContent);
            
            Console.WriteLine($"HLS Server: Served segment_1.ts ({bytes.Length} bytes) via standard HTTP GET.");
            await context.Response.Body.WriteAsync(bytes, 0, bytes.Length);
        });

        Console.WriteLine($"Server listening on {ServerUrl}");
        await app.RunAsync();
    }

    /// <summary>
    /// Simulates the WebSocket client making a connection and handling messages.
    /// This is for interactive, low-latency, bi-directional streaming.
    /// </summary>
    public static async Task WebSocketSimulationAsync()
    {
        Console.WriteLine("--- 1. WebSocket (Real-Time, Bidirectional) Simulation ---");
        using var client = new ClientWebSocket();
        var uri = new Uri(ServerUrl.Replace("http", "ws") + "/ws");

        try
        {
            await client.ConnectAsync(uri, CancellationToken.None);
            Console.WriteLine("WS Client: Connected successfully.");

            // Start a task to send periodic "Keep-Alive" or state updates
            _ = Task.Run(async () =>
            {
                for (int i = 0; i < 3; i++)
                {
                    await Task.Delay(2500);
                    var message = $"Client Ping {i + 1}";
                    var bytes = Encoding.UTF8.GetBytes(message);
                    await client.SendAsync(new ArraySegment<byte>(bytes), WebSocketMessageType.Text, true, CancellationToken.None);
                    Console.WriteLine($"WS Client: Sent -> {message}");
                }
            });

            // Receive and process data frames from the server
            var buffer = new byte[1024 * 4];
            while (client.State == WebSocketState.Open)
            {
                var result = await client.ReceiveAsync(new ArraySegment<byte>(buffer), CancellationToken.None);
                if (result.MessageType == WebSocketMessageType.Close)
                {
                    await client.CloseOutputAsync(WebSocketCloseStatus.NormalClosure, "Closing", CancellationToken.None);
                    break;
                }
                var message = Encoding.UTF8.GetString(buffer, 0, result.Count);
                Console.WriteLine($"WS Client: Received <- {message}");
            }
        }
        catch (WebSocketException ex)
        {
            Console.WriteLine($"WS Client Error: {ex.Message}");
        }
        finally
        {
            Console.WriteLine("WS Client: Connection closed.");
        }
    }

    /// <summary>
    /// Simulates the client fetching continuous, unidirectional data using HTTP Streaming (SSE style).
    /// </summary>
    public static async Task HttpStreamingSimulationAsync()
    {
        Console.WriteLine("\n--- 2. HTTP Streaming (Unidirectional Push/SSE) Simulation ---");
        using var httpClient = new HttpClient();
        httpClient.Timeout = Timeout.InfiniteTimeSpan; // Prevent automatic timeout on long connection

        try
        {
            var request = new HttpRequestMessage(HttpMethod.Get, ServerUrl + "/sse-stream");
            var response = await httpClient.SendAsync(request, HttpCompletionOption.ResponseHeadersRead);
            response.EnsureSuccessStatusCode();

            Console.WriteLine("SSE Client: Connection established. Reading continuous stream...");
            
            using var stream = await response.Content.ReadAsStreamAsync();
            using var reader = new StreamReader(stream, Encoding.UTF8);

            string? line;
            while ((line = await reader.ReadLineAsync()) != null)
            {
                if (!string.IsNullOrWhiteSpace(line))
                {
                    Console.WriteLine($"SSE Client: Received Chunk -> {line}");
                }
            }
        }
        catch (Exception ex) when (ex is TaskCanceledException || ex.Message.Contains("canceled"))
        {
            Console.WriteLine("SSE Client: Stream ended by server.");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"SSE Client Error: {ex.Message}");
        }
    }

    /// <summary>
    /// Simulates the core mechanism of HLS/DASH by fetching a single media segment over standard HTTP.
    /// This is for scalable, adaptive broadcast streaming.
    /// </summary>
    public static async Task HttpSegmentFetchSimulationAsync()
    {
        Console.WriteLine("\n--- 3. HLS/DASH Segment Fetch (Standard HTTP) Simulation ---");
        using var httpClient = new HttpClient();

        try
        {
            Console.WriteLine("HLS Client: Requesting media segment: /media/segment_1.ts...");
            
            // This is a standard, stateless HTTP GET request
            var segmentBytes = await httpClient.GetByteArrayAsync(ServerUrl + "/media/segment_1.ts");

            // In a real player, these bytes would be fed into the Media Source Extensions (MSE) API
            Console.WriteLine($"HLS Client: Successfully downloaded 1st segment. Size: {segmentBytes.Length} bytes.");
            
            // Step 2 in a real scenario: Request the next segment based on time/manifest update
            Console.WriteLine("HLS Client: (Next step would be to fetch manifest, check quality, and request segment_2.ts)");
            
        }
        catch (Exception ex)
        {
            Console.WriteLine($"HLS Client Error: {ex.Message}");
        }
    }
    
    // --- Helper Methods for WebSocket Server ---

    private static async Task SendRealTimeDataAsync(WebSocket webSocket)
    {
        try
        {
            for (int i = 0; i < 5; i++)
            {
                var message = $"Server Event: Frame Update {i + 1}";
                var bytes = Encoding.UTF8.GetBytes(message);
                await webSocket.SendAsync(new ArraySegment<byte>(bytes), WebSocketMessageType.Text, true, CancellationToken.None);
                Console.WriteLine($"WS Server: Sent -> {message}");
                await Task.Delay(2000); // Simulate real-time frame rate
            }
            await webSocket.CloseOutputAsync(WebSocketCloseStatus.NormalClosure, "Demo finished", CancellationToken.None);
        }
        catch (WebSocketException)
        {
            // Handle client disconnect gracefully
        }
    }

    private static async Task ReceiveMessagesAsync(WebSocket webSocket)
    {
        var buffer = new byte[1024 * 4];
        while (webSocket.State == WebSocketState.Open)
        {
            try
            {
                var result = await webSocket.ReceiveAsync(new ArraySegment<byte>(buffer), CancellationToken.None);
                if (result.MessageType == WebSocketMessageType.Close)
                {
                    await webSocket.CloseOutputAsync(WebSocketCloseStatus.NormalClosure, "Client closing", CancellationToken.None);
                    break;
                }
                var message = Encoding.UTF8.GetString(buffer, 0, result.Count);
                Console.WriteLine($"WS Server: Received <- {message}");
            }
            catch (WebSocketException)
            {
                break; // Client disconnected
            }
        }
    }
}