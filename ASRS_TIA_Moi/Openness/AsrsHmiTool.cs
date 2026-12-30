// =====================================================================
//  AsrsHmiTool - TIA Portal V17 Openness: export / import HMI (WinCC RT Advanced)
//  Build : build.bat   (csc .NET Framework 4.x, khong can Visual Studio)
//  Dung  :
//    AsrsHmiTool info                 -> liet ke thiet bi, man hinh, tag table, text list
//    AsrsHmiTool export <thu_muc>     -> xuat toan bo HMI + DB PLC ra XML
//    AsrsHmiTool import <thu_muc> [--save] [--no-backup]
//                                     -> sao luu project (.zap17) roi import:
//                                        textlists/, tagtables/, templates/, screens/, vbscripts/
//  Yeu cau: tai khoan Windows thuoc nhom "Siemens TIA Openness",
//           TIA Portal V17 dang mo project. Khi TIA hoi cho phep truy cap -> Yes.
// =====================================================================
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using Siemens.Engineering;
using Siemens.Engineering.HW;
using Siemens.Engineering.HW.Features;
using Siemens.Engineering.Hmi;
using Siemens.Engineering.Hmi.Screen;
using Siemens.Engineering.Hmi.Tag;
using Siemens.Engineering.Hmi.TextGraphicList;
using Siemens.Engineering.Hmi.RuntimeScripting;
using Siemens.Engineering.SW;
using Siemens.Engineering.SW.Blocks;

static class Program
{
    const string ApiDir = @"D:\tiaportal_v17\Portal V17\PublicAPI\V17";

    [STAThread]
    static int Main(string[] args)
    {
        AppDomain.CurrentDomain.AssemblyResolve += Resolve;
        try { return Run(args); }
        catch (Exception ex)
        {
            Console.ForegroundColor = ConsoleColor.Red;
            Console.WriteLine("LOI: " + ex.Message);
            Console.ResetColor();
            Console.WriteLine(ex.ToString());
            return 1;
        }
    }

    static Assembly Resolve(object sender, ResolveEventArgs e)
    {
        string name = new AssemblyName(e.Name).Name;
        string p = Path.Combine(ApiDir, name + ".dll");
        return File.Exists(p) ? Assembly.LoadFrom(p) : null;
    }

    static int Run(string[] args)
    {
        if (args.Length == 0)
        {
            Console.WriteLine("AsrsHmiTool info | export <dir> | import <dir> [--save] [--no-backup]");
            return 2;
        }
        // Tach phan dung Openness ra ham rieng de AssemblyResolve kip dang ky
        return Work(args);
    }

    static int Work(string[] args)
    {
        string cmd = args[0].ToLowerInvariant();
        TiaPortal tia; Project project;
        Attach(out tia, out project);
        try
        {
            HmiTarget hmi; string hmiName; PlcSoftware plc;
            FindTargets(project, out hmi, out hmiName, out plc);
            Console.WriteLine("HMI : " + (hmi == null ? "(khong thay)" : hmiName));
            Console.WriteLine("PLC : " + (plc == null ? "(khong thay)" : plc.Name));
            if (hmi == null) throw new Exception("Khong tim thay HMI target trong project.");

            if (cmd == "info") { Info(hmi); return 0; }
            if (cmd == "export")
            {
                string dir = args.Length > 1 ? args[1] : "export";
                Export(hmi, plc, Path.GetFullPath(dir));
                return 0;
            }
            if (cmd == "delete")   // xoa man hinh / text list / tag table co ten bat dau bang <prefix>
            {
                string pre = args[1];
                foreach (Screen s in hmi.ScreenFolder.Screens.Where(s => s.Name.StartsWith(pre)).ToList())
                { Console.WriteLine("  xoa screen " + s.Name); s.Delete(); }
                foreach (TextList t in hmi.TextLists.Where(t => t.Name.StartsWith(pre)).ToList())
                { Console.WriteLine("  xoa textlist " + t.Name); t.Delete(); }
                foreach (TagTable t in hmi.TagFolder.TagTables.Where(t => t.Name.StartsWith(pre)).ToList())
                { Console.WriteLine("  xoa tagtable " + t.Name); t.Delete(); }
                return 0;
            }
            if (cmd == "compile")
            {
                var comp = hmi.GetService<Siemens.Engineering.Compiler.ICompilable>();
                var res = comp.Compile();
                Console.WriteLine("Compile: " + res.State + "  loi=" + res.ErrorCount + " canh bao=" + res.WarningCount);
                PrintMsgs(res.Messages, "", args.Contains("--all"));
                return res.ErrorCount == 0 ? 0 : 4;
            }
            if (cmd == "plcsrc")   // xuat ma nguon cac khoi PLC: plcsrc <thu_muc>
            {
                string dir = Path.GetFullPath(args.Length > 1 ? args[1] : "plc_src");
                Directory.CreateDirectory(dir);
                foreach (var b in AllBlocks(plc.BlockGroup))
                {
                    string lang = b.ProgrammingLanguage.ToString();
                    string ext = (b is GlobalDB) ? ".db" : ".scl";
                    Console.WriteLine("  " + b.Name + " [" + b.GetType().Name + ", " + lang + "]");
                    try
                    {
                        if (b is InstanceDB) continue;
                        if (lang == "SCL" || b is GlobalDB)
                            plc.ExternalSourceGroup.GenerateSource(new List<Siemens.Engineering.SW.ExternalSources.IGenerateSource> { (Siemens.Engineering.SW.ExternalSources.IGenerateSource)b }, new FileInfo(Path.Combine(dir, Safe(b.Name) + ext)));
                        else
                            TryExport(b.Export, Path.Combine(dir, Safe(b.Name) + ".xml"));
                    }
                    catch (Exception ex) { Console.WriteLine("    ERR " + ex.Message); }
                }
                foreach (Siemens.Engineering.SW.ExternalSources.PlcExternalSource s in plc.ExternalSourceGroup.ExternalSources)
                    Console.WriteLine("  [external source] " + s.Name);
                return 0;
            }
            if (cmd == "plcgen")   // plcgen <file1> [file2 ...] : tao lai external source va generate khoi
            {
                foreach (var f in args.Skip(1).Where(a => !a.StartsWith("--")))
                {
                    var fi = new FileInfo(f);
                    var old = plc.ExternalSourceGroup.ExternalSources.Find(fi.Name);
                    if (old != null) old.Delete();
                    var src = plc.ExternalSourceGroup.ExternalSources.CreateFromFile(fi.Name, fi.FullName);
                    Console.WriteLine("Generate tu " + fi.Name + " ...");
                    src.GenerateBlocksFromSource(Siemens.Engineering.SW.ExternalSources.GenerateBlockOption.KeepOnError);
                    Console.WriteLine("  OK");
                }
                return 0;
            }
            if (cmd == "plcimport")   // plcimport <file.xml> : ghi de khoi PLC cung ten tu XML
            {
                foreach (var f in args.Skip(1).Where(a => !a.StartsWith("--")))
                {
                    plc.BlockGroup.Blocks.Import(new FileInfo(Path.GetFullPath(f)), ImportOptions.Override);
                    Console.WriteLine("  OK import " + f);
                }
                return 0;
            }
            if (cmd == "plcxml")      // plcxml <thu_muc> <ten khoi> ... : xuat khoi ra XML (xem thuoc tinh Retain)
            {
                foreach (var b in AllBlocks(plc.BlockGroup).Where(b => args.Skip(2).Contains(b.Name)))
                    TryExport(b.Export, Path.Combine(Path.GetFullPath(args[1]), Safe(b.Name) + ".xml"));
                return 0;
            }
            if (cmd == "plccompile")
            {
                var res = plc.GetService<Siemens.Engineering.Compiler.ICompilable>().Compile();
                Console.WriteLine("Compile PLC: " + res.State + "  loi=" + res.ErrorCount + " canh bao=" + res.WarningCount);
                PrintMsgs(res.Messages, "", args.Contains("--all"));
                return res.ErrorCount == 0 ? 0 : 4;
            }
            if (cmd == "backup") { project.Save(); Backup(project); return 0; }
            if (cmd == "save") { project.Save(); Console.WriteLine("Da luu project."); return 0; }
            if (cmd == "import")
            {
                string dir = args.Length > 1 ? args[1] : "generated";
                bool save = args.Contains("--save");
                bool backup = !args.Contains("--no-backup");
                if (backup) Backup(project);
                var prj = project;
                if (args.Contains("--save-each")) SaveEach = () => prj.Save();
                Func<HmiTarget> get = () => { HmiTarget h; string n; PlcSoftware pl; FindTargets(project, out h, out n, out pl); return h; };
                int err = Import(get, Path.GetFullPath(dir));
                if (save && err == 0) { project.Save(); Console.WriteLine("Da luu project."); }
                else if (save) Console.WriteLine("Co loi -> KHONG tu luu. Kiem tra roi luu tay.");
                return err == 0 ? 0 : 3;
            }
            Console.WriteLine("Lenh khong hop le: " + cmd);
            return 2;
        }
        finally { tia.Dispose(); }
    }

    // ------------------------------------------------------------------
    static void Attach(out TiaPortal tia, out Project project)
    {
        var procs = TiaPortal.GetProcesses();
        TiaPortalProcess target = null;
        foreach (var p in procs)
        {
            Console.WriteLine("TIA process " + p.Id + " : " + (p.ProjectPath == null ? "(chua mo project)" : p.ProjectPath.FullName));
            if (target == null && p.ProjectPath != null) target = p;
        }
        if (target == null) throw new Exception("Chua co TIA Portal nao dang mo project. Hay mo project truoc.");
        Console.WriteLine("Dang ket noi... (bam Yes / Yes to all tren hop thoai cua TIA Portal)");
        tia = target.Attach();
        project = tia.Projects.First();
        Console.WriteLine("Project: " + project.Name);
    }

    static void FindTargets(Project project, out HmiTarget hmi, out string hmiName, out PlcSoftware plc)
    {
        hmi = null; hmiName = null; plc = null;
        var all = new List<DeviceItem>();
        foreach (Device d in project.Devices) Collect(d.DeviceItems, all);
        foreach (DeviceUserGroup g in project.DeviceGroups) CollectGroup(g, all);
        foreach (Device d in project.UngroupedDevicesGroup.Devices) Collect(d.DeviceItems, all);
        foreach (var di in all)
        {
            var sc = di.GetService<SoftwareContainer>();
            if (sc == null) continue;
            if (hmi == null && sc.Software is HmiTarget) { hmi = (HmiTarget)sc.Software; hmiName = di.Name; }
            if (plc == null && sc.Software is PlcSoftware) plc = (PlcSoftware)sc.Software;
        }
    }
    static void CollectGroup(DeviceGroup g, List<DeviceItem> all)
    {
        foreach (Device d in g.Devices) Collect(d.DeviceItems, all);
        var ug = g as DeviceUserGroup;
        if (ug != null) foreach (DeviceUserGroup sg in ug.Groups) CollectGroup(sg, all);
    }
    static void Collect(DeviceItemComposition items, List<DeviceItem> all)
    {
        foreach (DeviceItem di in items) { all.Add(di); Collect(di.DeviceItems, all); }
    }

    // ------------------------------------------------------------------
    static void Info(HmiTarget hmi)
    {
        Console.WriteLine("--- Screens ---");
        ForScreens(hmi.ScreenFolder, "", (s, path) => Console.WriteLine("  " + path + s.Name));
        Console.WriteLine("--- Templates ---");
        foreach (ScreenTemplate t in hmi.ScreenTemplateFolder.ScreenTemplates) Console.WriteLine("  " + t.Name);
        Console.WriteLine("--- Tag tables ---");
        ForTagTables(hmi.TagFolder, "", (t, path) => Console.WriteLine("  " + path + t.Name + " (" + t.Tags.Count + " tag)"));
        Console.WriteLine("--- Text lists ---");
        foreach (TextList t in hmi.TextLists) Console.WriteLine("  " + t.Name);
        Console.WriteLine("--- VB scripts ---");
        foreach (VBScript v in hmi.VBScriptFolder.VBScripts) Console.WriteLine("  " + v.Name);
    }

    static void ForScreens(ScreenFolder f, string path, Action<Screen, string> a)
    {
        foreach (Screen s in f.Screens) a(s, path);
        foreach (ScreenUserFolder sf in f.Folders) ForScreensU(sf, path + sf.Name + "/", a);
    }
    static void ForScreensU(ScreenUserFolder f, string path, Action<Screen, string> a)
    {
        foreach (Screen s in f.Screens) a(s, path);
        foreach (ScreenUserFolder sf in f.Folders) ForScreensU(sf, path + sf.Name + "/", a);
    }
    static void ForTagTables(TagSystemFolder f, string path, Action<TagTable, string> a)
    {
        foreach (TagTable t in f.TagTables) a(t, path);
        foreach (TagUserFolder sf in f.Folders) ForTagTablesU(sf, path + sf.Name + "/", a);
    }
    static void ForTagTablesU(TagUserFolder f, string path, Action<TagTable, string> a)
    {
        foreach (TagTable t in f.TagTables) a(t, path);
        foreach (TagUserFolder sf in f.Folders) ForTagTablesU(sf, path + sf.Name + "/", a);
    }

    static string Safe(string n)
    {
        foreach (char c in Path.GetInvalidFileNameChars()) n = n.Replace(c, '_');
        return n;
    }

    static void TryExport(Action<FileInfo, ExportOptions> exp, string file)
    {
        try
        {
            var fi = new FileInfo(file);
            if (fi.Exists) fi.Delete();
            exp(fi, ExportOptions.WithDefaults);
            Console.WriteLine("  OK  " + file);
        }
        catch (Exception ex) { Console.WriteLine("  ERR " + file + " : " + ex.Message); }
    }

    static void Export(HmiTarget hmi, PlcSoftware plc, string dir)
    {
        foreach (var sub in new[] { "screens", "templates", "tagtables", "textlists", "vbscripts", "plc" })
            Directory.CreateDirectory(Path.Combine(dir, sub));

        ForScreens(hmi.ScreenFolder, "", (s, p) =>
            TryExport(s.Export, Path.Combine(dir, "screens", Safe(s.Name) + ".xml")));
        foreach (ScreenTemplate t in hmi.ScreenTemplateFolder.ScreenTemplates)
            TryExport(t.Export, Path.Combine(dir, "templates", Safe(t.Name) + ".xml"));
        try { TryExport(hmi.ScreenGlobalElements.Export, Path.Combine(dir, "templates", "_GlobalScreen.xml")); }
        catch (Exception ex) { Console.WriteLine("  (GlobalScreen) " + ex.Message); }
        ForTagTables(hmi.TagFolder, "", (t, p) =>
            TryExport(t.Export, Path.Combine(dir, "tagtables", Safe(t.Name) + ".xml")));
        foreach (TextList t in hmi.TextLists)
            TryExport(t.Export, Path.Combine(dir, "textlists", Safe(t.Name) + ".xml"));
        foreach (VBScript v in hmi.VBScriptFolder.VBScripts)
            TryExport(v.Export, Path.Combine(dir, "vbscripts", Safe(v.Name) + ".xml"));

        if (plc != null)
        {
            var wanted = new[] { "DB_SCADA", "DB_ASRS" };
            foreach (var b in AllBlocks(plc.BlockGroup))
                if (wanted.Contains(b.Name))
                    TryExport(b.Export, Path.Combine(dir, "plc", Safe(b.Name) + ".xml"));
            foreach (Siemens.Engineering.SW.Tags.PlcTagTable tt in plc.TagTableGroup.TagTables)
                TryExport(tt.Export, Path.Combine(dir, "plc", "TagTable_" + Safe(tt.Name) + ".xml"));
        }
        Console.WriteLine("Xong. Thu muc: " + dir);
    }

    static IEnumerable<PlcBlock> AllBlocks(PlcBlockGroup g)
    {
        foreach (PlcBlock b in g.Blocks) yield return b;
        foreach (PlcBlockUserGroup sg in g.Groups)
            foreach (var b in AllBlocks(sg)) yield return b;
    }

    // ------------------------------------------------------------------
    static void Backup(Project project)
    {
        string dir = project.Path.Directory.Parent.FullName;   // thu muc chua thu muc project
        string name = "ASRS_backup_truoc_import_HMI_" + DateTime.Now.ToString("yyyyMMdd_HHmmss");
        Console.WriteLine("Sao luu project -> " + Path.Combine(dir, name + ".zap17"));
        project.Archive(new DirectoryInfo(dir), name + ".zap17", ProjectArchivationMode.Compressed);
    }

    static void PrintMsgs(Siemens.Engineering.Compiler.CompilerResultMessageComposition msgs, string ind, bool all)
    {
        foreach (Siemens.Engineering.Compiler.CompilerResultMessage m in msgs)
        {
            bool show = all || m.State != Siemens.Engineering.Compiler.CompilerResultState.Success;
            if (show) Console.WriteLine(ind + "[" + m.State + "] " + m.Path + " : " + m.Description);
            PrintMsgs(m.Messages, ind + "  ", all);
        }
    }

    static Action SaveEach;

    static int ImportDir(string dir, string sub, Action<FileInfo> imp)
    {
        string d = Path.Combine(dir, sub);
        if (!Directory.Exists(d)) return 0;
        int err = 0;
        foreach (var f in Directory.GetFiles(d, "*.xml").OrderBy(x => x))
        {
            try
            {
                imp(new FileInfo(f)); Console.WriteLine("  OK  " + sub + "/" + Path.GetFileName(f));
                if (SaveEach != null) { SaveEach(); Console.WriteLine("      (da luu)"); }
            }
            catch (Exception ex)
            {
                err++;
                Console.ForegroundColor = ConsoleColor.Red;
                Console.WriteLine("  ERR " + sub + "/" + Path.GetFileName(f) + " : " + ex.Message);
                Console.ResetColor();
                var inner = ex.InnerException;
                while (inner != null) { Console.WriteLine("      -> " + inner.Message); inner = inner.InnerException; }
            }
        }
        return err;
    }

    static int Import(Func<HmiTarget> get, string dir)
    {
        Console.WriteLine("Import tu: " + dir);
        int err = 0;
        err += ImportDir(dir, "textlists", f => get().TextLists.Import(f, ImportOptions.Override));
        err += ImportDir(dir, "tagtables", f => get().TagFolder.TagTables.Import(f, ImportOptions.Override));
        err += ImportDir(dir, "vbscripts", f => get().VBScriptFolder.VBScripts.Import(f, ImportOptions.Override));
        err += ImportDir(dir, "templates", f => get().ScreenTemplateFolder.ScreenTemplates.Import(f, ImportOptions.Override));
        err += ImportDir(dir, "screens", f => get().ScreenFolder.Screens.Import(f, ImportOptions.Override));
        Console.WriteLine(err == 0 ? "Import thanh cong." : ("Import co " + err + " loi."));
        return err;
    }
}
