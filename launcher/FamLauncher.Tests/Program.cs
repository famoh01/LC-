using System.Net;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using FamLauncher.Core;

static class Tests
{
    static void Assert(bool value, string message) { if (!value) throw new Exception(message); }
    static void Throws(Action action) { try { action(); } catch (InvalidDataException) { return; } throw new Exception("Expected invalid data"); }
    public static async Task Main()
    {
        foreach (var path in new[] { "../escape", "C:/bad", "a/../bad", "a\\bad", "con.txt", "FamLauncher.exe", "launcher.json", "x.", "a//b" }) Throws(() => Updater.SafePath(path));
        var data = Encoding.UTF8.GetBytes("fixture game file");
        string hash = Convert.ToHexString(SHA256.HashData(data));
        var manifest = new Manifest { Schema = 1, Version = "test", Files = new() { new Entry { Path = "Bin/Nksp.exe", Size = data.Length, Sha256 = hash } } };
        Updater.Validate(manifest, "Bin/Nksp.exe");
        Throws(() => Updater.Validate(manifest, "Other.exe"));
        manifest.Files.Add(new Entry { Path = "bin/nksp.EXE", Size = data.Length, Sha256 = hash });
        Throws(() => Updater.Validate(manifest, "Bin/Nksp.exe"));
        manifest.Files.RemoveAt(1);
        string root = Path.Combine(Path.GetTempPath(), "famtest-" + Guid.NewGuid().ToString("N"));
        try
        {
            var handler = new FixtureHandler(data, JsonSerializer.SerializeToUtf8Bytes(manifest));
            using var client = new HttpClient(handler);
            var updater = new Updater(client, root, new Uri("https://example.test/manifest.json"));
            Throws(() => new Updater(client, root, new Uri("http://example.test/manifest.json")));
            var fetched = await updater.Fetch("Bin/Nksp.exe", CancellationToken.None);
            Assert(fetched.Version == "test" && fetched.Files.Count == 1, "manifest fetch failed");
            await updater.Apply(fetched, "Bin/Nksp.exe", null, CancellationToken.None);
            string dest = Path.Combine(root, "Bin", "Nksp.exe");
            Assert(File.ReadAllBytes(dest).SequenceEqual(data), "download incorrect");
            await updater.Apply(manifest, "Bin/Nksp.exe", null, CancellationToken.None);
            Assert(handler.FileCalls == 1, "unchanged file was downloaded again");
            File.WriteAllText(dest, "corrupt");
            handler.Data = Encoding.UTF8.GetBytes("bad");
            try { await updater.Apply(manifest, "Bin/Nksp.exe", null, CancellationToken.None); throw new Exception("bad hash accepted"); }
            catch (InvalidDataException) { }
            Assert(File.ReadAllText(dest) == "corrupt", "failed download replaced original");
            Assert(!Directory.GetFiles(Path.GetDirectoryName(dest)!, ".fam-download-*").Any(), "temp file leaked");
            handler.Data = data;
            await updater.Apply(manifest, "Bin/Nksp.exe", null, CancellationToken.None);
            Assert(File.ReadAllBytes(dest).SequenceEqual(data), "repair failed");
            Console.WriteLine("Updater fixture tests passed");
        }
        finally { if (Directory.Exists(root)) Directory.Delete(root, true); }
    }
}
sealed class FixtureHandler : HttpMessageHandler
{
    public byte[] Data; public byte[] Manifest; public int FileCalls;
    public FixtureHandler(byte[] data, byte[] manifest) { Data = data; Manifest = manifest; }
    protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
    {
        bool isManifest = request.RequestUri!.AbsolutePath.EndsWith("/manifest.json");
        if (!isManifest) FileCalls++;
        return Task.FromResult(new HttpResponseMessage(HttpStatusCode.OK) { RequestMessage = request, Content = new ByteArrayContent(isManifest ? Manifest : Data) });
    }
}
