using System.Net;
using System.Security.Cryptography;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace FamLauncher.Core;

public sealed class Manifest
{
    public int Schema { get; set; }
    public string Version { get; set; } = "";
    public List<Entry> Files { get; set; } = new();
}
public sealed class Entry
{
    public string Path { get; set; } = "";
    public long Size { get; set; }
    public string Sha256 { get; set; } = "";
}
public sealed record UpdateProgress(int Done, int Total, string Path);

public sealed class Updater
{
    static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true };
    readonly HttpClient http;
    readonly string root;
    readonly Uri manifestUri;
    const int ManifestLimit = 32 * 1024 * 1024;
    public Updater(HttpClient http, string root, Uri manifestUri)
    {
        if (manifestUri.Scheme != Uri.UriSchemeHttps || !string.IsNullOrEmpty(manifestUri.UserInfo) || !string.IsNullOrEmpty(manifestUri.Query) || !string.IsNullOrEmpty(manifestUri.Fragment))
            throw new InvalidDataException("Manifest URL must be an HTTPS URL without credentials, query or fragment.");
        this.http = http;
        this.root = System.IO.Path.GetFullPath(root);
        this.manifestUri = manifestUri;
    }
    public static string SafePath(string path)
    {
        if (string.IsNullOrEmpty(path) || path.Length > 1024 || path.StartsWith('/') || path.Contains('\\'))
            throw new InvalidDataException("Invalid manifest path.");
        foreach (string part in path.Split('/'))
        {
            if (part.Length == 0 || part.Length > 255 || part == "." || part == ".." || part.EndsWith('.') || part.EndsWith(' ') || part.Any(c => c < 32 || "<>:\"|?*".Contains(c)))
                throw new InvalidDataException("Invalid manifest path: " + path);
            string stem = part.Split('.')[0];
            if (Regex.IsMatch(stem, @"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$", RegexOptions.IgnoreCase))
                throw new InvalidDataException("Reserved Windows name: " + path);
        }
        if (path.Equals("FamLauncher.exe", StringComparison.OrdinalIgnoreCase) || path.Equals("launcher.json", StringComparison.OrdinalIgnoreCase))
            throw new InvalidDataException("Launcher files cannot be updated by this manifest.");
        return path;
    }
    string Destination(string relative)
    {
        SafePath(relative);
        var segments = relative.Split('/');
        string current = root;
        RejectReparse(current);
        foreach (string segment in segments)
        {
            current = System.IO.Path.Combine(current, segment);
            RejectReparse(current);
        }
        return current;
    }
    static void RejectReparse(string path)
    {
        if ((File.Exists(path) || Directory.Exists(path)) && (File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0)
            throw new IOException("Links and reparse points are not supported: " + path);
    }
    public static void Validate(Manifest manifest, string gamePath)
    {
        if (manifest.Schema != 1 || string.IsNullOrWhiteSpace(manifest.Version) || manifest.Files == null || manifest.Files.Count == 0 || manifest.Files.Count > 100000)
            throw new InvalidDataException("Invalid or empty manifest.");
        SafePath(gamePath);
        var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var file in manifest.Files)
        {
            if (file == null) throw new InvalidDataException("Null manifest entry.");
            SafePath(file.Path);
            if (file.Size < 0 || file.Size > 20L * 1024 * 1024 * 1024 || !Regex.IsMatch(file.Sha256 ?? "", "^[0-9a-fA-F]{64}$") || !names.Add(file.Path))
                throw new InvalidDataException("Invalid or duplicate entry: " + file.Path);
        }
        if (!names.Contains(gamePath)) throw new InvalidDataException("Manifest does not include the configured game executable.");
        foreach (var name in names)
        {
            var slash = name.IndexOf('/');
            while (slash >= 0)
            {
                if (names.Contains(name[..slash])) throw new InvalidDataException("File/directory path conflict: " + name);
                slash = name.IndexOf('/', slash + 1);
            }
        }
    }
    async Task<Stream> GetStream(Uri uri, CancellationToken token)
    {
        using var request = new HttpRequestMessage(HttpMethod.Get, uri);
        using var response = await http.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, token);
        response.EnsureSuccessStatusCode();
        // Disallow clients that followed a redirect: the launcher uses an HttpClient with redirects disabled.
        if (response.RequestMessage?.RequestUri != uri) throw new InvalidDataException("Redirects are not supported.");
        var memoryOrNetwork = await response.Content.ReadAsStreamAsync(token);
        // The response must outlive the stream; callers use a bounded temporary copy instead.
        var copy = new MemoryStream();
        byte[] buffer = new byte[81920];
        int read;
        while ((read = await memoryOrNetwork.ReadAsync(buffer, token)) != 0)
        {
            if (copy.Length + read > ManifestLimit) throw new InvalidDataException("Manifest too large.");
            await copy.WriteAsync(buffer.AsMemory(0, read), token);
        }
        copy.Position = 0;
        return copy;
    }
    public async Task<Manifest> Fetch(string gamePath, CancellationToken token)
    {
        using var stream = await GetStream(manifestUri, token);
        var manifest = await JsonSerializer.DeserializeAsync<Manifest>(stream, JsonOptions, token) ?? throw new InvalidDataException("Empty manifest.");
        Validate(manifest, gamePath);
        return manifest;
    }
    static async Task<string> HashFile(string path, CancellationToken token)
    {
        await using var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read, 81920, true);
        return Convert.ToHexString(await SHA256.HashDataAsync(stream, token));
    }
    public async Task Apply(Manifest manifest, string gamePath, IProgress<UpdateProgress>? progress, CancellationToken token)
    {
        Validate(manifest, gamePath);
        Directory.CreateDirectory(root);
        int index = 0;
        foreach (var file in manifest.Files)
        {
            token.ThrowIfCancellationRequested();
            string dest = Destination(file.Path);
            progress?.Report(new UpdateProgress(index, manifest.Files.Count, file.Path));
            if (File.Exists(dest) && new FileInfo(dest).Length == file.Size && string.Equals(await HashFile(dest, token), file.Sha256, StringComparison.OrdinalIgnoreCase)) { index++; continue; }
            string directory = System.IO.Path.GetDirectoryName(dest)!;
            Directory.CreateDirectory(directory);
            dest = Destination(file.Path); // check again after creation
            string temporary = System.IO.Path.Combine(directory, ".fam-download-" + Guid.NewGuid().ToString("N") + ".tmp");
            try
            {
                var baseUri = new Uri(manifestUri, ".");
                string escaped = string.Join("/", file.Path.Split('/').Select(Uri.EscapeDataString));
                var fileUri = new Uri(baseUri, "files/" + escaped);
                using var response = await http.GetAsync(fileUri, HttpCompletionOption.ResponseHeadersRead, token);
                response.EnsureSuccessStatusCode();
                if (response.RequestMessage?.RequestUri != fileUri) throw new InvalidDataException("Redirects are not supported.");
                await using (var input = await response.Content.ReadAsStreamAsync(token))
                await using (var output = new FileStream(temporary, FileMode.CreateNew, FileAccess.Write, FileShare.None, 81920, true))
                using (var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256))
                {
                    byte[] buffer = new byte[81920]; long total = 0; int count;
                    while ((count = await input.ReadAsync(buffer, token)) != 0)
                    {
                        total += count;
                        if (total > file.Size) throw new InvalidDataException("Download exceeds declared size: " + file.Path);
                        hash.AppendData(buffer, 0, count);
                        await output.WriteAsync(buffer.AsMemory(0, count), token);
                    }
                    if (total != file.Size || !string.Equals(Convert.ToHexString(hash.GetHashAndReset()), file.Sha256, StringComparison.OrdinalIgnoreCase))
                        throw new InvalidDataException("Size or SHA-256 mismatch: " + file.Path);
                }
                Destination(file.Path);
                File.Move(temporary, dest, true);
            }
            finally { if (File.Exists(temporary)) File.Delete(temporary); }
            index++;
        }
        progress?.Report(new UpdateProgress(index, manifest.Files.Count, ""));
    }
}
