# -*- coding: utf-8 -*-
"""
Sinh XML (TIA Portal V17 Openness, WinCC RT Advanced) cho HMI kho AS/RS:
  generated/tagtables/ASRS_Tags.xml   - HMI tag cho DB_ASRS + I/O
  generated/textlists/*.xml           - text list
  generated/screens/*.xml             - 6 man hinh 1024x768
Chay:  python gen_hmi.py   roi   AsrsHmiTool.exe import generated
"""
import os
import xml.etree.ElementTree as ET

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated")
W, H = 1024, 768
CULTURE = "en-US"
FONT = "Tahoma"
CYCLE = "500 ms"
CONN = "HMI_Connection_1"

# ---------------------------------------------------------------- mau
C = dict(
    bg=(223, 228, 234), panel=(255, 255, 255), ink=(29, 39, 51), muted=(93, 107, 122),
    line=(195, 204, 214), head=(36, 52, 71), head2=(47, 69, 96), accent=(31, 111, 178),
    ok=(46, 158, 91), warn=(224, 162, 27), err=(208, 57, 62), empty=(238, 241, 244),
    a=(53, 169, 107), c=(61, 127, 209), res=(241, 194, 50), bad=(208, 57, 62),
    io=(244, 247, 250), lampoff=(201, 209, 217), lampon=(56, 193, 114), purple=(107, 79, 179),
    orange=(255, 122, 0), white=(255, 255, 255), navtxt=(219, 230, 241), navbd=(66, 89, 122),
    actbg=(227, 241, 255), okbg=(246, 255, 248), errbg=(255, 245, 245), btn=(236, 240, 244),
    btnbd=(159, 176, 193),
)


try:
    from PIL import ImageFont as _IF
except ImportError:
    _IF = None
_FC = {}


def wrap(text, width, size, bold):
    """Ngat dong theo do rong thuc cua Tahoma (WinCC TextField khong tu xuong dong)."""
    if _IF is None:
        return text
    key = (size, bold)
    if key not in _FC:
        _FC[key] = _IF.truetype("C:/Windows/Fonts/tahomabd.ttf" if bold else "C:/Windows/Fonts/tahoma.ttf", size)
    f = _FC[key]
    out = []
    for para in text.split("\n"):
        line = ""
        for wd in para.split(" "):
            cand = (line + " " + wd) if line else wd
            if f.getlength(cand) * 1.06 <= width or not line:
                line = cand
            else:
                out.append(line)
                line = wd
        out.append(line)
    return "\n".join(out)


def col(c):
    return "%d, %d, %d" % c


# ---------------------------------------------------------------- XML core
class Doc:
    def __init__(self):
        self.n = 0

    def nid(self):
        s = "%X" % self.n
        self.n += 1
        return s

    def el(self, parent, tag, comp=None, attrs=None):
        e = ET.SubElement(parent, tag) if parent is not None else ET.Element(tag)
        e.set("ID", self.nid())
        if comp:
            e.set("CompositionName", comp)
        if attrs:
            al = ET.SubElement(e, "AttributeList")
            for k, v in attrs.items():
                x = ET.SubElement(al, k)
                if isinstance(v, tuple):
                    v = col(v)
                if isinstance(v, bool):
                    v = "true" if v else "false"
                x.text = str(v)
        return e


def sub(e, tag):
    x = e.find(tag)
    if x is None:
        x = ET.SubElement(e, tag)
    return x


def link(e, kind, name):
    ll = sub(e, "LinkList")
    x = ET.SubElement(ll, kind)
    x.set("TargetID", "@OpenLink")
    ET.SubElement(x, "Name").text = name
    return x


def mtext(doc, parent, comp, text):
    ol = sub(parent, "ObjectList")
    m = doc.el(ol, "MultilingualText", comp)
    item = doc.el(sub(m, "ObjectList"), "MultilingualTextItem", "Items",
                  {"Culture": CULTURE})
    t = ET.SubElement(item.find("AttributeList"), "Text")
    if text is None:
        return
    body = ET.SubElement(t, "body")
    p = ET.SubElement(body, "p")
    lines = [l for l in text.split("\n") if l.strip()]
    p.text = lines[0] if lines else ""
    for line in lines[1:]:
        br = ET.SubElement(p, "br")
        br.tail = line


def font(doc, parent, size, bold=False, comp="Font"):
    ol = sub(parent, "ObjectList")
    f = doc.el(ol, "Hmi.Globalization.MultiLingualFont", comp)
    doc.el(sub(f, "ObjectList"), "Hmi.Globalization.FontItem", "Items",
           {"Culture": CULTURE, "FontFamily": FONT, "FontSize": size,
            "FontStyle": "Bold" if bold else "Regular"})


def write(path, root):
    d = ET.Element("Document")
    ET.SubElement(d, "Engineering").set("version", "V17")
    d.append(root)
    ET.indent(d, "  ")
    for t in d.iter("Text"):          # khong de khoang trang ben trong <body><p>
        for x in t.iter():
            if x.tag in ("body", "p"):
                if x.tag == "body":
                    x.text = None
                x.tail = None
        t.text = None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b'<?xml version="1.0" encoding="utf-8"?>\n')
        f.write(ET.tostring(d, encoding="utf-8"))


# ---------------------------------------------------------------- HMI tags
# (ten HMI tag, PLC tag, kieu PLC)
TAGS = []


def T(plc, dtype, name=None):
    if name is None:
        name = plc.replace(".", "_").replace("[", "{").replace("]", "}")
    TAGS.append((name, plc, dtype))
    return name


ASRS = {}
for path, dt in [
    ("Cfg.Pos_IO", "DInt"), ("Cfg.Infeed_Side", "Int"), ("Cfg.Outfeed_Side", "Int"),
    ("Cfg.Pitch_X", "Real"), ("Cfg.Pitch_Z", "Real"), ("Cfg.T_Col", "Real"), ("Cfg.T_Lvl", "Real"),
    ("Cfg.ZoneA_Cost", "Real"), ("Cfg.Code_Fast", "DInt"), ("Cfg.EStop_NC", "Bool"),
    ("Cfg.Use_Selector", "Bool"), ("Cfg.T_Settle", "Time"), ("Cfg.T_MoveStart", "Time"),
    ("Cfg.T_MoveMax", "Time"), ("Cfg.T_Fork", "Time"), ("Cfg.T_Lift", "Time"), ("Cfg.T_Emit", "Time"),
    ("Cfg.T_EmitWait", "Time"), ("Cfg.T_InStop", "Time"), ("Cfg.T_OutRun", "Time"),
    ("Cfg.T_Congest_In", "Time"), ("Cfg.T_Congest_Out", "Time"),
    ("Strategy_Sel", "Int"), ("Dual_Cycle", "Bool"),
    ("Scn.Enable", "Bool"), ("Scn.Import_Target", "Int"), ("Scn.Export_Target", "Int"),
    ("Scn.Export_Start_After", "Int"), ("Scn.Export_Period", "Time"), ("Scn.Pct_Fast", "Int"),
    ("Scn.Seed", "DInt"), ("Scn.Imports_Created", "Int"), ("Scn.Exports_Created", "Int"),
    ("Cmd.Export_Fast", "Bool"), ("Cmd.Export_Slow", "Bool"), ("Cmd.Ack", "Bool"),
    ("Cmd.Abort_Job", "Bool"), ("Cmd.Reset_KPI", "Bool"), ("Cmd.Clear_Stock", "Bool"),
    ("KPI.Jobs_Done", "Int"), ("KPI.Cycle_Last_s", "Real"), ("KPI.Cycle_Avg_s", "Real"),
    ("KPI.Cycle_Min_s", "Real"), ("KPI.Cycle_Max_s", "Real"), ("KPI.Wait_Avg_s", "Real"),
    ("KPI.Dist_Per_Job_m", "Real"), ("KPI.Throughput_h", "Real"), ("KPI.Crane_Util_Pct", "Real"),
    ("KPI.Availability_Pct", "Real"), ("KPI.Runtime_s", "Real"), ("KPI.Alarm_Count", "Int"),
    ("KPI.MTTR_s", "Real"), ("KPI.Stock_Fast", "Int"), ("KPI.Stock_Slow", "Int"),
    ("KPI.Free_Cells", "Int"), ("KPI.Fill_Left_Pct", "Int"), ("KPI.Fill_Right_Pct", "Int"),
    ("KPI.Fill_ZoneA_Pct", "Int"),
    ("Sts.Running", "Bool"), ("Sts.Auto", "Bool"), ("Sts.EStop", "Bool"), ("Sts.Crane_State", "Int"),
    ("Sts.Crane_Fault", "Bool"), ("Sts.Crane_Carrying", "Bool"), ("Sts.Cur_Col", "Int"),
    ("Sts.Cur_Lvl", "Int"), ("Sts.Target_Pos", "DInt"), ("Sts.Infeed_Code", "DInt"),
    ("Sts.Infeed_Pending", "Bool"), ("Sts.Infeed_Present", "Bool"), ("Sts.Outfeed_Busy", "Bool"),
    ("Sts.Out_Congest", "Bool"), ("Sts.Queue_Count", "Int"), ("Sts.Full", "Bool"),
    ("Sts.Paused", "Bool"), ("Sts.Stopping", "Bool"), ("Cmd.Pause", "Bool"), ("Cmd.Resume", "Bool"),
]:
    ASRS[path] = T("DB_ASRS." + path, dt)

IO = {}
for plc, dt in [
    ("Crane_X", "Bool"), ("Crane_Z", "Bool"), ("Crane_Left_Limit", "Bool"),
    ("Crane_Right_Limit", "Bool"), ("Crane_Middle_Limit", "Bool"), ("Crane_Lift", "Bool"),
    ("Crane_Left", "Bool"), ("Crane_Right", "Bool"), ("Loading_Conveyor_0", "Bool"),
    ("Loading_Conveyor_1", "Bool"), ("Diffuse_Sensor_0", "Bool"), ("Diffuse_Sensor_1", "Bool"),
    ("Diffuse_Sensor_2", "Bool"), ("Diffuse_Sensor_3", "Bool"), ("Emitter", "Bool"),
    ("Remover", "Bool"), ("Emergency_Stop", "Bool"), ("Crane_Position", "DInt"),
]:
    IO[plc] = T(plc, dt, "IO_" + plc)

# Tag DB_SCADA: dung lai HMI tag co san trong Default tag table
S = {k: "DB_SCADA_" + k for k in [
    "HMI_START", "HMI_STOP", "HMI_RESET", "FILL_PERCENT", "COUNT_IMPORT", "COUNT_EXPORT",
    "Alarms_Word", "Axis_X_Actual", "Axis_Z_Actual", "Queue_Status", "Total_Distance",
    "Cycle_Time", "Mode_Auto_Manual", "Current_Task", "Manual_Cell_Index",
    "Manual_Rack_Select", "Manual_Store_Cmd"]}


def rack_tag(side, n):
    return "DB_SCADA_RACK_%s{%d}" % ("LEFT" if side == 0 else "RIGHT", n)


HMI_TYPE = {"Bool": ("Bool", 1), "Int": ("Int", 2), "DInt": ("DInt", 4), "Real": ("Real", 4),
            "Time": ("DInt", 4), "Word": ("UInt", 2)}


# Tag them sau: de bang rieng, khong ghi de ASRS_Tags (data log / trend dang dung cac tag do)
NEW_TAGS = ("DB_ASRS_Sts_Paused", "DB_ASRS_Sts_Stopping", "DB_ASRS_Cmd_Pause", "DB_ASRS_Cmd_Resume")


def gen_tagtable(table="ASRS_Tags", new=False):
    doc = Doc()
    root = doc.el(None, "Hmi.Tag.TagTable", None, {"Name": table})
    ol = sub(root, "ObjectList")
    for name, plc, dt in TAGS:
        if (name in NEW_TAGS) != new:
            continue
        hdt, ln = HMI_TYPE[dt]
        t = doc.el(ol, "Hmi.Tag.Tag", "Tags", {
            "AcquisitionTriggerMode": "Visible", "AddressAccessMode": "Symbolic",
            "Coding": "IEEE754Float" if dt == "Real" else "Binary", "Length": ln, "Name": name})
        link(t, "AcquisitionCycle", CYCLE)
        link(t, "Connection", CONN)
        link(t, "ControllerTag", plc)
        link(t, "DataType", dt)
        link(t, "HmiDataType", hdt)
    write(os.path.join(OUT, "tagtables", table + ".xml"), root)


# ---------------------------------------------------------------- text lists
TEXTLISTS = {
    "TL_BuocCrane": [(0, "Sẵn sàng"), (20, "Đi tới điểm lấy"), (21, "Càng ra (lấy)"),
                     (22, "Nâng hàng"), (23, "Thu càng (lấy)"), (30, "Đi tới điểm đặt"),
                     (31, "Chờ trạm xuất"), (32, "Càng ra (đặt)"), (33, "Hạ hàng"),
                     (34, "Thu càng (đặt)"), (40, "Hoàn thành"), (50, "Về trạm I/O"), (90, "LỖI – chờ xác nhận")],
    "TL_ChienLuoc": [(1, "1 – Ngẫu nhiên"), (2, "2 – Ô gần nhất"), (3, "3 – Phân vùng ABC")],
    "TL_BatTat": [(0, "TẮT"), (1, "BẬT")],
    "TL_CoKhong": [(0, "KHÔNG"), (1, "CÓ")],
    "TL_TraiPhai": [(0, "0 – Trái"), (1, "1 – Phải")],
}


def gen_textlists():
    for name, entries in TEXTLISTS.items():
        doc = Doc()
        root = doc.el(None, "Hmi.TextGraphicList.TextList", None,
                      {"ListRange": "Decimal", "Name": name})
        ol = sub(root, "ObjectList")
        for v, txt in entries:
            e = doc.el(ol, "Hmi.TextGraphicList.TextListEntry", "Entries",
                       {"DefaultEntry": False, "From": v, "To": v})
            mtext(doc, e, "Text", txt)
        write(os.path.join(OUT, "textlists", name + ".xml"), root)


# ---------------------------------------------------------------- screen builder
class Screen:
    def __init__(self, name, number):
        self.doc = Doc()
        self.root = self.doc.el(None, "Hmi.Screen.Screen", None,
                                {"BackColor": C["bg"], "Name": name, "Number": number})
        layer = self.doc.el(sub(self.root, "ObjectList"), "Hmi.Screen.ScreenLayer", "Layers",
                            {"Index": 0})
        self.items = sub(layer, "ObjectList")
        self.cnt = {}
        self.name = name

    def oname(self, prefix):
        self.cnt[prefix] = self.cnt.get(prefix, 0) + 1
        return "%s_%d" % (prefix, self.cnt[prefix])

    def item(self, typ, prefix, x, y, w, h, attrs):
        a = {"Height": int(h), "Left": int(x), "ObjectName": self.oname(prefix), "Top": int(y),
             "Width": int(w), "UseDesignColorSchema": False}
        a.update(attrs)
        return self.doc.el(self.items, typ, "ScreenItems", dict(sorted(a.items())))

    # ---------- animations
    def anim_range(self, e, tag, ranges):
        """ranges: [(lo, hi, back, fore)]"""
        d = self.doc
        an = d.el(sub(e, "ObjectList"), "Hmi.Dynamic.RangeAppearanceAnimation", "Animations",
                  {"Name": "RangeAppearanceAnimation"})
        tr = d.el(sub(an, "ObjectList"), "Hmi.Dynamic.TagElementTrigger", "RangeTag")
        link(tr, "Tag", tag)
        for lo, hi, back, fore in ranges:
            d.el(an.find("ObjectList"), "Hmi.Dynamic.Range", "RangeValues",
                 {"BackColor": back, "FlashingType": "No", "ForeColor": fore,
                  "LowerLimit": lo, "UpperLimit": hi})

    def anim_bitvis(self, e, tag, bit=0, visible=True):
        d = self.doc
        an = d.el(sub(e, "ObjectList"), "Hmi.Dynamic.SingleBitVisibilityAnimation", "Animations",
                  {"BitPosition": bit, "Name": "VisibilityAnimation", "Visible": visible})
        tr = d.el(sub(an, "ObjectList"), "Hmi.Dynamic.TagElementTrigger", "VisibilityTag")
        link(tr, "Tag", tag)

    def anim_move(self, e, kind, tag, r0, r1, x0, y0, x1, y1):
        d = self.doc
        an = d.el(sub(e, "ObjectList"), "Hmi.Dynamic.%sMovementAnimation" % kind, "Animations",
                  {"Name": "%sMovement" % kind, "RangeEnd": r1, "RangeStart": r0,
                   "XPosEnd": int(x1), "XPosStart": int(x0), "YPosEnd": int(y1), "YPosStart": int(y0)})
        tr = d.el(sub(an, "ObjectList"), "Hmi.Dynamic.TagElementTrigger", "MovementTag")
        link(tr, "Tag", tag)

    def prop_tag(self, e, tag):
        d = self.doc
        p = d.el(sub(e, "ObjectList"), "Hmi.Screen.Property", "Properties", {"Name": "ProcessValue"})
        dyn = d.el(sub(p, "ObjectList"), "Hmi.Dynamic.TagConnectionDynamic", "Dynamic",
                   {"Indirect": False})
        link(dyn, "Tag", tag)

    def event(self, e, evname, funcs):
        """funcs: [(func_name, [(param, tag_or_None, value_or_None)])]"""
        d = self.doc
        ev = d.el(sub(e, "ObjectList"), "Hmi.Event.Event", "Events", {"Name": evname})
        h = d.el(sub(ev, "ObjectList"), "Hmi.Event.FunctionListEventHandler", "EventHandler")
        for fname, params in funcs:
            fe = d.el(sub(h, "ObjectList"), "Hmi.Event.FunctionListEntry", "FunctionListEntries",
                      {"Name": fname, "Type": "SystemFunction"})
            for pname, linkname, value in params:
                if linkname is not None:
                    p = d.el(sub(fe, "ObjectList"), "Hmi.Event.FunctionListEntryParameter",
                             "Parameters", {"Name": pname})
                    link(p, "Value", linkname)
                else:
                    p = d.el(sub(fe, "ObjectList"), "Hmi.Event.FunctionListEntryParameter",
                             "Parameters", {"Name": pname})
                    v = ET.SubElement(p.find("AttributeList"), "Value")
                    v.set("Type", "System.Int32")
                    v.text = str(value)

    # ---------- primitives
    def rect(self, x, y, w, h, back=C["panel"], border=C["line"], bw=1, fill=True, edge="Solid",
             radius=0):
        return self.item("Hmi.Screen.Rectangle", "Rect", x, y, w, h, {
            "BackColor": back, "BackFillStyle": "Solid" if fill else "Transparent",
            "BorderColor": border, "BorderWidth": bw, "EdgeStyle": edge,
            "RoundCornerHeight": radius, "RoundCornerWidth": radius})

    def text(self, x, y, w, h, txt, size=12, bold=False, color=C["ink"], align="Left",
             back=None, border=None, valign="Middle"):
        e = self.item("Hmi.Screen.TextField", "Text", x, y, w, h, {
            "BackColor": back or C["white"], "BackFillStyle": "Solid" if back else "Transparent",
            "BorderColor": border or C["line"], "BorderWidth": 1 if border else 0,
            "EdgeStyle": "Solid",
            "FitToLargest": False, "ForeColor": color, "HorizontalAlignment": align,
            "VerticalAlignment": valign, "LeftMargin": 2, "RightMargin": 2, "TopMargin": 0,
            "BottomMargin": 0})
        font(self.doc, e, size, bold)
        mtext(self.doc, e, "Text", wrap(txt, w - 6, size, bold))
        return e

    def io(self, x, y, w, h, tag, kind="int", mode="Output", size=13, digits=5, dec=0,
           align="Right", lo=None, hi=None):
        if kind == "str":
            attrs = {"DataFormat": "String", "FieldLength": 50, "FormatPattern": "?" * 50}
        else:
            pat = ("s" if kind != "real" else "") + "9" * digits
            if dec:
                pat = "9" * digits + "." + "9" * dec
            attrs = {"DataFormat": "Decimal", "FieldLength": len(pat), "FormatPattern": pat}
        inp = mode != "Output"
        attrs.update({
            "BackColor": C["white"] if inp else C["io"], "BackFillStyle": "Solid",
            "BorderColor": C["accent"] if inp else C["line"], "BorderWidth": 1,
            "EdgeStyle": "Solid", "ForeColor": C["ink"], "HorizontalAlignment": align,
            "VerticalAlignment": "Middle", "Mode": mode, "LeftMargin": 4, "RightMargin": 4,
            "TopMargin": 0, "BottomMargin": 0, "CornerRadius": 0})
        e = self.item("Hmi.Screen.IOField", "IO", x, y, w, h, attrs)
        font(self.doc, e, size, False)
        self.prop_tag(e, tag)
        return e

    def sym(self, x, y, w, h, tag, textlist, mode="Output", size=12, bold=False,
            back=C["io"], color=C["ink"], align="Left"):
        inp = mode != "Output"
        e = self.item("Hmi.Screen.SymbolicIOField", "Sym", x, y, w, h, {
            "BackColor": C["white"] if inp else back, "BackFillStyle": "Solid",
            "BorderColor": C["accent"] if inp else C["line"], "BorderWidth": 1, "EdgeStyle": "Solid",
            "ForeColor": color, "HorizontalAlignment": align, "VerticalAlignment": "Middle",
            "Mode": mode, "ShowDropDownButton": inp, "CornerRadius": 0})
        link(e, "TextList", textlist)
        font(self.doc, e, size, bold)
        self.prop_tag(e, tag)
        return e

    def button(self, x, y, w, h, txt, back=C["btn"], fore=C["ink"], border=C["btnbd"], size=12,
               events=None):
        e = self.item("Hmi.Screen.Button", "Btn", x, y, w, h, {
            "BackColor": back, "BackFillStyle": "Solid", "BorderColor": border,
            "BorderWidth": 1, "CornerRadius": 3, "EdgeStyle": "Solid", "ForeColor": fore,
            "HorizontalAlignment": "Center", "VerticalAlignment": "Middle", "Mode": "Text"})
        for evname, funcs in (events or []):
            self.event(e, evname, funcs)
        font(self.doc, e, size, True)
        mtext(self.doc, e, "TextOff", txt)
        mtext(self.doc, e, "TextOn", txt)
        return e

    def circle(self, x, y, d, back=C["lampoff"]):
        return self.item("Hmi.Screen.Circle", "Lamp", x, y, d, d, {
            "BackColor": back, "BackFillStyle": "Solid", "BorderColor": (109, 122, 135),
            "BorderWidth": 1, "EdgeStyle": "Solid", "Radius": d // 2})

    def bar(self, x, y, w, h, tag, color=C["accent"]):
        e = self.item("Hmi.Screen.Bar", "Bar", x, y, w, h, {
            "BackColor": (229, 234, 239), "BarBackColor": (229, 234, 239), "BarOrientation": "Right",
            "BorderColor": C["line"], "BorderWidth": 1, "EdgeStyle": "Solid",
            "ForeColor": color, "MaximumValue": 100, "MinimumValue": 0, "ShowScale": False,
            "ShowProcessValue": False, "ShowLimitMarkers": False, "ShowLimitLines": False,
            "ShowLimitRanges": False, "SegmentColoring": "Entire", "RangeNormalColor": color})
        font(self.doc, e, 9, False)
        self.prop_tag(e, tag)
        return e

    # ---------- composites
    def lamp(self, x, y, tag, label, on=C["lampon"], d=14, size=12, w=None, bit=None):
        e = self.circle(x, y + 2, d)
        self.anim_range(e, tag, [(0, 0, C["lampoff"], C["ink"]), (1, 1, on, C["ink"])])
        self.text(x + d + 4, y, w or (8 * len(label) + 10), d + 4, label, size)
        return e

    def panel(self, x, y, w, h, title):
        self.rect(x, y, w, h, C["panel"], C["line"])
        if title:
            self.text(x + 10, y + 6, w - 20, 20, title.upper(), 12, True, C["head2"])
            self.rect(x + 10, y + 28, w - 20, 1, C["line"], C["line"], 0)

    def hint(self, x, y, w, txt):
        self.text(x, y, w, 14, txt, 8, False, (138, 151, 166))

    def label_io(self, x, y, label, tag, lw=150, iw=90, **kw):
        self.text(x, y, lw, 26, label, 12, False, C["muted"])
        return self.io(x + lw, y, iw, 26, tag, **kw)

    def cmd_button(self, x, y, w, h, txt, tag, style="normal", func="SetBit", size=12):
        sty = {"normal": (C["btn"], C["ink"], C["btnbd"]),
               "g": (C["ok"], C["white"], (37, 125, 72)),
               "r": (C["err"], C["white"], (158, 43, 46)),
               "b": (C["accent"], C["white"], (26, 92, 148)),
               "y": ((240, 190, 60), C["ink"], (184, 133, 26))}[style]
        if func == "SetBitWhileKeyPressed":
            ev = [("Press", [(func, [("Tag", tag, None), ("Bit", None, 0)])])]
        else:
            ev = [("Press", [(func, [("Tag", tag, None)])])]
        return self.button(x, y, w, h, txt, *sty, size=size, events=ev)

    def save(self):
        write(os.path.join(OUT, "screens", self.name + ".xml"), self.root)


# ---------------------------------------------------------------- khung chung
SCREENS = [("ASRS_1_TongQuan", "Tổng quan"), ("ASRS_2_BanDoKho", "Bản đồ kho"),
           ("ASRS_3_DieuKhien", "Điều khiển"), ("ASRS_4_KPI", "KPI & Thí nghiệm"),
           ("ASRS_5_CauHinh", "Cấu hình"), ("ASRS_6_Alarm", "Alarm")]

ALARMS = ["Kẹt ngàm", "Truyền động", "Vị trí", "Tắc nghẽn I/O", "Xung đột", "Kho đầy",
          "E-Stop", "Mã hàng"]

TOP, BOT = 56, 736   # vung than man hinh


def frame(s, active):
    # header
    s.rect(0, 0, W, 50, C["head"], C["head"], 0)
    s.text(6, 5, 170, 22, "KHO TỰ ĐỘNG AS/RS", 13, True, C["white"])
    s.text(8, 28, 170, 16, "SCADA – Đề 23", 9, False, (185, 199, 214))
    x = 178
    for i, (scr, title) in enumerate(SCREENS):
        on = i == active
        s.button(x, 9, 94, 32, title,
                 C["accent"] if on else C["head2"], C["white"] if on else C["navtxt"],
                 (75, 147, 211) if on else C["navbd"], 10,
                 events=[("Click", [("ActivateScreen", [("Screen name", scr, None),
                                                         ("Object number", None, 0)])])])
        x += 98
    # trang thai chay
    e = s.text(770, 13, 96, 24, "ĐANG CHẠY", 11, True, C["white"], "Center", C["ok"])
    s.anim_bitvis(e, ASRS["Sts.Running"], 0, True)
    e = s.text(770, 13, 96, 24, "ĐÃ DỪNG", 11, True, C["white"], "Center", (120, 130, 140))
    s.anim_bitvis(e, ASRS["Sts.Running"], 0, False)
    # chong len tren ĐANG CHẠY
    e = s.text(770, 13, 96, 24, "ĐANG DỪNG…", 11, True, C["white"], "Center", C["orange"])
    s.anim_bitvis(e, ASRS["Sts.Stopping"], 0, True)
    e = s.text(770, 13, 96, 24, "TẠM DỪNG", 11, True, C["ink"], "Center", C["res"])
    s.anim_bitvis(e, ASRS["Sts.Paused"], 0, True)
    e = s.text(872, 13, 70, 24, "AUTO", 11, True, C["white"], "Center", C["purple"])
    s.anim_bitvis(e, ASRS["Sts.Auto"], 0, True)
    e = s.text(872, 13, 70, 24, "MANUAL", 11, True, C["ink"], "Center", C["res"])
    s.anim_bitvis(e, ASRS["Sts.Auto"], 0, False)
    e = s.text(948, 13, 70, 24, "E-STOP", 11, True, C["white"], "Center", C["err"])
    s.anim_bitvis(e, ASRS["Sts.EStop"], 0, True)
    # footer canh bao
    f = s.rect(0, BOT + 2, W, H - BOT - 2, C["okbg"], C["ok"], 1)
    s.anim_range(f, S["Alarms_Word"], [(0, 0, C["okbg"], C["ok"]), (1, 65535, C["errbg"], C["err"])])
    s.text(6, BOT + 6, 92, 22, "CẢNH BÁO:", 11, True, C["ink"])
    cw = 115
    for b, name in enumerate(ALARMS):
        cx = 98 + b * cw
        s.text(cx, BOT + 6, cw - 4, 22, name, 10, False, (150, 160, 170), "Center", (236, 239, 242))
        e = s.text(cx, BOT + 6, cw - 4, 22, name, 10, True, C["white"], "Center",
                   C["warn"] if b in (4, 5, 7) else C["err"])
        s.anim_bitvis(e, S["Alarms_Word"], b, True)


# ---------------------------------------------------------------- 1. TONG QUAN
def screen1():
    s = Screen(SCREENS[0][0], 11)
    frame(s, 0)
    # --- Van hanh
    x, y, w, h = 8, TOP + 4, 248, 450
    s.panel(x, y, w, h, "Vận hành")
    s.cmd_button(x + 12, y + 40, 108, 40, "START", S["HMI_START"], "g", "SetBitWhileKeyPressed", 14)
    s.cmd_button(x + 128, y + 40, 108, 40, "STOP", S["HMI_STOP"], "r", "SetBitWhileKeyPressed", 14)
    b = s.cmd_button(x + 12, y + 86, 108, 34, "TẠM DỪNG", ASRS["Cmd.Pause"], "normal", "SetBit")
    s.anim_range(b, ASRS["Sts.Paused"], [(0, 0, C["btn"], C["ink"]), (1, 1, C["res"], C["ink"])])
    s.cmd_button(x + 128, y + 86, 108, 34, "TIẾP TỤC", ASRS["Cmd.Resume"], "b", "SetBit")
    s.cmd_button(x + 12, y + 126, 224, 30, "RESET FIO (giữ 2 giây)", S["HMI_RESET"], "y", "SetBitWhileKeyPressed")
    s.text(x + 12, y + 166, 70, 30, "Chế độ", 12, False, C["muted"])
    b = s.cmd_button(x + 80, y + 166, 76, 30, "AUTO", S["Mode_Auto_Manual"], "normal", "SetBit")
    s.anim_range(b, S["Mode_Auto_Manual"], [(0, 0, C["btn"], C["ink"]), (1, 1, C["accent"], C["white"])])
    b = s.cmd_button(x + 158, y + 166, 80, 30, "MANUAL", S["Mode_Auto_Manual"], "normal", "ResetBit")
    s.anim_range(b, S["Mode_Auto_Manual"], [(0, 0, C["accent"], C["white"]), (1, 1, C["btn"], C["ink"])])
    s.lamp(x + 12, y + 206, ASRS["Sts.Running"], "Đang chạy", w=90)
    s.lamp(x + 130, y + 206, ASRS["Sts.EStop"], "E-Stop", C["err"], w=80)
    s.lamp(x + 12, y + 232, ASRS["Sts.Crane_Fault"], "Lỗi crane", C["err"], w=90)
    s.lamp(x + 130, y + 232, ASRS["Sts.Full"], "Kho đầy", C["warn"], w=80)
    s.cmd_button(x + 12, y + 268, 108, 34, "Xác nhận lỗi", ASRS["Cmd.Ack"], "b")
    s.cmd_button(x + 128, y + 268, 108, 34, "Huỷ lệnh lỗi", ASRS["Cmd.Abort_Job"])
    s.hint(x + 12, y + 304, 230, "Cmd.Ack / Cmd.Abort_Job (PLC tự xoá)")
    s.text(x + 12, y + 330, 120, 24, "Bước crane", 12, False, C["muted"])
    s.io(x + 150, y + 330, 86, 24, ASRS["Sts.Crane_State"], digits=3)
    s.text(x + 12, y + 360, 130, 24, "Lệnh trong hàng đợi", 12, False, C["muted"])
    s.io(x + 150, y + 360, 86, 24, ASRS["Sts.Queue_Count"], digits=3)
    s.text(x + 12, y + 390, 130, 24, "Mã hàng trạm nhập", 12, False, C["muted"])
    s.io(x + 150, y + 390, 86, 24, ASRS["Sts.Infeed_Code"], digits=6)

    # --- Dong hang & crane
    x, y, w, h = 264, TOP + 4, 496, 450
    s.panel(x, y, w, h, "Dòng hàng & crane")
    bx, by, bh = x + 10, y + 42, 96
    boxes = [("Emitter", 56), ("Vision", 64), ("TRẠM NHẬP", 74), ("STACKER CRANE", 112),
             ("TRẠM XUẤT", 74), ("Remover", 58)]
    pos = []
    for i, (t, bw) in enumerate(boxes):
        r = s.rect(bx, by, bw, bh, (248, 250, 252), C["line"])
        pos.append((bx, bw, r))
        s.text(bx + 1, by + 4, bw - 2, 18, t, 9, True, C["ink"], "Center")
        if i < len(boxes) - 1:
            s.text(bx + bw, by + bh // 2 - 9, 8, 18, "›", 12, True, C["muted"], "Center")
        bx += bw + 8
    # noi dung cac hop
    ex, ew, _ = pos[0]
    s.lamp(ex + 8, by + 30, IO["Emitter"], "Q1.2", w=40, size=9)
    vx, vw, _ = pos[1]
    s.text(vx + 4, by + 26, vw - 8, 16, "Mã hàng", 9, False, C["muted"], "Center")
    s.io(vx + 4, by + 44, vw - 8, 22, ASRS["Sts.Infeed_Code"], digits=6, size=11, align="Center")
    ix, iw, ir = pos[2]
    s.anim_range(ir, IO["Diffuse_Sensor_0"], [(0, 0, (248, 250, 252), C["ink"]), (1, 1, C["actbg"], C["ink"])])
    s.lamp(ix + 6, by + 28, IO["Diffuse_Sensor_0"], "có hàng", w=56, size=10)
    s.lamp(ix + 6, by + 50, ASRS["Sts.Infeed_Pending"], "có lệnh", C["warn"], w=56, size=10)
    s.hint(ix + 4, by + 74, iw - 6, "S0 %I1.1")
    cx, cw2, cr = pos[3]
    s.anim_range(cr, ASRS["Sts.Crane_State"], [(0, 0, (248, 250, 252), C["ink"]),
                                                 (1, 89, C["actbg"], C["ink"]),
                                                 (90, 90, (255, 226, 226), C["ink"])])
    s.sym(cx + 4, by + 26, cw2 - 8, 40, ASRS["Sts.Crane_State"], "TL_BuocCrane", size=11, bold=True,
          back=C["white"], align="Center")
    s.lamp(cx + 6, by + 72, ASRS["Sts.Crane_Carrying"], "mang hàng", w=80, size=10)
    ox, ow, orr = pos[4]
    s.anim_range(orr, IO["Diffuse_Sensor_1"], [(0, 0, (248, 250, 252), C["ink"]), (1, 1, C["actbg"], C["ink"])])
    s.lamp(ox + 6, by + 28, IO["Diffuse_Sensor_1"], "có hàng", w=54, size=10)
    s.lamp(ox + 6, by + 50, ASRS["Sts.Out_Congest"], "nghẽn", C["err"], w=54, size=10)
    s.hint(ox + 4, by + 74, ow - 6, "S1 %I1.2")
    rx, rw, _ = pos[5]
    s.lamp(rx + 8, by + 30, IO["Remover"], "Q1.3", w=40, size=9)

    yy = by + bh + 18
    s.text(x + 12, yy, 150, 26, "Kiện hàng đang xử lý", 12, False, C["muted"])
    s.io(x + 165, yy, 318, 26, S["Current_Task"], "str", align="Left")
    s.hint(x + 165, yy + 27, 300, "DB_SCADA.Current_Task")
    yy += 46
    s.text(x + 12, yy, 150, 26, "Lệnh đang chờ", 12, False, C["muted"])
    s.io(x + 165, yy, 318, 26, S["Queue_Status"], "str", align="Left")
    s.hint(x + 165, yy + 27, 300, "DB_SCADA.Queue_Status")
    yy += 46
    s.text(x + 12, yy, 150, 26, "Vị trí crane đích", 12, False, C["muted"])
    s.io(x + 165, yy, 70, 26, IO["Crane_Position"], digits=3)
    s.text(x + 245, yy, 60, 26, "Cột / tầng", 11, False, C["muted"])
    s.io(x + 310, yy, 50, 26, ASRS["Sts.Cur_Col"], digits=2)
    s.io(x + 365, yy, 50, 26, ASRS["Sts.Cur_Lvl"], digits=2)
    yy += 34
    s.text(x + 12, yy, 150, 26, "Trục X / Z thực tế", 12, False, C["muted"])
    s.io(x + 165, yy, 100, 26, S["Axis_X_Actual"], "real", digits=4, dec=2)
    s.io(x + 275, yy, 100, 26, S["Axis_Z_Actual"], "real", digits=4, dec=2)
    yy += 40
    s.lamp(x + 12, yy, IO["Crane_Left"], "Càng trái", w=80)
    s.lamp(x + 120, yy, IO["Crane_Right"], "Càng phải", w=80)
    s.lamp(x + 228, yy, IO["Crane_Lift"], "Nâng", w=60)
    s.lamp(x + 320, yy, ASRS["Sts.Crane_Carrying"], "Đang mang hàng", w=120)
    yy += 26
    s.lamp(x + 12, yy, IO["Crane_X"], "Moving-X", w=80)
    s.lamp(x + 120, yy, IO["Crane_Z"], "Moving-Z", w=80)
    s.lamp(x + 228, yy, IO["Crane_Middle_Limit"], "Càng giữa", w=80)

    # --- Muc day kho
    x, y, w, h = 768, TOP + 4, 248, 450
    s.panel(x, y, w, h, "Mức đầy kho")
    s.io(x + 12, y + 40, 110, 50, S["FILL_PERCENT"], digits=3, size=30, align="Right")
    s.text(x + 126, y + 40, 40, 50, "%", 28, True)
    s.bar(x + 12, y + 98, w - 24, 20, S["FILL_PERCENT"])
    s.hint(x + 12, y + 120, 220, "DB_SCADA.FILL_PERCENT")
    rows = [("Kệ trái (%)", ASRS["KPI.Fill_Left_Pct"]), ("Kệ phải (%)", ASRS["KPI.Fill_Right_Pct"]),
            ("Vùng A (%)", ASRS["KPI.Fill_ZoneA_Pct"]), ("Hàng A (nhanh)", ASRS["KPI.Stock_Fast"]),
            ("Hàng C (chậm)", ASRS["KPI.Stock_Slow"]), ("Ô trống", ASRS["KPI.Free_Cells"])]
    yy = y + 146
    for lab, tg in rows:
        s.label_io(x + 12, yy, lab, tg, lw=130, iw=90, digits=4)
        yy += 34
    s.text(x + 12, yy + 8, 220, 20, "Bản đồ: xem màn hình Bản đồ kho", 10, False, C["muted"])

    # --- KPI nhanh
    x, y, w, h = 8, TOP + 462, 1008, BOT - (TOP + 462) - 4
    s.panel(x, y, w, h, "KPI nhanh")
    kp = [("Tổng đơn nhập", S["COUNT_IMPORT"], "int", 0), ("Tổng đơn xuất", S["COUNT_EXPORT"], "int", 0),
          ("Chu kỳ lệnh gần nhất (s)", ASRS["KPI.Cycle_Last_s"], "real", 1),
          ("Quãng đường di chuyển (m)", S["Total_Distance"], "real", 1),
          ("Năng suất (lệnh/giờ)", ASRS["KPI.Throughput_h"], "real", 1)]
    kw = (w - 24 - 4 * 8) // 5
    for i, (lab, tg, kind, dec) in enumerate(kp):
        kx = x + 12 + i * (kw + 8)
        s.rect(kx, y + 38, kw, h - 48, (248, 250, 252), C["line"])
        s.text(kx + 8, y + 44, kw - 16, 20, lab, 11, False, C["muted"])
        e = s.io(kx + 8, y + 70, kw - 16, 54, tg, kind, digits=5, dec=dec, size=28, align="Left")
        e.find("AttributeList/BackFillStyle").text = "Transparent"
        e.find("AttributeList/BorderWidth").text = "0"
    s.save()


# ---------------------------------------------------------------- 2. BAN DO KHO
def screen2():
    s = Screen(SCREENS[1][0], 12)
    frame(s, 1)
    zone_a = lambda c, l: max(c, l - 1) <= 4     # Cfg mac dinh: IO_Col=0, IO_Lvl=1, T=1s, nguong 4s
    for side in (0, 1):
        px = 8 if side == 0 else 516
        py, pw, ph = TOP + 4, 500, 590
        s.panel(px, py, pw, ph, "Kệ trái (càng trái)" if side == 0 else "Kệ phải (càng phải)")
        gx, gy = px + 32, py + 40
        cw, ch, gap = 48, 80, 4
        for lvl in range(6, 0, -1):
            ry = gy + (6 - lvl) * (ch + gap)
            lt = s.text(px + 6, ry, 24, ch, "T%d" % lvl, 10, True, C["muted"], "Center", C["white"])
            s.anim_range(lt, ASRS["Sts.Cur_Lvl"], [(lvl, lvl, C["orange"], C["white"])])
            for c in range(1, 10):
                n = (lvl - 1) * 9 + c
                cx = gx + (c - 1) * (cw + gap)
                za = zone_a(c, lvl)
                r = s.rect(cx, ry, cw, ch, C["empty"], (120, 132, 146) if za else (182, 193, 204),
                           1, True, "Dash" if za else "Solid", 3)
                s.anim_range(r, rack_tag(side, n), [
                    (0, 0, C["empty"], C["ink"]), (1, 1, C["a"], C["ink"]), (2, 2, C["c"], C["ink"]),
                    (3, 8, C["res"], C["ink"]), (9, 9, C["bad"], C["ink"])])
                s.text(cx + 2, ry + ch - 18, cw - 4, 16, str(n), 10, True, C["ink"], "Right")
        for c in range(0, 10):
            ct = s.text(gx + (c - 1) * (cw + gap) if c else px + 6, gy + 6 * (ch + gap), cw if c else 24, 18,
                        "C%d" % c if c else "I/O", 10, True, C["muted"], "Center", C["white"])
            s.anim_range(ct, ASRS["Sts.Cur_Col"], [(c, c, C["orange"], C["white"])])
        s.hint(px + 10, py + ph - 18, 480,
               "Ô n ↔ DB_SCADA.RACK_%s[n], n = (tầng−1)×9 + cột. Cột 1 gần trạm I/O."
               % ("LEFT" if side == 0 else "RIGHT"))
    # chu thich
    y = TOP + 600
    s.panel(8, y, 1008, BOT - y - 4, None)
    items = [(C["empty"], "0 – Trống"), (C["a"], "1 – Hàng xuất nhanh (A)"), (C["c"], "2 – Hàng xuất chậm (C)"),
             (C["res"], "3 – Đang đặt chỗ"), (C["bad"], "9 – Lỗi / khoá")]
    lx = 20
    for colr, t in items:
        s.rect(lx, y + 12, 16, 16, colr, (154, 166, 178), 1)
        s.text(lx + 20, y + 10, 145, 20, t, 11)
        lx += 165
    s.rect(lx, y + 12, 16, 16, C["orange"], C["orange"], 1)
    s.text(lx + 20, y + 10, 150, 20, "Cột / tầng crane", 11)
    s.text(20, y + 38, 980, 36,
           "Nhãn cột (C1..C9, I/O) và tầng (T1..T6) tô cam theo Sts.Cur_Col / Sts.Cur_Lvl; giao điểm là ô crane đang đứng. "
           "Viền nét đứt = vùng A gần trạm I/O (theo Cfg mặc định, ngưỡng ZoneA_Cost = 4 s).", 10, False, C["muted"])
    s.save()


# ---------------------------------------------------------------- 3. DIEU KHIEN
def screen3():
    s = Screen(SCREENS[2][0], 13)
    frame(s, 2)
    x, y, w, h = 8, TOP + 4, 500, 300
    s.panel(x, y, w, h, "Lệnh tay theo ô")
    s.text(x + 12, y + 44, 130, 30, "Chọn kệ", 12, False, C["muted"])
    b = s.cmd_button(x + 150, y + 44, 100, 30, "Kệ trái", S["Manual_Rack_Select"], "normal", "ResetBit")
    s.anim_range(b, S["Manual_Rack_Select"], [(0, 0, C["accent"], C["white"]), (1, 1, C["btn"], C["ink"])])
    b = s.cmd_button(x + 252, y + 44, 100, 30, "Kệ phải", S["Manual_Rack_Select"], "normal", "SetBit")
    s.anim_range(b, S["Manual_Rack_Select"], [(0, 0, C["btn"], C["ink"]), (1, 1, C["accent"], C["white"])])
    s.hint(x + 150, y + 76, 330, "Manual_Rack_Select (FALSE = trái, TRUE = phải)")
    s.text(x + 12, y + 98, 130, 30, "Nhập số ô (1–54)", 12, False, C["muted"])
    s.io(x + 150, y + 98, 100, 30, S["Manual_Cell_Index"], mode="InOutput", digits=2, size=14)
    s.hint(x + 150, y + 130, 330, "DB_SCADA.Manual_Cell_Index")
    s.cmd_button(x + 150, y + 152, 150, 38, "Thực thi", S["Manual_Store_Cmd"], "b", "SetBit", 14)
    s.hint(x + 150, y + 192, 330, "Manual_Store_Cmd (Set bit – PLC tự xoá)")
    s.text(x + 12, y + 214, w - 24, 76,
           "Ô có hàng → tạo lệnh XUẤT ô đó.\nÔ trống + có kiện ở trạm nhập → tạo lệnh NHẬP vào ô đó.\n"
           "Trường hợp khác → alarm “Xung đột nhiệm vụ”.", 11, False, C["muted"], valign="Top")

    x = 516
    s.panel(x, y, w, h, "Tạo đơn hàng xuất")
    s.cmd_button(x + 12, y + 44, 230, 40, "Xuất 1 hàng A (nhanh)", ASRS["Cmd.Export_Fast"], "g", "SetBit", 13)
    s.cmd_button(x + 254, y + 44, 230, 40, "Xuất 1 hàng C (chậm)", ASRS["Cmd.Export_Slow"], "b", "SetBit", 13)
    s.text(x + 12, y + 92, w - 24, 36,
           "PLC tự chọn ô có hàng đúng loại gần trạm I/O nhất, đánh dấu “đặt chỗ” rồi đưa vào hàng đợi.",
           11, False, C["muted"], valign="Top")
    s.text(x + 12, y + 136, 150, 28, "Tồn kho A / C", 12, False, C["muted"])
    s.io(x + 165, y + 136, 90, 28, ASRS["KPI.Stock_Fast"], digits=3)
    s.io(x + 262, y + 136, 90, 28, ASRS["KPI.Stock_Slow"], digits=3)
    s.text(x + 12, y + 170, 150, 28, "Lệnh trong hàng đợi", 12, False, C["muted"])
    s.io(x + 165, y + 170, 90, 28, ASRS["Sts.Queue_Count"], digits=3)
    s.cmd_button(x + 12, y + 222, 180, 36, "Xoá bản đồ kho", ASRS["Cmd.Clear_Stock"], "y", "SetBit")
    s.hint(x + 12, y + 260, 470, "Cmd.Clear_Stock – chỉ dùng khi đã reset scene Factory IO")

    y2 = TOP + 312
    s.panel(8, y2, 1008, BOT - y2 - 4, "Trạng thái crane & I/O")
    s.text(20, y2 + 40, 160, 30, "Bước crane hiện tại", 12, False, C["muted"])
    s.sym(180, y2 + 40, 260, 30, ASRS["Sts.Crane_State"], "TL_BuocCrane", size=13, bold=True, back=C["white"])
    s.io(450, y2 + 40, 60, 30, ASRS["Sts.Crane_State"], digits=3)
    s.text(530, y2 + 40, 130, 30, "Vị trí đích", 12, False, C["muted"])
    s.io(640, y2 + 40, 80, 30, ASRS["Sts.Target_Pos"], digits=3)
    s.text(740, y2 + 40, 90, 30, "Cột / tầng", 12, False, C["muted"])
    s.io(830, y2 + 40, 70, 30, ASRS["Sts.Cur_Col"], digits=2)
    s.io(906, y2 + 40, 70, 30, ASRS["Sts.Cur_Lvl"], digits=2)
    # bang buoc
    steps = TEXTLISTS["TL_BuocCrane"]
    tw = (1008 - 24) // len(steps)
    for i, (v, t) in enumerate(steps):
        tx = 20 + i * tw
        r = s.rect(tx, y2 + 84, tw - 2, 56, (248, 250, 252), C["line"])
        s.anim_range(r, ASRS["Sts.Crane_State"], [(v, v, C["actbg"] if v != 90 else (255, 226, 226), C["ink"])])
        s.text(tx + 2, y2 + 86, tw - 6, 18, str(v), 11, True, C["head2"], "Center")
        s.text(tx + 2, y2 + 104, tw - 6, 34, t, 9, False, C["ink"], "Center")
    lamps1 = [("Crane_X", "Moving-X %I0.3"), ("Crane_Z", "Moving-Z %I0.4"),
              ("Crane_Left_Limit", "GH trái %I0.5"), ("Crane_Middle_Limit", "GH giữa %I0.7"),
              ("Crane_Right_Limit", "GH phải %I0.6"), ("Emergency_Stop", "E-Stop NC %I1.5")]
    lamps2 = [("Crane_Lift", "Lift %Q0.3"), ("Crane_Left", "Càng trái %Q0.4"),
              ("Crane_Right", "Càng phải %Q0.5"), ("Loading_Conveyor_0", "Băng nhập %Q0.6"),
              ("Loading_Conveyor_1", "Băng xuất %Q0.7"), ("Emitter", "Emitter %Q1.2")]
    lamps3 = [("Diffuse_Sensor_0", "S0 trạm nhập %I1.1"), ("Diffuse_Sensor_1", "S1 trạm xuất %I1.2"),
              ("Diffuse_Sensor_2", "S2 %I1.3"), ("Diffuse_Sensor_3", "S3 %I1.4"),
              ("Remover", "Remover %Q1.3")]
    for r, lst in enumerate([lamps1, lamps2, lamps3]):
        for i, (tg, lab) in enumerate(lst):
            s.lamp(20 + i * 166, y2 + 156 + r * 30, IO[tg], lab, w=146)
    s.hint(20, y2 + 250, 900, "Đèn I/O gắn trực tiếp tag PLC (bảng tag ASRS_Tags, tiền tố IO_)")
    s.save()


# ---------------------------------------------------------------- 4. KPI
def screen4():
    s = Screen(SCREENS[3][0], 14)
    frame(s, 3)
    x, y, w, h = 8, TOP + 4, 330, BOT - TOP - 8
    s.panel(x, y, w, h, "Chiến lược lưu kho")
    s.text(x + 12, y + 40, 120, 28, "Chiến lược", 12, False, C["muted"])
    s.sym(x + 130, y + 40, 188, 28, ASRS["Strategy_Sel"], "TL_ChienLuoc", "InOutput", 12, True)
    s.hint(x + 130, y + 69, 190, "DB_ASRS.Strategy_Sel (1..3)")
    s.text(x + 12, y + 86, 120, 28, "Dual command", 12, False, C["muted"])
    s.sym(x + 130, y + 86, 100, 28, ASRS["Dual_Cycle"], "TL_BatTat", "InOutput", 12, True)
    s.hint(x + 130, y + 115, 190, "DB_ASRS.Dual_Cycle")
    s.text(x + 12, y + 140, w - 24, 20, "KỊCH BẢN THỬ NGHIỆM", 12, True, C["head2"])
    s.rect(x + 12, y + 162, w - 24, 1, C["line"], C["line"], 0)
    s.text(x + 12, y + 172, 150, 26, "Bật kịch bản", 12, False, C["muted"])
    s.sym(x + 170, y + 172, 100, 26, ASRS["Scn.Enable"], "TL_BatTat", "InOutput", 12, True)
    rows = [("Số lệnh nhập", "Scn.Import_Target", 4), ("Số lệnh xuất", "Scn.Export_Target", 4),
            ("Xuất sau N lệnh nhập", "Scn.Export_Start_After", 4),
            ("Chu kỳ xuất (ms)", "Scn.Export_Period", 7),
            ("% lệnh xuất hàng A", "Scn.Pct_Fast", 3), ("Seed", "Scn.Seed", 6)]
    yy = y + 206
    for lab, k, dg in rows:
        s.text(x + 12, yy, 158, 26, lab, 12, False, C["muted"])
        s.io(x + 170, yy, 100, 26, ASRS[k], mode="InOutput", digits=dg)
        yy += 32
    s.text(x + 12, yy, 158, 26, "Đã tạo nhập / xuất", 12, False, C["muted"])
    s.io(x + 170, yy, 62, 26, ASRS["Scn.Imports_Created"], digits=4)
    s.io(x + 238, yy, 62, 26, ASRS["Scn.Exports_Created"], digits=4)
    yy += 44
    s.cmd_button(x + 12, yy, w - 24, 38, "Reset KPI – bắt đầu lượt mới", ASRS["Cmd.Reset_KPI"], "y", "SetBit", 13)
    s.hint(x + 12, yy + 40, w - 24, "DB_ASRS.Cmd.Reset_KPI")
    s.text(x + 12, yy + 62, w - 24, 90,
           "Quy trình 1 lượt: RESET FIO → Reset KPI → chọn chiến lược / Dual → bật kịch bản "
           "(60 nhập, 40 xuất, 80 % A, Seed 12345) → START → chờ đủ 100 lệnh → ghi KPI.",
           10, False, C["muted"], valign="Top")

    x, y, w = 346, TOP + 4, 670
    h = 268
    s.panel(x, y, w, h, "Bảng KPI")
    kp = [("Lệnh hoàn thành", "KPI.Jobs_Done", "int", 0), ("Năng suất (lệnh/giờ)", "KPI.Throughput_h", "real", 1),
          ("Chờ hàng đợi TB (s)", "KPI.Wait_Avg_s", "real", 1), ("Quãng đường / lệnh (m)", "KPI.Dist_Per_Job_m", "real", 2),
          ("Mức sử dụng crane (%)", "KPI.Crane_Util_Pct", "real", 1), ("Khả dụng (%)", "KPI.Availability_Pct", "real", 1),
          ("Số lỗi", "KPI.Alarm_Count", "int", 0), ("MTTR (s)", "KPI.MTTR_s", "real", 1)]
    kw, kh = (w - 24 - 3 * 8) // 4, 70
    for i, (lab, k, kind, dec) in enumerate(kp):
        kx = x + 12 + (i % 4) * (kw + 8)
        ky = y + 38 + (i // 4) * (kh + 8)
        s.rect(kx, ky, kw, kh, (248, 250, 252), C["line"])
        s.text(kx + 6, ky + 4, kw - 12, 18, lab, 10, False, C["muted"])
        e = s.io(kx + 6, ky + 24, kw - 12, 40, ASRS[k], kind, digits=5, dec=dec, size=22, align="Left")
        e.find("AttributeList/BackFillStyle").text = "Transparent"
        e.find("AttributeList/BorderWidth").text = "0"
    ky = y + 38 + 2 * (kh + 8)
    s.text(x + 12, ky, 150, 26, "Chu kỳ TB / min / max (s)", 11, False, C["muted"])
    s.io(x + 170, ky, 90, 26, ASRS["KPI.Cycle_Avg_s"], "real", digits=4, dec=1)
    s.io(x + 266, ky, 90, 26, ASRS["KPI.Cycle_Min_s"], "real", digits=4, dec=1)
    s.io(x + 362, ky, 90, 26, ASRS["KPI.Cycle_Max_s"], "real", digits=4, dec=1)
    s.text(x + 462, ky, 110, 26, "Thời gian chạy (s)", 11, False, C["muted"])
    s.io(x + 572, ky, 86, 26, ASRS["KPI.Runtime_s"], "real", digits=6, dec=0)

    y2 = y + h + 8
    s.panel(x, y2, w, BOT - y2 - 4, "Trend")
    s.rect(x + 12, y2 + 38, w - 24, BOT - y2 - 4 - 50, (250, 251, 252), C["btnbd"], 1, True, "Dash")
    s.text(x + 30, y2 + 60, w - 60, 140,
           "VÙNG ĐẶT TREND VIEW (Openness không import được Trend view)\n\n"
           "Toolbox → Controls → Trend view, kéo phủ khung này, thêm 2 trend:\n"
           "  • DB_ASRS_KPI_Cycle_Last_s  (chu kỳ lệnh, s)\n"
           "  • DB_SCADA_FILL_PERCENT  (mức đầy kho, %)\n"
           "Nguồn: Tag (cyclic 1 s) hoặc Data log để xuất CSV làm bảng KPI.",
           11, False, C["muted"], valign="Top")
    s.save()


# ---------------------------------------------------------------- 5. CAU HINH
def screen5():
    s = Screen(SCREENS[4][0], 15)
    frame(s, 4)
    cols = [
        ("Hình học & vị trí", [
            ("Vị trí trạm I/O", ["Cfg.Pos_IO"], "int", 0, "Cfg.Pos_IO (Target Position)"),
            ("Bước cột / tầng (m)", ["Cfg.Pitch_X", "Cfg.Pitch_Z"], "real", 2, "Cfg.Pitch_X / Pitch_Z"),
            ("T. cột / tầng (s)", ["Cfg.T_Col", "Cfg.T_Lvl"], "real", 1, "Cfg.T_Col / T_Lvl"),
            ("Ngưỡng vùng A (s)", ["Cfg.ZoneA_Cost"], "real", 1, "Cfg.ZoneA_Cost"),
            ("Mã Vision hàng A", ["Cfg.Code_Fast"], "int", 0, "Cfg.Code_Fast (0 = tự học)"),
        ]),
        ("Giám sát thời gian (ms)", [
            ("Ổn định khi dừng", ["Cfg.T_Settle"], "int", 0, "Cfg.T_Settle"),
            ("Chờ bắt đầu chạy", ["Cfg.T_MoveStart"], "int", 0, "→ Lỗi truyền động"),
            ("Di chuyển tối đa", ["Cfg.T_MoveMax"], "int", 0, "→ Lỗi vị trí"),
            ("Càng tối đa", ["Cfg.T_Fork"], "int", 0, "→ Kẹt ngàm gắp"),
            ("Nâng / hạ", ["Cfg.T_Lift"], "int", 0, "Cfg.T_Lift"),
            ("Nghẽn nhập / xuất", ["Cfg.T_Congest_In", "Cfg.T_Congest_Out"], "int", 0, "Cfg.T_Congest_In / Out"),
        ]),
        ("Băng tải & khác", [
            ("Xung Emitter (ms)", ["Cfg.T_Emit"], "int", 0, "Cfg.T_Emit"),
            ("Chờ Vision (ms)", ["Cfg.T_EmitWait"], "int", 0, "Cfg.T_EmitWait"),
            ("Trễ dừng băng nhập", ["Cfg.T_InStop"], "int", 0, "Cfg.T_InStop (ms)"),
            ("Băng xuất chạy thêm", ["Cfg.T_OutRun"], "int", 0, "Cfg.T_OutRun (ms)"),
        ]),
    ]
    pw = (1008 - 16) // 3
    for ci, (title, rows) in enumerate(cols):
        x, y = 8 + ci * (pw + 8), TOP + 4
        s.panel(x, y, pw, BOT - TOP - 8, title)
        yy = y + 42
        for lab, keys, kind, dec, hint in rows:
            s.text(x + 10, yy, 140, 26, lab, 12, False, C["muted"])
            iw = 80 if len(keys) == 2 else 120
            for j, k in enumerate(keys):
                dg = 7 if kind == "int" else 4
                s.io(x + 150 + j * (iw + 6), yy, iw, 26, ASRS[k], kind, mode="InOutput", digits=dg, dec=dec)
            s.hint(x + 150, yy + 27, pw - 160, hint)
            yy += 52
        if ci == 0:
            s.text(x + 10, yy, 140, 26, "Càng trạm nhập", 12, False, C["muted"])
            s.sym(x + 150, yy, 120, 26, ASRS["Cfg.Infeed_Side"], "TL_TraiPhai", "InOutput")
            yy += 34
            s.text(x + 10, yy, 140, 26, "Càng trạm xuất", 12, False, C["muted"])
            s.sym(x + 150, yy, 120, 26, ASRS["Cfg.Outfeed_Side"], "TL_TraiPhai", "InOutput")
            s.hint(x + 150, yy + 27, pw - 160, "Cfg.Infeed_Side / Outfeed_Side")
        if ci == 2:
            s.text(x + 10, yy, 140, 26, "E-Stop thường đóng", 12, False, C["muted"])
            s.sym(x + 150, yy, 100, 26, ASRS["Cfg.EStop_NC"], "TL_CoKhong", "InOutput")
            yy += 40
            s.text(x + 10, yy, 140, 26, "Dùng công tắc A/M", 12, False, C["muted"])
            s.sym(x + 150, yy, 100, 26, ASRS["Cfg.Use_Selector"], "TL_CoKhong", "InOutput")
            s.hint(x + 150, yy + 27, pw - 160, "Cfg.Use_Selector (công tắc I1.7)")
            yy += 60
            s.text(x + 10, yy, pw - 20, 110,
                   "Lưu ý: DB_ASRS là NON_RETAIN – giá trị sửa ở đây mất khi PLC "
                   "khởi động lại. Khi đã chốt được số đo, ghi lại vào giá trị "
                   "khởi tạo trong DB_ASRS.", 10, False, C["muted"], valign="Top")
    s.save()


# ---------------------------------------------------------------- 6. ALARM
def screen6():
    s = Screen(SCREENS[5][0], 16)
    frame(s, 5)
    x, y, w, h = 8, TOP + 4, 620, BOT - TOP - 8
    s.panel(x, y, w, h, "Alarm view (hiện tại + lịch sử)")
    s.rect(x + 12, y + 38, w - 24, h - 110, (250, 251, 252), C["btnbd"], 1, True, "Dash")
    s.text(x + 30, y + 60, w - 60, 130,
           "VÙNG ĐẶT ALARM VIEW (Openness không import được Alarm view)\n\n"
           "Toolbox → Controls → Alarm view, kéo phủ khung này.\n"
           "Properties → Display: chọn lớp Errors + Warnings, bật nút Acknowledge.\n"
           "Bật Alarm log nếu cần lịch sử để tính MTTR.", 11, False, C["muted"], valign="Top")
    s.cmd_button(x + 12, y + h - 62, 140, 36, "Xác nhận lỗi", ASRS["Cmd.Ack"], "b")
    s.cmd_button(x + 160, y + h - 62, 140, 36, "Huỷ lệnh lỗi", ASRS["Cmd.Abort_Job"])
    s.hint(x + 12, y + h - 22, 400, "DB_ASRS.Cmd.Ack / Cmd.Abort_Job")

    x2, w2 = 636, 380
    s.panel(x2, y, w2, h, "Trạng thái 8 bit Alarms_Word")
    full = ["LỖI: Kẹt ngàm gắp Crane!", "LỖI: Truyền động crane", "LỖI: Vị trí crane",
            "LỖI: Tắc nghẽn trạm băng tải I/O!", "LỖI: Xung đột nhiệm vụ",
            "Kho đầy – không còn ô phù hợp", "Dừng khẩn cấp", "Mã hàng không hợp lệ"]
    cls = ["Errors", "Errors", "Errors", "Errors", "Warnings", "Warnings", "Errors", "Warnings"]
    s.text(x2 + 12, y + 38, 30, 22, "Bit", 11, True)
    s.text(x2 + 44, y + 38, 240, 22, "Nội dung", 11, True)
    s.text(x2 + 290, y + 38, 80, 22, "Lớp", 11, True)
    for b in range(8):
        yy = y + 64 + b * 40
        base = s.rect(x2 + 12, yy, w2 - 24, 34, (248, 250, 252), C["line"])
        e = s.rect(x2 + 12, yy, w2 - 24, 34, C["errbg"] if cls[b] == "Errors" else (255, 248, 225),
                   C["err"] if cls[b] == "Errors" else C["warn"], 2)
        s.anim_bitvis(e, S["Alarms_Word"], b, True)
        s.text(x2 + 16, yy + 6, 26, 22, str(b), 11, True, C["head2"], "Center")
        s.text(x2 + 44, yy + 6, 244, 22, full[b], 11)
        s.text(x2 + 290, yy + 6, 80, 22, cls[b], 10, False, C["muted"])
    yy = y + 64 + 8 * 40 + 8
    s.text(x2 + 12, yy, 140, 26, "Alarms_Word", 12, False, C["muted"])
    s.io(x2 + 150, yy, 90, 26, S["Alarms_Word"], digits=5)
    s.text(x2 + 12, yy + 40, w2 - 24, 140,
           "Ô nền đỏ/vàng = bit đang bật (đã chốt trong PLC, xoá bằng Xác nhận lỗi).\n"
           "HMI alarms → Discrete alarms: trigger tag DB_SCADA_Alarms_Word, bit 0..7, "
           "nội dung và lớp như bảng trên.", 10, False, C["muted"], valign="Top")
    s.save()


if __name__ == "__main__":
    import shutil
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    gen_tagtable()
    gen_tagtable("ASRS_Tags_DieuKhien", True)
    gen_textlists()
    for f in (screen1, screen2, screen3, screen4, screen5, screen6):
        f()
    for d, _, fs in os.walk(OUT):
        for f in fs:
            print(os.path.relpath(os.path.join(d, f), OUT), os.path.getsize(os.path.join(d, f)))
