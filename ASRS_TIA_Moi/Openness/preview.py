# -*- coding: utf-8 -*-
"""Ve anh xem truoc (PNG) tu XML man hinh de kiem tra bo cuc. Khong phai anh WinCC that."""
import os
import sys
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "generated", "screens")
DST = os.path.join(HERE, "preview")
FONTS = {False: "C:/Windows/Fonts/tahoma.ttf", True: "C:/Windows/Fonts/tahomabd.ttf"}


def rgb(s):
    return tuple(int(x) for x in s.split(","))


def font(e):
    fi = e.find("ObjectList/Hmi.Globalization.MultiLingualFont/ObjectList/Hmi.Globalization.FontItem/AttributeList")
    size, bold = 12, False
    if fi is not None:
        size = int(fi.findtext("FontSize")); bold = fi.findtext("FontStyle") == "Bold"
    return ImageFont.truetype(FONTS[bold], size)


def text_of(e, comp="Text"):
    for m in e.findall("ObjectList/MultilingualText"):
        if m.get("CompositionName") == comp:
            p = m.find(".//p")
            if p is None:
                return ""
            return "\n".join([p.text or ""] + [br.tail or "" for br in p.findall("br")])
    return ""


def tagname(e):
    n = e.find(".//Hmi.Dynamic.TagConnectionDynamic/LinkList/Tag/Name")
    return n.text if n is not None else ""


def first_range(e):
    """mau khi tag = gia tri 'mau' de minh hoa: lay range thu 2 neu co"""
    rs = e.findall("ObjectList/Hmi.Dynamic.RangeAppearanceAnimation/ObjectList/Hmi.Dynamic.Range")
    return rs


def render(path, out, overflow):
    t = ET.parse(path).getroot().find("Hmi.Screen.Screen")
    img = Image.new("RGB", (1024, 768), rgb(t.findtext("AttributeList/BackColor")))
    d = ImageDraw.Draw(img)
    name = t.findtext("AttributeList/Name")
    for e in t.find("ObjectList/Hmi.Screen.ScreenLayer/ObjectList"):
        a = e.find("AttributeList")
        g = lambda k, dflt=None: a.findtext(k) if a.findtext(k) is not None else dflt
        x, y, w, h = int(g("Left")), int(g("Top")), int(g("Width")), int(g("Height"))
        typ = e.tag.split(".")[-1]
        if x < 0 or y < 0 or x + w > 1024 or y + h > 768:
            overflow.append("%s %s %s ngoai man hinh" % (name, g("ObjectName"), (x, y, w, h)))
        # bo qua phan tu an mac dinh (visibility = false khi bit = 1)
        vis = e.find("ObjectList/Hmi.Dynamic.SingleBitVisibilityAnimation/AttributeList/Visible")
        if vis is not None and vis.text == "false":
            continue
        if vis is not None and name and "Alarm" not in name and g("ObjectName") and y > 730:
            continue   # chip canh bao do: chi hien khi co loi
        fill = rgb(g("BackColor", "255,255,255")) if g("BackFillStyle", "Solid") != "Transparent" else None
        rs = first_range(e)
        if rs and len(rs) >= 2:
            fill = rgb(rs[1].findtext("AttributeList/BackColor"))
        bw = int(g("BorderWidth", "1"))
        outline = rgb(g("BorderColor", "0,0,0")) if bw else None
        if typ == "Circle":
            d.ellipse([x, y, x + w, y + h], fill=fill, outline=outline)
            continue
        if typ in ("Rectangle", "TextField", "IOField", "SymbolicIOField", "Button", "Bar"):
            if fill or outline:
                d.rectangle([x, y, x + w - 1, y + h - 1], fill=fill, outline=outline, width=max(bw, 1) if outline else 0)
        f = font(e)
        fg = rgb(g("ForeColor", "0,0,0"))
        if typ == "TextField":
            txt = text_of(e)
        elif typ == "Button":
            txt = text_of(e, "TextOff")
        elif typ == "IOField":
            tn = tagname(e)
            txt = "Text…" if g("DataFormat") == "String" else ("88.8" if "." in g("FormatPattern", "") else "88")
        elif typ == "SymbolicIOField":
            txt = "<" + tagname(e).split("_")[-1] + ">"
        elif typ == "Bar":
            d.rectangle([x, y, x + int(w * 0.46), y + h - 1], fill=rgb(g("ForeColor")))
            continue
        else:
            continue
        lines = txt.split("\n")
        lh = f.size + 4
        tw = max(d.textlength(l, font=f) for l in lines)
        if tw > w - 4 and typ in ("TextField", "Button"):
            overflow.append("%s %s chu tran: '%s' (%d > %d)" % (name, g("ObjectName"), lines[0][:30], tw, w))
        al = g("HorizontalAlignment", "Left")
        va = g("VerticalAlignment", "Middle")
        ty = y + (h - lh * len(lines)) / 2 if va == "Middle" else y + 2
        for l in lines:
            lw = d.textlength(l, font=f)
            tx = x + 3 if al == "Left" else (x + w - lw - 3 if al == "Right" else x + (w - lw) / 2)
            d.text((tx, ty), l, font=f, fill=fg)
            ty += lh
    img.save(out)


if __name__ == "__main__":
    os.makedirs(DST, exist_ok=True)
    ov = []
    for f in sorted(os.listdir(SRC)):
        render(os.path.join(SRC, f), os.path.join(DST, f.replace(".xml", ".png")), ov)
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(ov) if ov else "Khong co phan tu tran")
