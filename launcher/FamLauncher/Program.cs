using System.Diagnostics;
using System.Text.Json;
using FamLauncher.Core;

namespace FamLauncher;

public sealed class Config
{
    public string ManifestUrl { get; set; } = "";
    public string GameExecutable { get; set; } = "Bin/Nksp.exe";
    public string[] GameArguments { get; set; } = Array.Empty<string>();
}
static class Program
{
    [STAThread] static void Main()
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new LauncherWindow());
    }
}
sealed class LauncherWindow : Form
{
    readonly string root = AppContext.BaseDirectory;
    readonly Label status = new() { AutoSize = false, Text = "ยังไม่ได้ตรวจสอบไฟล์", ForeColor = Color.Gainsboro, Location = new Point(32, 164), Size = new Size(680, 52) };
    readonly ProgressBar progress = new() { Location = new Point(32, 222), Size = new Size(680, 18) };
    readonly Button update = new() { Text = "ตรวจสอบ / ซ่อมไฟล์", Location = new Point(32, 263), Size = new Size(205, 44) };
    readonly Button play = new() { Text = "เริ่มเกม", Location = new Point(532, 263), Size = new Size(180, 44), Enabled = false };
    readonly HttpClient client = new(new HttpClientHandler { AllowAutoRedirect = false }) { Timeout = TimeSpan.FromMinutes(20) };
    Config? config;
    public LauncherWindow()
    {
        Text = "FamHawaii • Last Chaos"; ClientSize = new Size(744, 344); FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false;
        BackColor = Color.FromArgb(16, 23, 34); Font = new Font("Segoe UI", 10);
        Controls.Add(new Label { Text = "FAMHAWAII", ForeColor = Color.FromArgb(232, 180, 90), Font = new Font("Segoe UI", 25, FontStyle.Bold), Location = new Point(28, 28), Size = new Size(450, 50) });
        Controls.Add(new Label { Text = "LAST CHAOS  •  TH2018", ForeColor = Color.Silver, Location = new Point(32, 86), Size = new Size(500, 30) });
        update.BackColor = Color.FromArgb(47, 60, 76); update.ForeColor = Color.White; update.FlatStyle = FlatStyle.Flat;
        play.BackColor = Color.FromArgb(194, 137, 54); play.ForeColor = Color.White; play.FlatStyle = FlatStyle.Flat;
        Controls.AddRange(new Control[] { status, progress, update, play });
        update.Click += async (_, _) => await CheckAndUpdate();
        play.Click += (_, _) => StartGame();
        Shown += async (_, _) => await CheckAndUpdate();
        FormClosed += (_, _) => client.Dispose();
    }
    async Task CheckAndUpdate()
    {
        play.Enabled = false; update.Enabled = false; progress.Value = 0;
        try
        {
            config = JsonSerializer.Deserialize<Config>(await File.ReadAllTextAsync(Path.Combine(root, "launcher.json")), new JsonSerializerOptions { PropertyNameCaseInsensitive = true }) ?? throw new InvalidDataException("launcher.json ว่าง");
            if (!Uri.TryCreate(config.ManifestUrl, UriKind.Absolute, out var url)) throw new InvalidDataException("ยังไม่ได้ตั้งค่า ManifestUrl ใน launcher.json");
            var updater = new Updater(client, root, url);
            status.Text = "กำลังโหลดรายการไฟล์...";
            var manifest = await updater.Fetch(config.GameExecutable, CancellationToken.None);
            var reporter = new Progress<UpdateProgress>(p => { progress.Maximum = p.Total; progress.Value = p.Done; status.Text = p.Done == p.Total ? "ตรวจสอบเสร็จ: " + manifest.Version : $"กำลังตรวจสอบ {p.Done + 1}/{p.Total}: {p.Path}"; });
            await updater.Apply(manifest, config.GameExecutable, reporter, CancellationToken.None);
            status.Text = "ตรวจสอบไฟล์เสร็จแล้ว • " + manifest.Version; play.Enabled = true;
        }
        catch (Exception ex) { status.Text = "ตรวจสอบไม่สำเร็จ: " + ex.Message; }
        finally { update.Enabled = true; }
    }
    void StartGame()
    {
        try
        {
            if (config == null) return;
            string exe = Path.Combine(root, config.GameExecutable.Replace('/', Path.DirectorySeparatorChar));
            var start = new ProcessStartInfo(exe) { WorkingDirectory = Path.GetDirectoryName(exe)!, UseShellExecute = false };
            foreach (string arg in config.GameArguments) start.ArgumentList.Add(arg);
            Process.Start(start);
        }
        catch (Exception ex) { MessageBox.Show(this, ex.Message, "เปิดเกมไม่สำเร็จ", MessageBoxButtons.OK, MessageBoxIcon.Error); }
    }
}
