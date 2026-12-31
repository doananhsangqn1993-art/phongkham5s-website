#!/usr/bin/env python3
"""Dựng lại toàn bộ website từ thư mục _nguon.

Chạy từ thư mục gốc của repo:  python3 _nguon/build.py
Không cần cài thêm thư viện nào, chỉ cần Python 3.8 trở lên.
"""
import hashlib
import html
import json
import pathlib
import re
import sys
from urllib.parse import quote

try:  # Cửa sổ lệnh Windows mặc định không in được tiếng Việt
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_nguon"
ND = SRC / "noi-dung"
CFG = json.loads((SRC / "thong-tin.json").read_text(encoding="utf-8"))
REP = CFG.get("thay_the", {})
PRICES = CFG.get("gia_goi", {})
POPULAR = CFG.get("goi_pho_bien") or {}


# ---------------------------------------------------------------- văn bản

def clean(s):
    return s.replace("\\[", "[").replace("\\]", "]").replace("&#91;", "[")


def rep(s):
    for k, v in REP.items():
        if v and v != k:
            s = s.replace(k, v)
    return s


def inline(s):
    s = rep(clean(s))
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]\n]{1,90})\]", r'<span class="ph">[\1]</span>', s)
    return s


def txt(s):
    """Chữ thuần, đã thay thông tin thật, dùng cho dữ liệu có cấu trúc."""
    return re.sub(r"\*\*", "", rep(clean(s))).strip()


def plain(s):
    s = rep(clean(s)).replace("**", "")
    return html.escape(s.strip(), quote=True)


def blocks(md):
    return [b.strip("\n") for b in re.split(r"\n\s*\n", md.strip()) if b.strip()]


def table(b):
    rows = []
    for line in b.strip().split("\n"):
        if re.match(r"^\s*\|?[\s:|-]+\|?\s*$", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    head, body = rows[0], rows[1:]
    h = "".join(f"<th scope=\"col\">{inline(c)}</th>" for c in head)
    t = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<div class="table-wrap"><table><thead><tr>{h}</tr></thead><tbody>{t}</tbody></table></div>'


def render(md, shift=0):
    out = []
    for b in blocks(md):
        if b.startswith("#"):
            m = re.match(r"(#+)\s+(.*)", b)
            lvl = max(2, min(6, len(m.group(1)) + shift))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
        elif b.startswith("|"):
            out.append(table(b))
        elif re.match(r"^[-*] ", b):
            items = re.split(r"\n[-*] ", b[2:])
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
        elif re.match(r"^\d+\. ", b):
            items = re.split(r"\n\d+\. ", re.sub(r"^\d+\. ", "", b))
            out.append("<ol>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ol>")
        else:
            out.append(f"<p>{inline(b.replace(chr(10), ' '))}</p>")
    return "\n".join(out)


def section(md, title, level=2):
    mark = "#" * level + " "
    start = md.find("\n" + mark + title)
    if start < 0:
        raise KeyError(title)
    start = md.index("\n", start + 1)
    nxt = re.search(r"\n#{1,%d} " % level, md[start:])
    return md[start: start + nxt.start()] if nxt else md[start:]


def subsections(md):
    """Tách theo ### , trả về [(tiêu đề, nội dung)]. Phần trước ### đầu tiên có tiêu đề rỗng."""
    parts = re.split(r"\n(?=### )", "\n" + md)
    res = []
    for p in parts:
        p = p.strip("\n")
        if not p:
            continue
        if p.startswith("### "):
            t, _, body = p.partition("\n")
            res.append((t[4:].strip(), body))
        else:
            res.append(("", p))
    return res


def first_sentences(text, limit=155):
    t = re.sub(r"\s+", " ", rep(clean(text)).replace("**", "")).strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    dot = cut.rfind(". ")
    return (cut[: dot + 1] if dot > 60 else cut.rsplit(" ", 1)[0] + "...")


# ---------------------------------------------------------------- liên kết

TEL = CFG.get("dien_thoai_goi", "").strip()
ZALO = CFG.get("zalo", "").strip()
TEL_HREF = f"tel:{TEL}" if TEL else "tel:"
ZALO_HREF = ZALO or "#zalo"
NEWTAB = ' target="_blank" rel="noopener"' if ZALO else ""
FACEBOOK = CFG.get("facebook", "").strip()
FB_LINK = f'<a href="{html.escape(FACEBOOK)}" target="_blank" rel="noopener">{html.escape(FACEBOOK.split("://", 1)[-1].replace("www.", "").rstrip("/"))}</a>' if FACEBOOK.startswith("https://") else ""
TEL_SHOW = rep(CFG.get("dien_thoai_hien_thi", "[số điện thoại]"))
CLINIC = rep("[Tên phòng khám]")
LANDMARK = CFG.get("moc_dia_chi", "").strip()
LANDMARK_HTML = f'<br><span class="addr-note">{html.escape(LANDMARK)}</span>' if LANDMARK else ""
HOURS = CFG.get("gio_kham") or [["Ngày thường", "[giờ]"], ["Cuối tuần", "[giờ]"]]
LICENSE = CFG.get("giay_phep", "").strip() or "[số]"
HOURS_LINES = "<br>".join(f"{inline(a)}: {inline(b)}" for a, b in HOURS)
HOURS_TEXT = ". ".join(f"{inline(a)} {inline(b)}" for a, b in HOURS)

SERVICES = ["Tiết niệu", "Nam khoa", "Niệu nữ", "Bệnh lây truyền qua đường tình dục", "Bàng quang chức năng", "Một gói khám", "Chưa rõ, cần tư vấn"]

PHAN_KHU = {
    "tiet-nieu": dict(name="Tiết niệu", sec="Phân khu Tiết niệu tổng quát", file="tiet-nieu.md", dv=0, seo="Tiết niệu",
                      slugs=["soi-tiet-nieu", "nhiem-trung-duong-tiet-nieu", "phi-dai-tuyen-tien-liet",
                             "viem-tuyen-tien-liet", "tam-soat-ung-thu-tuyen-tien-liet",
                             "tieu-ra-mau", "tieu-dem", "nang-than", "nuoc-tieu-co-bot",
                             "son-tieu-sau-mo-tuyen-tien-liet",
                             "soi-than-bao-nhieu-mm-tu-ra", "chi-so-psa", "con-dau-quan-than"]),
    "nam-khoa": dict(name="Nam khoa", sec="Phân khu Nam khoa", file="nam-khoa.md", dv=1, seo="Nam khoa",
                     slugs=["roi-loan-cuong", "xuat-tinh-som", "giam-ham-muon", "bao-quy-dau",
                            "gian-tinh-mach-thung-tinh", "cong-duong-vat", "dau-tinh-hoan", "vo-sinh-nam",
                            "man-duc-nam", "kham-nam-khoa", "xuat-tinh-ra-mau", "tran-dich-mang-tinh-hoan",
                            "nu-hoa-tuyen-vu", "tinh-dich-do", "kham-tien-hon-nhan-nam"]),
    "nieu-nu": dict(name="Niệu nữ", sec="Phân khu Niệu nữ", file="nieu-nu.md", dv=2, seo="Niệu nữ",
                    slugs=["tieu-khong-tu-chu", "bang-quang-tang-hoat", "viem-duong-tieu-tai-phat", "sa-tang-chau",
                           "son-tieu-sau-sinh"]),
    "benh-lay-qua-duong-tinh-duc": dict(name="Bệnh lây truyền qua đường tình dục", sec=None,
                                        file="benh-lay-qua-duong-tinh-duc.md", dv=3,
                                        seo="Bệnh lây qua đường tình dục",
                                        slugs=["benh-lau", "giang-mai", "sui-mao-ga", "benh-xa-hoi-khac",
                                               "hat-ngoc-duong-vat", "xet-nghiem-benh-xa-hoi",
                                               "phoi-nhiem-hiv-72-gio"]),
    # Chuyên khoa này chưa có tệp bài riêng: trang tổng quan dẫn tới các bài sẵn có ở chuyên khoa khác ("bai").
    "bang-quang-chuc-nang": dict(name="Bàng quang chức năng", sec="Phân khu Bàng quang chức năng", file=None, dv=4,
                                 seo="Bàng quang chức năng", slugs=[], draft=True,
                                 bai=["nieu-nu/bang-quang-tang-hoat", "tiet-nieu/tieu-dem", "nieu-nu/tieu-khong-tu-chu",
                                      "nieu-nu/son-tieu-sau-sinh", "tiet-nieu/son-tieu-sau-mo-tuyen-tien-liet",
                                      "tiet-nieu/phi-dai-tuyen-tien-liet"], quiz=["son-tieu", "tuyen-tien-liet"]),
}

PACKAGES = [  # (mã gói, từ khóa nhận diện trong câu "Gói liên quan"). Thứ tự quan trọng: cụ thể trước.
    ("cat-bao-quy-dau", "bao quy đầu"),
    ("nam-khoa-co-ban", "nam khoa cơ bản"),
    ("nam-khoa-nang-cao", "nam khoa nâng cao"),
    ("nam-khoa-toan-dien", "nam khoa toàn diện"),
    ("tam-soat-nam-khoa", "nam khoa"),          # cả nhóm ba gói nam khoa
    ("tam-soat-tuyen-tien-liet", "tuyến tiền liệt"),
    ("nieu-nu-san-chau", "sàn chậu"),
    ("soi-tiet-nieu", "sỏi"),
    ("benh-lay-qua-duong-tinh-duc", "tình dục"),
]
NAM_KHOA_GROUP = "tam-soat-nam-khoa"


def load_packages():
    """Đọc _nguon/noi-dung/goi-kham.md thành danh sách gói."""
    md = (ND / "goi-kham.md").read_text(encoding="utf-8")
    out = []
    for part in md.split("\n## ")[1:]:
        name, _, body = part.partition("\n")
        p = dict(name=name.strip(), id="", group="", tier="", short="", who="", base="", items=[], extra=[])
        cur = None
        for line in body.split("\n"):
            t = line.strip()
            if not t:
                continue
            if t.startswith("- ") and cur is not None:
                cur.append(t[2:].strip())
            elif t.startswith("Mã:"):
                p["id"] = t.split(":", 1)[1].strip()
            elif t.startswith("Nhóm:"):
                p["group"] = t.split(":", 1)[1].strip()
            elif t.startswith("Mức:"):
                p["tier"] = t.split(":", 1)[1].strip()
            elif t.startswith("Tóm tắt:"):
                p["short"] = t.split(":", 1)[1].strip()
            elif t.startswith("Dành cho:"):
                p["who"] = t.split(":", 1)[1].strip()
            elif t.startswith("Làm thêm khi cần"):
                cur = p["extra"]
            elif t.startswith("Gồm"):
                p["base"] = t.rstrip(":").strip() if t != "Gồm:" else ""
                cur = p["items"]
        out.append(p)
    return out


PKGS = load_packages()
PKG_BY_ID = {p["id"]: p for p in PKGS}

# Nhóm gói: (mã neo trên trang, tên hiện ở trang chủ, tiêu đề trên trang gói, lời dẫn)
GROUPS = {
    "nam-khoa": (NAM_KHOA_GROUP, "Nam khoa: Cơ bản, Nâng cao, Toàn diện", "Gói nam khoa, ba mức",
                 "Mỗi mức gồm toàn bộ mức trước và thêm phần riêng. Chưa biết chọn mức nào, bác sĩ sẽ tư vấn khi bạn đến."),
    "san-chau": ("goi-san-chau", "Sàn chậu nữ: Tiêu chuẩn, Chuyên sâu", "Rối loạn tiểu tiện và sàn chậu nữ",
                 "Phần lớn chị em chỉ cần gói Tiêu chuẩn. Gói Chuyên sâu có thêm đo niệu động học cho trường hợp phức tạp hoặc trước mổ."),
}
GROUP_OF_ANCHOR = {v[0]: k for k, v in GROUPS.items()}


def group_members(g):
    return [p for p in PKGS if p["group"] == g]


def pkg_id(text):
    low = text.lower()
    for pid, key in PACKAGES:
        if key in low:
            return pid
    return ""


def price(pid):
    if pid in GROUP_OF_ANCHOR:
        return "từ " + price(group_members(GROUP_OF_ANCHOR[pid])[0]["id"])
    return PRICES.get(pid, "[giá]") or "[giá]"


def button_href(label, r, dv=None):
    low = label.lower()
    if "zalo" in low:
        return ZALO_HREF, "btn-zalo", ' target="_blank" rel="noopener"' if ZALO else ""
    if low.startswith("gọi"):
        return TEL_HREF, "btn-soft", ""
    if low.startswith("tải mẫu"):
        return "#", "btn-soft", ""
    if low.startswith("đặt gói"):
        return f"{r}goi-kham.html", "btn-primary", ""
    q = f"?dv={dv}" if dv is not None else ""
    return f"{r}dat-lich.html{q}", "btn-primary", ""


def buttons(labels, r, dv=None):
    out = []
    for i, lab in enumerate(labels):
        href, cls, extra = button_href(lab, r, dv)
        if i > 0 and cls == "btn-primary":
            cls = "btn-soft"
        icon = ICON_CHAT if cls == "btn-zalo" else ICON_PHONE if lab.lower().startswith("gọi") else ""
        out.append(f'<a class="btn {cls}" href="{href}"{extra}>{icon}{inline(lab)}</a>')
    return '<div class="btn-row">' + "".join(out) + "</div>"


# ---------------------------------------------------------------- ảnh

def photo(key, label, r, cls=""):
    for ext in ("webp", "jpg", "jpeg", "png"):
        if (ROOT / "assets" / "img" / f"{key}.{ext}").exists():
            return (f'<img class="photo {cls}" src="{r}assets/img/{key}.{ext}" '
                    f'alt="{html.escape(label)}" loading="lazy">')
    return (f'<div class="photo photo-empty {cls}" role="img" aria-label="{html.escape(label)}">'
            f'<span>[Ảnh: {html.escape(label)}]<br><small>assets/img/{key}.jpg</small></span></div>')


def portrait(r, cls="", key="bac-si"):
    """Chân dung bác sĩ. Chưa có ảnh thì hiện khối màu có chữ BS thay vì khung trống."""
    for ext in ("webp", "jpg", "jpeg", "png"):
        if (ROOT / "assets" / "img" / f"{key}.{ext}").exists():
            return (f'<div class="portrait {cls}"><img src="{r}assets/img/{key}.{ext}" '
                    f'alt="{html.escape(rep("[Học vị] [Tên bác sĩ]"))}" width="1000" height="1250" loading="lazy"></div>')
    return (f'<div class="portrait portrait-empty {cls}" role="img" aria-label="Chỗ đặt ảnh chân dung bác sĩ">'
            f'<span class="mono">BS</span>{ICON_STETH}'
            f'<small>Đặt ảnh chân dung vào assets/img/bac-si.jpg (tỉ lệ dọc 4:5)</small></div>')


# ---------------------------------------------------------------- khung trang

ICON_PLUS = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
             'stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>')


def _svg(path, size=20, sw=2):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>')


ICON_CHAT = _svg('<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-4.5 4v-4h0A1.5 1.5 0 0 1 4 14.5z"/><path d="M8.5 9.5h7M8.5 12.5h4"/>')
ICON_PHONE = _svg('<path d="M5 3.5h3.2l1.6 4.2-2.1 1.4a11.5 11.5 0 0 0 7.2 7.2l1.4-2.1 4.2 1.6V19a1.5 1.5 0 0 1-1.6 1.5C10.6 20 4 13.4 3.5 5.1A1.5 1.5 0 0 1 5 3.5z"/>')
ICON_CHECK = _svg('<path d="M4.5 12.5l4.5 4.5L19.5 6.5"/>', 18, 2.4)
ICON_CAL = _svg('<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>')
ICON_SEND = _svg('<path d="M4 12l16-8-6 16-2.5-6.5z"/>')
ICON_LOCK = _svg('<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>', 18, 2.2)
ICON_STETH = ('<svg class="steth" viewBox="0 0 200 200" fill="none" stroke="currentColor" stroke-width="10" '
              'stroke-linecap="round" aria-hidden="true"><path d="M50 20v50a40 40 0 0 0 80 0V20"/>'
              '<path d="M90 110v30a35 35 0 0 0 70 0v-20"/><circle cx="160" cy="105" r="16"/></svg>')

SEO = {}


def seo_table(md):
    sec = section(md, "Tiêu đề và mô tả hiện trên Google", 3)
    for b in blocks(sec):
        if b.startswith("|"):
            for line in b.split("\n")[2:]:
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                SEO[clean(c[0])] = (clean(c[1]), clean(c[2]))


def ld_json(objs):
    """Dữ liệu có cấu trúc cho Google (schema.org)."""
    if not objs:
        return ""
    if isinstance(objs, dict):
        objs = [objs]
    return "".join('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
                   for o in objs)


def analytics_head():
    """Công cụ đo lường. Chỉ gắn phần nào đã điền mã trong thong-tin.json:
    gtm_id (GTM-XXXXXXX), ga4_id (G-XXXXXXXXXX), google_ads_id (AW-XXXXXXXXX) và
    google_ads_nhan_dat_lich (nhãn chuyển đổi đặt lịch, dạng AbC-dEfGhIj)."""
    gtm = CFG.get("gtm_id", "").strip()
    gid = CFG.get("ga4_id", "").strip()
    aw = CFG.get("google_ads_id", "").strip()
    label = CFG.get("google_ads_nhan_dat_lich", "").strip()
    gid = gid if re.fullmatch(r"G-[A-Z0-9]+", gid) else ""
    aw = aw if re.fullmatch(r"AW-\d+", aw) else ""
    out = ""
    if re.fullmatch(r"GTM-[A-Z0-9]+", gtm):
        out += ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
                "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
                "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);"
                f"}})(window,document,'script','dataLayer','{gtm}');</script>\n")
    if gid or aw:
        cfg = "".join(f"gtag('config','{x}');" for x in (gid, aw) if x)
        out += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid or aw}"></script>\n'
                "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
                f"gtag('js',new Date());{cfg}</script>\n")
    if aw and re.fullmatch(r"[A-Za-z0-9_-]+", label):
        out += f"<script>window.ADS_DAT_LICH='{aw}/{label}';</script>\n"
    return out


def gtm_body():
    gtm = CFG.get("gtm_id", "").strip()
    if not re.fullmatch(r"GTM-[A-Z0-9]+", gtm):
        return ""
    return (f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={gtm}" height="0" width="0" '
            'style="display:none;visibility:hidden"></iframe></noscript>\n')


def dn(dai, ngan=""):
    """Chữ dài cho máy tính, chữ ngắn cho điện thoại (bỏ trống thì điện thoại ẩn hẳn). CSS: .c-dai, .c-ngan."""
    return f'<span class="c-dai">{dai}</span>' + (f'<span class="c-ngan">{ngan}</span>' if ngan else "")


# Ảnh hiện khi chia sẻ link (nguồn: _nguon/anh-chia-se.html). Đổi ảnh thì đổi luôn tên tệp.
OG_IMAGE = "chia-se-bac-si.jpg"

MAPS_URL = next((u for u in CFG.get("lien_ket_khac", []) if "google.com/maps" in u),
                "https://www.google.com/maps/search/?api=1&query=" + quote(rep("[địa chỉ]")))
ICON_PIN = _svg('<path d="M12 21.5s7-6.4 7-11.8a7 7 0 1 0-14 0c0 5.4 7 11.8 7 11.8z"/><circle cx="12" cy="9.7" r="2.5"/>')


def chi_duong(origin=""):
    """Mở Google Maps chỉ đường tới đúng hồ sơ phòng khám (ma_dia_diem trong thong-tin.json), không chỉ tìm theo địa chỉ."""
    pid = CFG.get("ma_dia_diem", "").strip()
    u = "https://www.google.com/maps/dir/?api=1&destination=" + quote(CFG.get("ten_tren_ban_do", "") if pid else rep("[địa chỉ]"))
    if pid:
        u += "&destination_place_id=" + pid
    if origin:
        u += "&origin=" + quote(origin + ", TP Hồ Chí Minh")
    return html.escape(u)


DIA_CHI_RE = re.compile("(?:" + re.escape(html.escape(rep("[địa chỉ]"), quote=False)) +
                        r"|(?:số )?128 đường (?:số )?29(?:, phường An Lạc)?)", re.I)


def noi_dia_chi(doc):
    """Mọi chỗ ghi địa chỉ trong thân trang đều bấm được, mở hồ sơ phòng khám trên Google Maps.
    Bỏ qua chữ đã nằm trong liên kết, nút, tiêu đề gập và mã lệnh."""
    dau, than = doc.split("<body", 1)
    out, giu = [], 0
    for x in re.split(r"(<[^>]+>)", than):
        if x.startswith("<"):
            m = re.match(r"<(/?)(a|button|summary|script|option|h1)\b", x)
            if m:
                giu += -1 if m.group(1) else 1
        elif not giu:
            x = DIA_CHI_RE.sub(lambda m: f'<a class="dc" href="{html.escape(MAPS_URL)}"{NEWTAB} title="Mở Google Maps">{m.group(0)}</a>', x)
        out.append(x)
    return dau + "<body" + "".join(out)


def dong_dia_chi(cls=""):
    """Khối địa chỉ lớn, dễ bấm: cả khối mở hồ sơ trên Google Maps."""
    return (f'<a class="dc-lon {cls}" href="{html.escape(MAPS_URL)}"{NEWTAB}><i>{ICON_PIN}</i><span><b>{html.escape(rep("[địa chỉ]"))}</b>'
            f'<small>Cách đường Tên Lửa 50m. Bấm để mở Google Maps</small></span></a>')


def home_href(r):
    """Đường dẫn về trang chủ, trỏ thẳng vào thư mục gốc cho khớp với canonical."""
    if r.startswith("http"):
        return r
    return r or "./"


def crm_widget():
    """Khung chat tư vấn của app CRM (repo phongkham5s-appCRM). Chỉ gắn khi đã điền crm_url trong thong-tin.json."""
    url = CFG.get("crm_url", "").strip().rstrip("/")
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d+)?", url):
        return ""
    return f'\n<script src="{url}/widget.js" defer></script>'


def asset_v(rel):
    """Số phiên bản theo nội dung tệp. Tệp đổi thì đường dẫn đổi, trình duyệt tải bản mới thay vì dùng bản cũ đã lưu."""
    if rel == "assets/js/config.js":
        data = json.dumps(CFG, ensure_ascii=False, sort_keys=True).encode("utf-8")
    else:
        data = (ROOT / rel).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.md5(data).hexdigest()[:8]


def dv_query(path):
    """Từ bài trong một chuyên khoa bấm Đặt lịch thì biểu mẫu chọn sẵn đúng chuyên khoa đó."""
    if path == "khu-vuc/cat-bao-quy-dau-binh-tan.html":
        return "?dv=1"
    m = re.match(r"khu-vuc/phong-kham-(nam-khoa|tiet-nieu)-(ten-lua|tinh-lo-10)\.html$", path)
    if m:
        return f"?dv={PHAN_KHU[m.group(1)]['dv']}"
    info = PHAN_KHU.get(path.split("/")[0]) if "/" in path else None
    return f"?dv={info['dv']}" if info else ""


def page(path, title, desc, body, active="", bar=True, body_cls="", schema=None, them=""):
    """them: tên tệp css và js riêng của trang (assets/css/<them>.css, assets/js/<them>.js)."""
    depth = path.count("/")
    r = "../" * depth
    dom0 = CFG.get("ten_mien", "").strip().rstrip("/")
    if path == "404.html" and dom0:
        r = dom0 + "/"
    nav = [("Chuyên khoa", f"{home_href(r)}#chuyen-khoa", "chuyen-khoa"),
           ("Gói khám", f"{r}goi-kham.html", "goi-kham"),
           ("Tự kiểm tra", f"{r}tu-kiem-tra/", "tu-kiem-tra"),
           ("Bác sĩ", f"{r}bac-si.html", "bac-si"),
           ("Hỏi đáp", f"{r}hoi-dap.html", "hoi-dap"),
           ("Liên hệ", f"{r}lien-he.html", "lien-he")]
    cur = ' aria-current="page"'
    nav_html = "".join(f'<a href="{h}"{cur if k == active else ""}>{t}</a>' for t, h, k in nav)
    menu_pk = "".join(f'<a href="{r}{k}/">{v["name"]}</a>' for k, v in PHAN_KHU.items())
    canon = ""
    dom = CFG.get("ten_mien", "").strip().rstrip("/")
    if dom:
        canon = f'<link rel="canonical" href="{dom}/{path.replace("index.html", "")}">'
    bottom = ""
    if bar:
        bottom = (f'<nav class="quickbar" aria-label="Liên hệ nhanh">'
                  f'<a class="qb" href="{TEL_HREF}">{ICON_PHONE}Gọi</a>'
                  f'<a class="qb" href="{chi_duong()}"{NEWTAB}>{ICON_PIN}Chỉ đường</a>'
                  f'<a class="qb qb-zalo" href="{ZALO_HREF}"{NEWTAB}>{ICON_CHAT}Zalo</a>'
                  f'<a class="qb qb-main" href="{r}dat-lich.html{dv_query(path)}">{ICON_CAL}Đặt lịch</a></nav>')
    bottom += (f'<a class="zalo-float" href="{ZALO_HREF}"{NEWTAB} aria-label="Nhắn Zalo chính thức của phòng khám">'
               f'<i>{ICON_CHAT}</i><span>Hỏi kín qua Zalo<small>Zalo chính thức</small></span></a>')
    if bar:
        body_cls = (body_cls + " has-bar").strip()
    # Trang đặt lịch: nút đầu trang là Zalo, vì khách đang ở sẵn trong biểu mẫu
    nut_dau = (f'<a class="btn btn-zalo btn-sm" href="{ZALO_HREF}"{NEWTAB}>{ICON_CHAT}<span>Zalo</span></a>' if path == "dat-lich.html"
               else f'<a class="btn btn-primary btn-sm" href="{r}dat-lich.html{dv_query(path)}">Đặt lịch khám</a>')
    them_css = f'\n<link rel="stylesheet" href="{r}assets/css/{them}.css?v={asset_v(f"assets/css/{them}.css")}">' if them else ""
    them_js = f'\n<script src="{r}assets/js/{them}.js?v={asset_v(f"assets/js/{them}.js")}"></script>' if them else ""
    full_title = f"{title}" if CLINIC in title else f"{title} | {CLINIC}"
    doc = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="vi_VN">
<meta property="og:site_name" content="{html.escape(CLINIC)}">
{f'<meta property="og:url" content="{dom0}/{path.replace("index.html", "")}">' if dom0 and path != "404.html" else ''}
{f'<meta property="og:image" content="{dom0}/assets/img/{OG_IMAGE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">' if dom0 else ''}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FFFFFF">
{canon}
<link rel="icon" href="{r}assets/img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geologica:wght@300..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/css/style.css?v={asset_v("assets/css/style.css")}">{them_css}
<script src="{r}assets/js/khung-dien-thoai.js?v={asset_v("assets/js/khung-dien-thoai.js")}"></script>
{ld_json(schema)}{analytics_head()}
</head>
<body class="{body_cls}">
{gtm_body()}<a class="skip" href="#noi-dung">Bỏ qua, tới nội dung chính</a>
<header class="site-header">
<div class="wrap header-in">
<a class="logo" href="{home_href(r)}"><span class="logo-mark"><img src="{r}assets/img/logo-mark.png" width="40" height="40" alt=""></span><span class="logo-name">{inline("[Tên phòng khám]")}</span></a>
<nav class="main-nav" aria-label="Điều hướng chính">{nav_html}</nav>
<div class="header-actions">
<a class="header-tel" href="{TEL_HREF}">{ICON_PHONE}{html.escape(TEL_SHOW)}</a>
{nut_dau}
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span class="sr">Mở menu</span><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg></button>
</div>
</div>
<div class="menu-sheet" id="menu" hidden>
<div class="wrap menu-in">
<div class="menu-cta"><a class="btn btn-primary btn-lg" href="{r}dat-lich.html">{ICON_CAL}Đặt lịch khám</a><a class="btn btn-soft" href="{TEL_HREF}">{ICON_PHONE}Gọi {html.escape(TEL_SHOW)}</a></div>
{dong_dia_chi()}
<p class="menu-label">Chuyên khoa</p>
<div class="menu-links">{menu_pk}</div>
<div class="menu-links">{"".join(f'<a href="{h}">{t}</a>' for t, h, k in nav[1:])}</div>
</div>
</div>
</header>
<main id="noi-dung">
{body}
</main>
<footer class="site-footer">
<div class="wrap footer-in">
<div class="f-col f-main">
<img class="f-logo" src="{r}assets/img/logo.jpg" width="120" height="120" alt="Logo {html.escape(CLINIC)}" loading="lazy">
<p class="f-name">{inline("[Tên phòng khám]")}</p>
<p>{inline("[Địa chỉ]")}{f"<br>{html.escape(LANDMARK)}" if LANDMARK else ""}</p>
<p>{HOURS_TEXT}.</p>
<p>Điện thoại và Zalo: <a href="{TEL_HREF}">{inline(TEL_SHOW)}</a></p>
{f"<p>Fanpage: {FB_LINK}</p>" if FB_LINK else ""}
<div class="f-contact"><a class="btn btn-primary btn-sm" href="{r}dat-lich.html">Đặt lịch khám</a><a class="btn btn-zalo btn-sm" href="{ZALO_HREF}"{NEWTAB}>{ICON_CHAT}Nhắn Zalo</a><a class="btn btn-soft btn-sm" href="{chi_duong()}"{NEWTAB}>{ICON_PIN}Chỉ đường</a></div>
</div>
<div class="f-col">
<p class="f-head">Chuyên khoa</p>
{"".join(f'<a href="{r}{k}/">{v["name"]}</a>' for k, v in PHAN_KHU.items())}
</div>
<div class="f-col">
<p class="f-head">Phòng khám</p>
<a href="{r}goi-kham.html">Gói khám</a><a href="{r}tu-kiem-tra/">Tự kiểm tra</a><a href="{r}bac-si.html">Bác sĩ</a><a href="{r}hoi-dap.html">Hỏi đáp</a><a href="{r}lien-he.html">Liên hệ</a><a href="{r}khu-vuc.html">Khu vực phục vụ</a><a href="{r}chinh-sach-bao-mat.html">Chính sách bảo mật</a>
</div>
<div class="f-col f-legal">
<p>Giấy phép hoạt động số {inline(LICENSE)} do Sở Y tế {inline("[tỉnh/thành]")} cấp.</p>
<p>Người chịu trách nhiệm chuyên môn: {inline("[Học vị, tên bác sĩ]")}</p>
<p>Thông tin trên website để tham khảo, không thay cho việc khám trực tiếp. Hiệu quả điều trị khác nhau tùy từng người.</p>
</div>
</div>
</footer>
{bottom}
<script src="{r}assets/js/config.js?v={asset_v("assets/js/config.js")}"></script>
<script src="{r}assets/js/main.js?v={asset_v("assets/js/main.js")}"></script>{them_js}{crm_widget()}
</body>
</html>
"""
    doc = noi_dia_chi(use_webp(doc))
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(re.sub(r"\n{3,}", "\n\n", doc), encoding="utf-8")
    WRITTEN.append(path)


def use_webp(doc):
    """Ảnh trong thẻ <img> dùng bản .webp (nhẹ hơn khoảng một nửa) nếu có cùng tên trong assets/img.
    Bản .jpg vẫn giữ cho ảnh chia sẻ và dữ liệu có cấu trúc. Tạo bản webp: python3 _nguon/webp.py"""
    def fix(m):
        name = m.group(2)
        return m.group(1) + name + (".webp" if (ROOT / "assets/img" / (name + ".webp")).exists() else m.group(3))
    return re.sub(r'(src="[^"]*assets/img/)([A-Za-z0-9_-]+)(\.(?:jpe?g|png))', fix, doc)


WRITTEN = []
BR2 = "\n\n"


# ---------------------------------------------------------------- video ngắn của bác sĩ
# Khai báo trong _nguon/noi-dung/video.json. Mỗi video có hai tệp cùng tên trong assets/video: .mp4 và .webp (ảnh bìa).

# Video có "an": true thì không hiện trên web; tệp của nó không được để trong repo, vì repo công khai.
VIDEOS = [v for v in json.loads((ND / "video.json").read_text(encoding="utf-8")) if not v.get("an")]


def mp4_seconds(f):
    """Độ dài video, đọc từ khối mvhd trong tệp mp4."""
    d = f.read_bytes()
    i = d.index(b"mvhd") + 4
    at, size = (i + 20, 8) if d[i] == 1 else (i + 12, 4)
    return round(int.from_bytes(d[at + 4:at + 4 + size], "big") / int.from_bytes(d[at:at + 4], "big"))


def video_card(v, r, level=3):
    """Chưa bấm xem thì trang chỉ tải ảnh bìa, và ảnh bìa cũng chỉ tải khi khách cuộn tới gần."""
    src = f"{r}assets/video/{v['ma']}"
    ver = {x: asset_v(f"assets/video/{v['ma']}.{x}") for x in ("mp4", "webp")}
    return (f'<figure class="video-card"><div class="video-box"><video controls playsinline preload="none" width="720" height="1280" '
            f'data-poster="{src}.webp?v={ver["webp"]}" aria-label="Video: {html.escape(v["ten"])}"><source src="{src}.mp4?v={ver["mp4"]}" type="video/mp4"></video></div>'
            f'<figcaption><h{level}>{html.escape(v["ten"])}</h{level}>{"".join(f"<p>{html.escape(p)}</p>" for p in v["loi"])}</figcaption></figure>')


def article_videos(path, vi_tri=None):
    """Video của một bài. vi_tri: "dau" (sau đoạn mở đầu, mặc định) hoặc "cuoi" (cuối bài)."""
    return [v for v in VIDEOS if path in v["trang"] and vi_tri in (None, v.get("vi_tri", "dau"))]


def video_schema(v):
    dom = CFG.get("ten_mien", "").strip().rstrip("/")
    f = f"{dom}/assets/video/{v['ma']}"
    return {"@context": "https://schema.org", "@type": "VideoObject", "name": v["ten"], "description": " ".join(v["loi"]),
            "thumbnailUrl": f + ".webp", "contentUrl": f + ".mp4", "uploadDate": v["ngay"] + "T08:00:00+07:00",
            "duration": f"PT{mp4_seconds(ROOT / 'assets/video' / (v['ma'] + '.mp4'))}S", "inLanguage": "vi",
            "publisher": {"@type": "MedicalClinic", "name": CLINIC}}


# ---------------------------------------------------------------- bài theo bệnh

def parse_tab(md):
    parts = re.split(r"\n(?=## )", "\n" + md.strip())
    arts = []
    for p in parts:
        p = p.strip("\n")
        if not p.startswith("## "):
            continue
        name, _, body = p.partition("\n")
        a = dict(name=name[3:].strip(), headline="", pkg="", btns=[], body=[], seo_title="", desc="", draft=False)
        for b in blocks(body):
            if b.startswith("Tiêu đề SEO:"):
                a["seo_title"] = b.split(":", 1)[1].strip()
            elif b.startswith("Mô tả:"):
                a["desc"] = b.split(":", 1)[1].strip()
            elif b.startswith("Duyệt:"):
                a["draft"] = "chờ" in b.lower()
            elif b.startswith("Tiêu đề trang:"):
                a["headline"] = b.split(":", 1)[1].strip().strip("*")
            elif b.startswith("Gói liên quan:"):
                a["pkg"] = b.split(":", 1)[1].strip()
            elif b.startswith("Nút:"):
                a["btns"] = [x.strip() for x in b.split(":", 1)[1].split("·") if x.strip()]
            else:
                a["body"].append(b)
        arts.append(a)
    return arts


def pkg_card(text, r):
    pid = pkg_id(text)
    t = text.replace("[giá]", price(pid))
    return (f'<div class="pkg-card"><p class="pkg-label">Gói khám liên quan</p>'
            f'<p class="pkg-text">{inline(t)}</p>'
            f'<a class="link-strong" href="{r}goi-kham.html#{pid}">Xem các mục trong gói</a></div>')


def faq_pairs(body):
    """Lấy các cặp hỏi đáp trong mục "Câu hỏi thường gặp" của bài (câu hỏi in đậm, câu trả lời ở đoạn sau)."""
    pairs, on, q = [], False, None
    for b in body:
        if b.startswith("#"):
            on = "câu hỏi thường gặp" in b.lower()
            continue
        if not on:
            continue
        if b.startswith("**") and b.rstrip().endswith("**"):
            q = txt(b.strip("*"))
        elif q:
            pairs.append((q, txt(b))); q = None
    return pairs


def article_schema(key, info, a, desc, body):
    dom = CFG.get("ten_mien", "").strip().rstrip("/")
    url = f"{dom}/{key}/{a['slug']}.html" if dom else ""
    page_o = {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": txt(a["name"]),
              "headline": txt(a["headline"]) or txt(a["name"]), "description": desc, "inLanguage": "vi",
              "about": {"@type": "MedicalCondition", "name": txt(a["name"])},
              "publisher": {"@type": "MedicalClinic", "name": CLINIC}}
    if url:
        page_o["url"] = url
    if not a["draft"]:
        page_o["reviewedBy"] = {"@type": "Physician", "name": txt("[Học vị, tên bác sĩ]")}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Trang chủ", **({"item": dom + "/"} if dom else {})},
        {"@type": "ListItem", "position": 2, "name": info["name"], **({"item": f"{dom}/{key}/"} if dom else {})},
        {"@type": "ListItem", "position": 3, "name": txt(a["name"]), **({"item": url} if url else {})}]}
    out = [page_o, crumbs]
    qa = faq_pairs(body)
    if qa:
        out.append(faq_schema(qa))
    return out + [video_schema(v) for v in article_videos(f"{key}/{a['slug']}")]


# Trang dịch vụ cần thấy giá, người khám và nút đặt lịch ngay màn hình đầu: (dòng giá, giải thích, chữ trên nút)
QUICK = {
    "nam-khoa/bao-quy-dau": ("Trọn gói " + PRICES.get("cat-bao-quy-dau", "[giá]"),
                             "Cả vi phẫu và dao điện. Gồm khám, xét nghiệm, phẫu thuật, thay băng 10 ngày, thuốc uống", "Đặt lịch khám"),
    "benh-lay-qua-duong-tinh-duc/benh-lau": ("Khám " + CFG["thay_the"]["[số tiền]"],
                                             "Xét nghiệm lậu cơ bản 400.000đ, chuyên sâu 1.000.000đ. Bạn đồng ý mới làm", "Đặt lịch khám kín"),
}
def quick_box(key, a, r, dv):
    q = QUICK.get(f"{key}/{a['slug']}")
    if not q:
        return ""
    rv = (f' · <a href="{html.escape(MAPS_URL)}" target="_blank" rel="noopener">Xem đánh giá trên Google Maps</a>' if MAPS_URL else "")
    return f"""<div class="quick">
<p class="quick-price"><b>{html.escape(q[0])}</b><span>{html.escape(q[1])}</span></p>
<div class="quick-doc"><img src="{r}assets/img/bac-si-2-nho.webp" alt="{html.escape(rep("[Học vị, tên bác sĩ]"))}" width="56" height="56"><p><a href="{r}bac-si.html">{inline("[Học vị, tên bác sĩ]")}</a> trực tiếp khám{rv}</p></div>
<div class="btn-row"><a class="btn btn-primary" href="{r}dat-lich.html?dv={dv}">{ICON_CAL}{q[2]}</a><a class="btn btn-zalo" href="{ZALO_HREF}"{NEWTAB}>{ICON_CHAT}Hỏi kín qua Zalo</a></div>
</div>
"""


def article_pages(md, key, info, overview):
    arts = parse_tab(md)
    assert len(arts) == len(info["slugs"]), (key, [a["name"] for a in arts])
    for a, slug in zip(arts, info["slugs"]):
        a["slug"] = slug
    for a in arts:
        r = "../"
        body = a["body"]
        idx = next((i for i, b in enumerate(body) if b.startswith("#")), len(body))
        lead = render("\n\n".join(body[:idx]))
        main = render("\n\n".join(body[idx:]), shift=-1)
        others = "".join(
            f'<li><a href="{o["slug"]}.html">{inline(o["name"])}</a></li>' for o in arts if o is not a)
        aside = (f'<div class="aside-card"><p class="aside-title">Muốn bác sĩ xem trực tiếp?</p>'
                 f'<p class="aside-text">Chọn một khung giờ, phòng khám gọi lại xác nhận. Bạn có thể đặt bằng tên gọi khác.</p>'
                 f'{buttons(a["btns"] or ["Đặt lịch khám"], r, info["dv"])}{dong_dia_chi()}</div>')
        if a["pkg"]:
            aside += pkg_card(a["pkg"], r)
        qz = QUIZ_FOR_ARTICLE.get(f"{key}/{a['slug']}")
        if qz:
            aside += quiz_aside(qz, r)
        review = ("Nội dung để tham khảo, không thay cho việc khám trực tiếp." if a["draft"] else
                  f'Bài viết được {inline("[Học vị] [Tên bác sĩ]")} kiểm duyệt. Nội dung để tham khảo, không thay cho việc khám trực tiếp.')
        body_html = f"""
<div class="wrap">
<nav class="crumbs" aria-label="Vị trí trang"><a href="../">Trang chủ</a><span aria-hidden="true">/</span><a href="./">{info["name"]}</a></nav>
</div>
<article class="wrap article">
<header class="article-head">
<h1>{inline(a["name"])}</h1>
<p class="deck">{inline(a["headline"])}</p>
{quick_box(key, a, r, info["dv"])}</header>
<div class="article-grid">
<div class="prose">
<div class="lead">{lead}</div>
{"".join(video_card(v, r, 2) for v in article_videos(f"{key}/{a['slug']}", "dau"))}
{main}
{"".join(video_card(v, r, 2) for v in article_videos(f"{key}/{a['slug']}", "cuoi"))}
<p class="review-note">{review}</p>
</div>
<aside class="article-aside">{aside}</aside>
</div>
</article>
<section class="wrap more">
<h2 class="h3">Bài khác trong phân khu {info["name"]}</h2>
<ul class="more-list">{others}</ul>
</section>
"""
        lead_txt = " ".join(b for b in body[:idx])
        title = txt(a["seo_title"]) if a["seo_title"] else f"{a['name']}: {clean(a['headline']).rstrip('.')}"[:90]
        desc = txt(a["desc"]) if a["desc"] else first_sentences(lead_txt)
        page(f"{key}/{a['slug']}.html", title, desc, body_html, active="chuyen-khoa",
             schema=article_schema(key, info, a, desc, body[idx:]))
    return arts


def overview_page(key, info, chung, arts):
    r = "../"
    if info["sec"]:
        sec = section(chung, info["sec"])
        bl = [b for b in blocks(sec) if not b.startswith("Duyệt:")]
        h1 = clean(bl[0].split(":", 1)[1]).strip().strip("*")
        rest = bl[1:]
    else:
        h1 = "Khám và xét nghiệm bệnh lây truyền qua đường tình dục, kín đáo và đúng thời điểm"
        rest = [
            "Tiểu buốt ra mủ, nốt lạ hay vết loét vùng kín, hoặc chỉ là nỗi lo sau một lần quan hệ không an toàn. Nhiều bệnh lây qua đường tình dục không gây triệu chứng trong thời gian dài, chỉ xét nghiệm mới phát hiện.",
            "Bạn không cần kể hết ngay từ đầu. Bác sĩ hỏi từng câu, xét nghiệm đúng thời điểm, giải thích kết quả và hướng dẫn cả việc báo cho bạn tình khi cần.",
            "**Cần đi ngay trong 72 giờ:** nếu vừa có nguy cơ nhiễm HIV, ví dụ quan hệ không bao cao su với người không rõ tình trạng hoặc bao cao su bị rách, hãy gọi [số điện thoại] để được chỉ nơi có thuốc phòng lây nhiễm sau phơi nhiễm.",
            "Gói liên quan: Tầm soát bệnh lây qua đường tình dục",
            "Nút: Đặt lịch khám kín · Hỏi kín qua Zalo",
        ]
    intro, groups, urgent, pkgs, btns = [], [], "", [], []
    cur = None
    for b in rest:
        if b.startswith("### "):
            cur = [b[4:].strip(), []]
            groups.append(cur)
        elif b.startswith("**Cần"):
            urgent = b
        elif b.startswith("Gói liên quan:"):
            pkgs = [x.strip() for x in b.split(":", 1)[1].split("·")]
        elif b.startswith("Nút:"):
            btns = [x.strip() for x in b.split(":", 1)[1].split("·")]
        elif cur:
            cur[1].append(b)
        else:
            intro.append(b)
    grp_html = "".join(
        f'<div class="topic"><h2 class="h3">{inline(t)}</h2>{render(BR2.join(body))}</div>' for t, body in groups)
    cards = "".join(
        f'<a class="art-card" href="{a.get("url") or a["slug"] + ".html"}"><span class="art-name">{inline(a["name"])}</span>'
        f'<span class="art-deck">{inline(a["headline"])}</span><span class="art-more">Đọc bài</span></a>'
        for a in arts)
    urgent_html = f'<div class="urgent">{render(urgent)}</div>' if urgent else ""
    pk_html = ""
    if pkgs:
        links = "".join(
            f'<a class="pkg-chip" href="{r}goi-kham.html#{pkg_id(p)}">{inline(p)}<span>{inline(price(pkg_id(p)))}</span></a>'
            for p in pkgs)
        pk_html = f'<div class="pkg-chips"><p class="pkg-label">Gói khám liên quan</p>{links}</div>'
    quiz_html = ('<div class="quiz-doi">' + "".join(quiz_aside(q, r) for q in info["quiz"]) + "</div>") if info.get("quiz") else ""
    note = '<p class="review-note">Nội dung để tham khảo, không thay cho việc khám trực tiếp.</p>' if info.get("draft") else ""
    seo = SEO.get(info["seo"], (f"{info['name']}", ""))
    body = f"""
<section class="wrap pk-hero pk-{key}">
<nav class="crumbs" aria-label="Vị trí trang"><a href="../">Trang chủ</a><span aria-hidden="true">/</span><span>{info["name"]}</span></nav>
<h1 class="display-2">{inline(h1)}</h1>
<div class="pk-intro">{render(BR2.join(intro))}</div>
{buttons(btns or ["Đặt lịch khám"], r, info["dv"])}
</section>
<section class="wrap pk-articles">
<h2 class="h2">Bài theo từng bệnh</h2>
<div class="art-grid">{cards}</div>
</section>
{f'<section class="wrap pk-topics"><div class="topic-grid">{grp_html}</div></section>' if grp_html else ""}
<section class="wrap pk-foot">{urgent_html}{pk_html}{quiz_html}{note}</section>
"""
    page(f"{key}/index.html", rep(seo[0]), rep(seo[1]) or first_sentences(" ".join(intro)), body,
         active="chuyen-khoa")


# ---------------------------------------------------------------- trang chủ

# Ảnh thật của bác sĩ khi làm việc. Phần cơ thể và thông tin người bệnh đã được cắt hoặc làm mờ.
WORK_PHOTOS = [
    ("bs-vi-phau-2.jpg", 1280, 740, "Vi phẫu dưới kính hiển vi phẫu thuật cùng ê-kíp phòng mổ"),
    ("bs-phong-mo.jpg", 640, 800, "Bác sĩ Đoàn Anh Sang trong phòng mổ"),
    ("bs-thu-thuat.jpg", 900, 889, "Trực tiếp làm thủ thuật tiết niệu, nam khoa"),
    ("bs-vi-phau.jpg", 900, 881, "Phẫu thuật qua kính hiển vi phóng đại"),
]


FACADE_PHOTOS = [
    ("pk-mat-tien.jpg", 1000, 1095, "Ban ngày: số 128 Đường số 29, ngay cạnh một nhà thuốc"),
    ("pk-mat-tien-dem.jpg", 900, 1583, "Buổi tối: biển đèn xanh Thận, Tiết niệu, Nam khoa"),
]


def photo_grid(r, photos, cls):
    figs = "".join(
        f'<figure class="work-fig"><img src="{r}assets/img/{f}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(c)}">'
        f'<figcaption>{html.escape(c)}</figcaption></figure>'
        for f, w, h, c in photos if (ROOT / "assets/img" / f).exists())
    return f'<div class="{cls}">{figs}</div>' if figs else ""


def work_gallery(r, n=3, cls="work-grid"):
    figs = "".join(
        f'<figure class="work-fig"><img src="{r}assets/img/{f}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(c)}">'
        f'<figcaption>{html.escape(c)}</figcaption></figure>'
        for f, w, h, c in WORK_PHOTOS[:n] if (ROOT / "assets/img" / f).exists())
    return f'<div class="{cls}">{figs}</div>' if figs else ""


def map_iframe():
    """Bản đồ Google nhúng theo địa chỉ, hoặc mã nhúng riêng trong thong-tin.json (ban_do_iframe)."""
    custom = CFG.get("ban_do_iframe", "").strip()
    if custom:
        return custom
    addr = rep("[địa chỉ]")
    return (f'<iframe src="https://www.google.com/maps?q={quote(addr)}&amp;hl=vi&amp;z=16&amp;output=embed" '
            f'title="Bản đồ đường đến {html.escape(CLINIC)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>')


# Video hiện ở trang chủ, theo thứ tự (mã trong video.json). Video đang ẩn thì tự bỏ qua.
HOME_VIDEOS = ["cat-bao-quy-dau-tam", "sua-dau-nanh", "tieu-kho-sau-xuat-tinh", "giam-ham-muon", "tinh-dich-vang-duc", "thuc-pham-yeu-sinh-ly"]


def home(chung):
    zx = NEWTAB
    tel_show = html.escape(TEL_SHOW)
    doc_name = inline(rep("[Học vị] [Tên bác sĩ]"))
    clinic = inline("[Tên phòng khám]")
    cta = (f'<div class="btn-row"><a class="btn btn-primary btn-lg" href="dat-lich.html">{ICON_CAL}Đặt lịch khám</a>'
           f'<a class="btn btn-soft btn-lg" href="{ZALO_HREF}"{zx}>{ICON_CHAT}Hỏi kín qua Zalo</a></div>')

    def anh(name, w, h, alt, cls="", lazy=True):
        tai = 'loading="lazy"' if lazy else 'fetchpriority="high"'
        lop = f' class="{cls}"' if cls else ""
        return f'<img src="assets/img/{name}" width="{w}" height="{h}" alt="{html.escape(alt)}"{lop} {tai}>'

    # Hành trình dọc hệ tiết niệu. Thứ tự phải khớp với các điểm dừng K trong assets/js/trang-chu.js
    areas = [
        ("tiet-nieu", "Thận và niệu quản", "Tiểu buốt, tiểu máu, sỏi thận, tuyến tiền liệt ở nam giới lớn tuổi", "Tiểu buốt, tiểu máu, sỏi thận", ["Tiểu buốt", "Sỏi thận", "Tiểu ra máu", "Tuyến tiền liệt"], "a25"),
        ("nam-khoa", "Tuyến tiền liệt", "Chuyện chăn gối, bao quy đầu, mong con, giảm ham muốn khi có tuổi", "Rối loạn cương, xuất tinh sớm, bao quy đầu", ["Rối loạn cương", "Xuất tinh sớm", "Hiếm muộn", "Bao quy đầu"], "c16"),
        ("nieu-nu", "Bàng quang và sàn chậu", "Són tiểu sau sinh, viêm đường tiểu hay tái lại, sa nặng vùng kín", "Són tiểu, viêm đường tiểu, sa tạng chậu", ["Són tiểu", "Sau sinh", "Sa tạng chậu", "Viêm tái phát"], "b17"),
        ("benh-lay-qua-duong-tinh-duc", "Niệu đạo", "Tiểu ra mủ, nốt lạ, vết loét, lo lắng sau quan hệ không an toàn", "Lậu, giang mai, sùi mào gà", ["Lậu", "Giang mai", "Sùi mào gà", "Xét nghiệm kín"], "c32"),
        ("bang-quang-chuc-nang", "Cơ bàng quang và cơ thắt", "Tiểu gấp, tiểu đêm, són tiểu, tiểu khó, ở cả nam và nữ", "Tiểu gấp, tiểu đêm, són tiểu, bí tiểu", ["Bàng quang tăng hoạt", "Són tiểu", "Bí tiểu", "Bàng quang thần kinh"], "d17"),
    ]
    areas = [(k, PHAN_KHU[k]["name"], *x) for k, *x in areas]
    assert [k for k, *_ in areas] == list(PHAN_KHU)
    ten = [n if i == 0 else n[0].lower() + n[1:] for i, (_, n, *_) in enumerate(areas)]
    ten5 = ", ".join(ten[:-1]) + " và " + ten[-1]
    nam5 = "".join(f'<li><a href="{k}/"><img src="assets/img/giai-phau/o-{h}.webp" width="480" height="400" alt="" loading="lazy"><b>{n}</b>{dn(t, g)}</a></li>'
                   for k, n, _, t, g, _, h in areas)
    areas_html = "".join(
        f'<article><p class="vi-tri">{v}</p><h3>{n}</h3><p>{dn(t, g)}</p><ul>{"".join(f"<li>{x}</li>" for x in tags)}</ul>'
        f'<a class="btn btn-soft" href="{k}/">{dn("Xem " + n[0].lower() + n[1:], "Xem chi tiết")}</a></article>' for k, n, v, t, g, tags, _ in areas)
    dots = "".join(f'<button type="button" aria-label="{n}"></button>' for _, n, *_ in areas)
    # Ghi chú trên hình 3D: điểm dừng (0 đến 4), tên, vị trí trên hình tính theo phần trăm, "t" là chữ nằm bên trái
    marks = [
        (0, "Thận", 58.8, 40, ""), (0, "Niệu quản", 34.8, 73, ""),
        (1, "Bàng quang", 52, 41, "t"), (1, "Tuyến tiền liệt", 58, 57, ""),
        (2, "Tử cung", 51, 41, ""), (2, "Bàng quang", 40, 54, "t"), (2, "Cơ sàn chậu", 60, 67, "t"),
        (3, "Tuyến tiền liệt", 62, 50, ""), (3, "Niệu đạo", 44, 57.6, "t"),
(4, "Cơ bàng quang", 50, 26, ""), (4, "Cơ thắt niệu đạo", 54.5, 80, ""), (4, "Cơ sàn chậu", 64, 66, ""),
    ]
    marks_html = "".join(f'<b class="{c}" data-k="{k}" data-x="{x}" data-y="{y}">{n}</b>' for k, n, x, y, c in marks)

    statement = "Một bác sĩ chuyên khoa đi cùng bạn từ lúc đặt lịch đến khi ra về, chi phí rõ ràng và thông tin được giữ kín."
    promises = [
        ("Chỉ có bác sĩ và bạn trong phòng", "Bạn nói chuyện riêng với bác sĩ, không có ai khác nghe."),
        ("Đến đúng giờ là được khám", "Đặt theo khung giờ, có cả buổi tối và cuối tuần. Không ngồi chờ giữa đông người."),
        ("Chị em có nơi khám riêng", "Chuyện tiểu tiện và sàn chậu được khám ở một nơi, không phải đi vòng nhiều chuyên khoa."),
    ]
    pr_html = "".join(f"<li><b>{inline(a)}</b><p>{inline(b)}</p></li>" for a, b in promises)

    steps = [
        ("pk-le-tan.jpg", 960, 1200, "Quầy tiếp đón", "Đặt lịch hoặc nhắn Zalo", "Chọn khung giờ, để lại số điện thoại. Dùng tên gọi khác cũng được.", "Chọn giờ, để lại số điện thoại."),
        ("bac-si-2.jpg", 1000, 1250, "Bác sĩ Đoàn Anh Sang tại bàn khám", "Gặp bác sĩ, khám riêng", "Trong phòng chỉ có bác sĩ và bạn. Không qua tư vấn viên.", "Chỉ có bác sĩ và bạn trong phòng."),
        ("pk-sieu-am.jpg", 960, 1200, "Phòng siêu âm riêng", "Xét nghiệm, siêu âm tại chỗ", "Phần làm thêm được báo giá trước, bạn đồng ý mới làm.", "Báo giá trước, bạn đồng ý mới làm."),
        ("pk-phong-cho.jpg", 960, 1200, "Khu chờ sạch, thoáng", "Hiểu rõ bệnh rồi ra về", "Còn thắc mắc thì hỏi lại qua Zalo. Tin nhắn xác nhận không ghi tên bệnh.", "Còn thắc mắc thì hỏi lại qua Zalo."),
    ]
    steps_html = "".join(f"<li><div><h3>{t}</h3><p>{dn(p, g)}</p></div>{anh(i, w, h, c)}</li>" for i, w, h, c, t, p, g in steps)

    by_id = {v["ma"]: v for v in VIDEOS}
    vids = "".join(video_card({**by_id[m], "loi": by_id[m]["loi"][:1]}, "") for m in HOME_VIDEOS if m in by_id)

    pk_rows, seen = [], set()
    for p in PKGS:
        if p["group"] in GROUPS:
            if p["group"] in seen:
                continue
            seen.add(p["group"])
            g = GROUPS[p["group"]]
            pid, name = g[0], g[1]
            who = "Kiểm tra định kỳ, sinh lý và nội tiết, hiếm muộn. Ba mức để chọn." if p["group"] == "nam-khoa" else p["who"]
        else:
            pid, name, who = p["id"], p["name"], p["who"]
        pk_rows.append(f'<a href="goi-kham.html#{pid}"><b>{inline(name)}</b><span>{inline(who)}</span><strong>{inline(price(pid))}</strong></a>')

    quizzes = "".join(f'<li><a href="tu-kiem-tra/{q["slug"]}.html"><b>{q["short"]}</b><span>{len(q["qs"])} câu{dn(", khoảng 2 phút")}</span></a></li>' for q in QUIZZES)

    qa = [
        ("Tôi ngại, có thể hỏi trước mà không xưng tên không?", f"Có. Bạn nhắn Zalo hoặc gọi {TEL_SHOW}, kể sơ qua tình trạng. Phòng khám sẽ cho biết nên khám chuyên khoa nào và cần chuẩn bị gì."),
        ("Thông tin khám của tôi có được giữ kín không?", "Có. Bạn đặt lịch bằng tên gọi khác cũng được. Tin nhắn xác nhận không ghi tên bệnh, và hồ sơ chỉ bác sĩ điều trị được xem."),
        ("Có bắt buộc mua gói khám không?", "Không. Bạn có thể khám lẻ với phí khám [số tiền]. Gói khám dành cho ai muốn tầm soát đầy đủ và biết trước tổng chi phí."),
        ("Phụ nữ có khám ở đây được không?", "Được. Phòng khám khám són tiểu, tiểu gấp, viêm đường tiểu tái phát và sa tạng chậu mức độ nhẹ, trung bình."),
        ("Tôi đi cùng vợ (hoặc chồng) được không?", "Được. Nếu bạn muốn nói chuyện riêng với bác sĩ trước, cứ báo với nhân viên lúc đến."),
        ("Sau quan hệ không an toàn, khi nào nên xét nghiệm?", f"Nếu nguy cơ nhiễm HIV mới trong 72 giờ, gọi ngay {TEL_SHOW} để được chỉ nơi có thuốc dự phòng. Các xét nghiệm khác có thời điểm riêng, phòng khám sẽ hẹn đúng ngày."),
    ]
    faq_html = "".join(
        f'<details class="faq"{" open" if i == 0 else ""}><summary>{inline(q)}</summary><p>{inline(a)}</p></details>'
        for i, (q, a) in enumerate(qa))

    hours_short = HOURS[0][1].split(" đến ")[-1] if HOURS and " đến " in HOURS[0][1] else "[giờ]"
    seo = SEO.get("Trang chủ", ("[Tên phòng khám]: Tiết niệu, Nam khoa, Niệu nữ", ""))
    body = f"""
<section class="dau"><canvas id="nuoc" aria-hidden="true"></canvas>
<div class="w">
<div class="dau-chu">
<h1><span><i>Khó nói không</i></span> <span><i>có nghĩa là phải</i></span> <span><i>chịu đựng.</i></span></h1>
<p>{dn(f"Phòng khám chuyên {ten5} tại phường An Lạc (Bình Tân cũ), TP.HCM. Mỗi lượt khám chỉ có bác sĩ và bạn trong phòng.", "Khám riêng với bác sĩ, có buổi tối và cuối tuần.")}</p>
{cta}
{dong_dia_chi()}
</div>
<div class="bs">{anh("bs-khoanh-tay.webp", *(840, 1255), f"{rep('[Học vị] [Tên bác sĩ]')}, {rep('[Tên phòng khám]')}", lazy=False)}
<div class="nhan n1"><b>{doc_name}</b>Phó Trưởng khoa Ngoại Tiết niệu, Bệnh viện Nguyễn Trãi</div>
<div class="nhan n2" id="gio-mo"><b>Giờ khám</b>Ngày thường mở đến {inline(hours_short)}</div>
<a class="nhan n3" href="dat-lich.html">{html.escape(POPULAR.get("ten", ""))}<b>{html.escape(POPULAR.get("gia", ""))}</b></a>
</div>
</div>
</section>
<div class="w ve">
<aside class="ticket" data-ticket aria-labelledby="t-title">
<h2 class="t-title" id="t-title">Chọn giờ bạn muốn đến</h2>
<div class="t-days" role="group" aria-label="Chọn ngày"></div>
<div class="t-slots"><a class="t-slot" style="grid-column:1/-1" href="dat-lich.html">Xem các khung giờ khám</a></div>
<p class="t-foot">{dn("Bấm một giờ, để lại số điện thoại là xong. Phòng khám gọi lại xác nhận. ")}Cần gấp, gọi <a href="{TEL_HREF}">{tel_show}</a>.</p>
</aside>
</div>

<section class="nam5" id="chuyen-khoa"><div class="w"><h2>5 chuyên ngành chính</h2><ul>{nam5}</ul></div></section>

<section class="cau"><div class="w">
<p class="cau-lon" data-chu>{" ".join(f"<span>{x}</span>" for x in statement.split())}</p>
<ul>{pr_html}</ul>
</div></section>

<section class="hanh" id="hanh-trinh"><div class="dinh">
<div class="hinh" role="img" aria-label="Hình giải phẫu 3D hệ tiết niệu: thận, niệu quản, bàng quang, tử cung, sàn chậu, tuyến tiền liệt, niệu đạo, bàng quang cắt dọc thấy bên trong"><img src="assets/img/giai-phau/a00-l.webp" width="1575" height="1400" alt="" loading="lazy"><canvas></canvas>{marks_html}</div>
<small class="nguon">Hình 3D minh họa. <a href="#nguon-hinh">Nguồn hình</a></small>
<div class="w">
<div class="mo-dau"><h2>Bạn đang gặp chuyện gì?</h2><p>{dn("Những vấn đề này rất hay gặp và nhiều trường hợp cải thiện được, nhất là khi khám sớm. Cuộn xuống để đi dọc hệ tiết niệu, dừng ở chỗ giống bạn nhất.", "Cuộn xuống, dừng ở chỗ giống bạn nhất.")}</p></div>
<div class="khoa">{areas_html}</div>
<div class="cham" role="group" aria-label="Chọn chuyên khoa">{dots}</div>
</div></div></section>

<section class="mo" id="bac-si"><div class="dinh">
{anh("bs-vi-phau-rong.webp", *(1200, 1120), "Bác sĩ Đoàn Anh Sang vi phẫu dưới kính hiển vi phẫu thuật")}
<div class="w"><div><h2>Bác sĩ trực tiếp phẫu thuật, không chỉ khám</h2><p class="mo-ghi">Ảnh thật trong phòng mổ. Phần người bệnh đã được cắt bỏ để giữ riêng tư.</p></div>
<div class="mo-hs"><ul>
<li>Thạc sĩ Ngoại tiết niệu, Đại học Y Dược TP.HCM</li>
<li>Bác sĩ chuyên khoa II Ngoại tiết niệu - nam học, Đại học Y khoa Phạm Ngọc Thạch</li>
<li>Đề tài chuyên khoa II về phục hồi kiểm soát đi tiểu sau phẫu thuật nội soi cắt tuyến tiền liệt tận gốc</li>
<li>Chứng chỉ hành nghề số 056029/HCM-CCHN</li>
</ul><a class="btn btn-soft" href="bac-si.html">Xem hồ sơ bác sĩ</a></div></div>
</div></section>

<section class="phim"><div class="w phim-dau"><h2>Bác sĩ trả lời qua video</h2><div class="mui"><button type="button" data-d="-1" aria-label="Video trước">‹</button><button type="button" data-d="1" aria-label="Video sau">›</button></div></div>
<div class="phim-hang" tabindex="0" role="group" aria-label="Video của bác sĩ">{vids}</div></section>

<section class="buoi" id="phong-kham"><div class="w"><h2>Một buổi khám diễn ra thế nào</h2><ol>{steps_html}</ol></div></section>

<section class="gia" id="goi-kham"><div class="w"><h2>Gói khám, giá trọn gói</h2><p class="dan">{dn("Chưa biết nên làm xét nghiệm gì thì chọn một gói. Mỗi gói ghi rõ từng mục và tổng chi phí.", "Mỗi gói ghi rõ từng mục và tổng chi phí.")}</p>
<div class="bang">{"".join(pk_rows)}</div>
<p class="gia-le"><b>Chỉ muốn gặp bác sĩ trước?</b> Không bắt buộc mua gói. Khám lẻ {inline("[số tiền]")}, khám kèm siêu âm {html.escape(POPULAR.get("gia", ""))}. {dn("Bác sĩ chỉ cho làm thêm xét nghiệm khi thật sự cần. ")}<a class="link-strong" href="goi-kham.html">Xem các mục trong từng gói</a></p></div></section>

<section class="tu-kt" id="tu-kiem-tra"><div class="w"><h2>Chưa chắc có nên đi khám?</h2><p class="dan">{dn("Trả lời vài câu hỏi bác sĩ vẫn dùng khi khám, biết ngay mình đang ở mức nào. Không cần để lại tên, câu trả lời không gửi đi đâu.", "Trả lời vài câu, biết mình ở mức nào. Không cần để lại tên.")}</p><ul>{quizzes}</ul></div></section>

<section class="hoi" id="hoi-dap"><div class="w"><div><h2>Những điều người bệnh hay hỏi</h2><p class="dan">{dn("Chưa thấy câu của bạn? Nhắn Zalo, phòng khám trả lời riêng, không cần xưng tên.", "Nhắn Zalo để hỏi riêng, không cần xưng tên.")}</p><a class="btn btn-zalo" href="{ZALO_HREF}"{zx}>{ICON_CHAT}Hỏi qua Zalo</a></div>
<div class="faq-list" data-accordion>
{faq_html}
<a class="link-strong" href="hoi-dap.html">Đọc thêm bài hỏi đáp cùng bác sĩ</a>
</div></div></section>

<section class="den"><div class="dinh"><div class="w">
<div><h2>Tan làm rồi ghé, phòng khám vẫn sáng đèn.</h2><p class="dong-ho" aria-hidden="true">16:30</p>
{cta}
<dl>
<div><dt>Địa chỉ</dt><dd>{inline("[địa chỉ]")}{LANDMARK_HTML}</dd></div>
<div><dt>Giờ khám</dt><dd>{HOURS_LINES}</dd></div>
<div><dt>Điện thoại và Zalo</dt><dd><a href="{TEL_HREF}">{tel_show}</a></dd></div>
<div><dt>Giấy phép hoạt động</dt><dd>Số {inline(LICENSE)}, Sở Y tế {inline("[tỉnh/thành]")} cấp</dd></div>
</dl>
<p class="duong"><a class="link-strong" href="{chi_duong()}"{NEWTAB}>Chỉ đường từ chỗ bạn</a><a class="link-strong" href="lien-he.html">Xem bản đồ và cách nhận biết phòng khám</a></p></div>
<div class="mat-tien">{anh("pk-ngay.webp", *(900, 1155), "Mặt tiền phòng khám ban ngày, số 128 Đường số 29")}{anh("pk-dem.webp", *(900, 1155), "Mặt tiền phòng khám buổi tối, biển đèn xanh Thận, Tiết niệu, Nam khoa", cls="dem")}</div>
</div></div></section>
<p class="w nguon-hinh" id="nguon-hinh">Hình giải phẫu 3D: BodyParts3D © The Database Center for Life Science; Human Reference Atlas 3D Reference Organs, HuBMAP; mô hình nữ chỉnh bởi <a href="https://github.com/MervinR07/open-anatomy-3d" target="_blank" rel="noopener">open-anatomy-3d</a>. Giấy phép <a href="https://creativecommons.org/licenses/by/4.0/deed.vi" target="_blank" rel="noopener">CC BY 4.0</a>. Phòng khám đã dựng lại màu, ánh sáng và lược bớt chi tiết để dễ nhìn.</p>
"""
    page("index.html", rep(seo[0]), rep(seo[1]), body, body_cls="home", schema=clinic_schema(), them="trang-chu")


# ---------------------------------------------------------------- gói khám

def goi_kham(chung):
    sec = section(chung, "Gói khám và tầm soát")
    bl = blocks(sec)
    h1 = clean(bl[0].split(":", 1)[1]).strip().strip("*")
    intro = bl[1]

    def items(lst):
        return "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in lst) + "</ul>"

    def extra(p):
        if not p["extra"]:
            return ""
        return (f'<div class="pf-extra"><p class="pf-label">Làm thêm khi bác sĩ thấy cần, báo giá trước</p>'
                f'{items(p["extra"])}</div>')

    def tier(p, featured):
        label = p["tier"] or p["name"]
        return f"""<article class="tier{' is-featured' if featured else ''}" id="{p['id']}">
<header class="tier-head"><h3 class="tier-name">{inline(label)}</h3><p class="tier-short">{inline(p['short'])}</p></header>
<p class="tier-price">{inline(price(p['id']))}</p>
<p class="tier-who">{inline(p['who'])}</p>
<a class="btn {'btn-primary' if featured else 'btn-soft'}" href="dat-lich.html?goi={p['id']}">Đặt gói {inline(label.lower())}</a>
<div class="tier-body"><p class="pf-label">{inline(p['base']) if p['base'] else 'Gồm'}</p>{items(p['items'])}{extra(p)}</div>
</article>"""

    def single(p):
        return f"""<article class="pkg-full" id="{p['id']}">
<div class="pf-main"><h2 class="pf-name">{inline(p['name'])}</h2>
<p class="pf-short">{inline(p['short'])}</p>
<p class="pf-who"><span>Dành cho</span>{inline(p['who'])}</p>
<div class="pf-gom"><p class="pf-label">Gồm</p>{items(p['items'])}</div>
{extra(p)}</div>
<div class="pf-side"><p class="pf-price">{inline(price(p['id']))}</p><p class="pf-note">Giá trọn gói</p>
<a class="btn btn-primary" href="dat-lich.html?goi={p['id']}">Đặt gói này</a>
<a class="pf-ask" href="{ZALO_HREF}"{NEWTAB}>Hỏi về gói này qua Zalo</a></div>
</article>"""

    sections, jump, seen = [], [], set()
    for p in PKGS:
        g = p["group"]
        if g in GROUPS:
            if g in seen:
                continue
            seen.add(g)
            anchor, _, title, lead = GROUPS[g]
            mem = group_members(g)
            feat = 1 if len(mem) == 3 else -1
            jump.append(f'<a href="#{anchor}">{inline(title)}</a>')
            sections.append(f"""<section class="wrap tiers-wrap" id="{anchor}">
<div class="tiers-head"><h2 class="h2">{inline(title)}</h2><p>{inline(lead)}</p></div>
<div class="tiers tiers-{len(mem)}">{"".join(tier(m, i == feat) for i, m in enumerate(mem))}</div>
</section>""")
        else:
            jump.append(f'<a href="#{p["id"]}">{inline(p["name"])}</a>')
            sections.append(f'<section class="wrap pkg-fulls">{single(p)}</section>')

    rest = sec[sec.find("### Chuẩn bị"):].replace("Nút dưới mỗi gói: Đặt gói này", "")
    seo = SEO.get("Gói khám", ("Gói khám", ""))
    body = f"""
<section class="wrap page-hero">
<h1 class="display-2">{inline(h1)}</h1>
<p class="page-intro">{inline(intro)}</p>
<nav class="pkg-jump" aria-label="Chọn nhanh gói khám">{"".join(jump)}</nav>
</section>
{"".join(sections)}
<section class="wrap prose-page"><div class="prose">{render(rest)}</div></section>
"""
    page("goi-kham.html", rep(seo[0]), rep(seo[1]), body, active="goi-kham")


# ---------------------------------------------------------------- bác sĩ

def bac_si(chung):
    sec = section(chung, "Hồ sơ bác sĩ")
    subs = dict(subsections(sec))
    head = blocks(subs["Đầu trang"])
    name, role, license_ = head[1], head[2], head[3]
    parts = []
    for t in ["Giới thiệu ngắn", "Quá trình đào tạo và công tác", "Thế mạnh chuyên môn",
              "Nghiên cứu, báo cáo khoa học và chứng chỉ"]:
        parts.append(f"<h2>{inline(t)}</h2>{render(subs[t])}")
    quote = blocks(subs["Lời bác sĩ"])[0]
    seo = SEO.get("Hồ sơ bác sĩ", ("Hồ sơ bác sĩ", ""))
    body = f"""
<section class="wrap doc-hero">
{portrait("")}
<div class="doc-head">
<p class="muted">Người khám cho bạn</p>
<h1 class="display-2">{inline(name)}</h1>
<p class="doc-role">{inline(role)}</p>
<p class="doc-license">{inline(license_)}</p>
<blockquote class="doctor-quote">{inline(quote)}</blockquote>
<div class="btn-row"><a class="btn btn-primary" href="dat-lich.html">Đặt lịch khám với bác sĩ</a></div>
</div>
</section>
<section class="wrap prose-page"><div class="prose">{"".join(parts)}</div></section>
<section class="wrap work work-page">
<div class="row-head"><h2 class="h2">Hình ảnh làm việc</h2><p>Ảnh thật trong phòng mổ và phòng thủ thuật. Phần người bệnh đã được cắt bỏ hoặc làm mờ để giữ riêng tư.</p></div>
{work_gallery("", 4, "work-grid work-grid-4")}
</section>
"""
    page("bac-si.html", rep(seo[0]), rep(seo[1]), body, active="bac-si", schema=physician_schema(name, role))


# ---------------------------------------------------------------- hỏi đáp

QA_GROUP = {1: "bang-quang-chuc-nang", 2: "nieu-nu", 3: "tiet-nieu", 4: "benh-lay-qua-duong-tinh-duc",
            5: "benh-lay-qua-duong-tinh-duc", 6: "benh-lay-qua-duong-tinh-duc", 7: "benh-lay-qua-duong-tinh-duc",
            8: "benh-lay-qua-duong-tinh-duc"}


def hoi_dap(chung):
    lib = section(chung, "Thư viện hỏi đáp")
    items = []
    for t, body in subsections(lib):
        m = re.match(r"Bài mẫu (\d+): (.*)", t)
        if not m:
            continue
        n = int(m.group(1))
        body = re.split(r"\nCuối mỗi bài:", body)[0]
        g = QA_GROUP.get(n, "nam-khoa")
        items.append(f"""<details class="qa" id="bai-{n}" data-group="{g}">
<summary>{inline(m.group(2))}<span class="qa-tag">{PHAN_KHU[g]["name"]}</span></summary>
<div class="qa-body prose">{render(body)}
<p class="review-note">Bài viết được {inline("[Học vị] [Tên bác sĩ]")} kiểm duyệt. Nội dung để tham khảo, không thay cho việc khám trực tiếp.</p>
<a class="btn btn-primary" href="dat-lich.html?dv={PHAN_KHU[g]["dv"]}">Đặt lịch khám</a></div>
</details>""")
    faq_sec = section(chung, "Câu hỏi thường gặp", 3)
    fb = blocks(faq_sec)
    faqs = []
    pairs = []
    for i in range(0, len(fb) - 1, 2):
        q = fb[i].strip("*")
        pairs.append((txt(q), txt(fb[i + 1])))
        faqs.append(f'<details class="faq"><summary>{inline(q)}</summary><p>{inline(fb[i + 1])}</p></details>')
    chips = '<button type="button" class="chip is-on" data-filter="">Tất cả</button>' + "".join(
        f'<button type="button" class="chip" data-filter="{k}">{v["name"]}</button>' for k, v in PHAN_KHU.items())
    seo = SEO.get("Hỏi đáp", ("Hỏi đáp", ""))
    body = f"""
<section class="wrap page-hero">
<h1 class="display-2">Hỏi đáp cùng bác sĩ</h1>
<p class="page-intro">Câu trả lời ngắn cho những điều người bệnh hay hỏi. Nếu chưa thấy câu của mình, bạn <a class="link-strong" href="#hoi-an-danh">gửi câu hỏi ẩn danh</a> hoặc nhắn Zalo {inline(TEL_SHOW)}, không cần xưng tên. Bạn cũng có thể <a class="link-strong" href="#video">xem video bác sĩ trả lời</a>.</p>
</section>
<section class="wrap qa-wrap">
<div class="chips" role="group" aria-label="Lọc theo chuyên khoa">{chips}</div>
<div class="qa-list" data-qa>{"".join(items)}</div>
</section>
<section class="wrap block video-block" id="video">
<div class="row-head"><h2 class="h2">Bác sĩ trả lời qua video</h2><p>Video ngắn, mỗi video chừng nửa phút trở lại, có tiếng.</p></div>
<div class="video-row" tabindex="0" role="region" aria-label="Danh sách video">{"".join(video_card(v, "") for v in VIDEOS)}</div>
</section>
{ask_form()}
<section class="wrap block faq-block">
<div class="faq-side"><h2 class="h2">Về việc đặt lịch và chi phí</h2></div>
<div class="faq-list" data-accordion>{"".join(faqs)}</div>
</section>
"""
    page("hoi-dap.html", rep(seo[0]), rep(seo[1]), body, active="hoi-dap",
         schema=[faq_schema(pairs)] + [video_schema(v) for v in VIDEOS])


# ---------------------------------------------------------------- liên hệ

def lien_he(chung):
    iframe = CFG.get("ban_do_iframe", "").strip()
    addr = rep("[địa chỉ]")
    if not iframe:
        iframe = map_iframe()
    map_html = f'<div class="map">{iframe}</div>'
    body = f"""
<section class="wrap contact">
<div class="contact-text">
<h1 class="display-2">Ghé phòng khám</h1>
<dl class="contact-list">
<div><dt>Địa chỉ</dt><dd>{inline("[địa chỉ]")}{LANDMARK_HTML}</dd></div>
<div><dt>Giờ khám</dt><dd>{HOURS_LINES}</dd></div>
<div><dt>Điện thoại và Zalo</dt><dd><a href="{TEL_HREF}">{inline(TEL_SHOW)}</a></dd></div>
<div><dt>Zalo chính thức</dt><dd><a href="{ZALO_HREF}"{NEWTAB}>Nhắn Zalo phòng khám</a></dd></div>
{f"<div><dt>Fanpage Facebook</dt><dd>{FB_LINK}</dd></div>" if FB_LINK else ""}
</dl>
<div class="btn-row"><a class="btn btn-primary" href="{chi_duong()}"{NEWTAB}>{ICON_PIN}Chỉ đường</a><a class="btn btn-soft" href="{html.escape(MAPS_URL)}"{NEWTAB}>Mở Google Maps</a><a class="btn btn-soft" href="{TEL_HREF}">Gọi ngay</a></div>
<p class="muted">Ở Bình Tân, Quận 6, Quận 8 hay Bình Chánh? <a class="link-strong" href="khu-vuc.html">Xem khu vực phục vụ</a></p>
<p class="note">Tư vấn qua Zalo để hướng dẫn bạn đi khám đúng chuyên khoa. Bác sĩ không chẩn đoán hay kê đơn qua tin nhắn. Nếu bạn đang đau dữ dội, sốt cao hoặc không tiểu được, hãy đến cấp cứu ngay.</p>
</div>
{map_html}
</section>
<section class="wrap work facade">
<div class="row-head"><h2 class="h3">Nhận biết phòng khám</h2><p>Tìm biển xanh lá "Thận, Tiết niệu, Nam khoa" trên Đường số 29, ngay cạnh một nhà thuốc.</p></div>
{photo_grid("", FACADE_PHOTOS, "facade-grid")}
</section>
"""
    page("lien-he.html", "Địa chỉ phòng khám tiết niệu, nam khoa ở An Lạc, Bình Tân",
         f"{CLINIC}: 128 đường 29, phường An Lạc, cách đường Tên Lửa 50m. Giờ khám buổi tối và cuối tuần, chỉ đường, số điện thoại, Zalo.", body,
         active="lien-he", schema=clinic_schema())


# ---------------------------------------------------------------- đặt lịch

def dat_lich():
    pills = "".join(
        f'<label class="pill"><input type="radio" name="dich_vu" value="{s}"{" checked" if i == 0 else ""}><span>{s}</span></label>'
        for i, s in enumerate(SERVICES))
    goi_opts = "".join(f'<option value="{p["id"]}">{html.escape(p["name"])}</option>' for p in PKGS)
    body = f"""
<section class="wrap booking">
<div class="booking-head">
<h1 class="display-2">Giữ một khung giờ</h1>
<p class="muted">Đến đúng giờ là được khám, không phải xếp hàng. Có khung giờ buổi tối và cuối tuần.</p>
<div class="booking-alt"><p>Muốn hỏi trước khi đặt, hoặc thích nói chuyện trực tiếp?</p>
<div class="btn-row"><a class="btn btn-zalo" href="{ZALO_HREF}"{NEWTAB}>{ICON_CHAT}Nhắn Zalo</a><a class="btn btn-soft" href="{TEL_HREF}">{ICON_PHONE}Gọi {html.escape(TEL_SHOW)}</a></div>{dong_dia_chi()}</div>
</div>
<form class="booking-card" id="booking" novalidate>
<div class="b-step" id="b-form">
<fieldset class="b-field">
<legend>Bạn muốn khám về</legend>
<div class="pills">{pills}</div>
<label class="b-select" id="goi-wrap" hidden>Chọn gói
<select name="goi"><option value="">Chưa chọn</option>{goi_opts}</select></label>
</fieldset>
<fieldset class="b-field">
<legend>Ngày</legend>
<div class="days" id="days"></div>
</fieldset>
<fieldset class="b-field">
<legend>Khung giờ</legend>
<p class="hint">Mỗi khung giờ chỉ nhận một người.</p>
<div class="slots" id="slots"></div>
<p class="err" id="err-slot" hidden>Chọn một khung giờ để giữ chỗ.</p>
</fieldset>
<fieldset class="b-field">
<legend>Để phòng khám gọi xác nhận</legend>
<label class="b-input">Tên gọi<input type="text" name="ten_goi" autocomplete="nickname" placeholder="Có thể dùng tên khác"></label>
<label class="b-input">Số điện thoại<input type="tel" name="so_dien_thoai" autocomplete="tel" inputmode="tel" placeholder="Số bạn nghe máy được" required></label>
<p class="err" id="err-phone" hidden>Nhập số điện thoại để phòng khám gọi xác nhận.</p>
<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="b-check"><input type="checkbox" name="tin_nhan_kin" value="co" checked>Tin nhắn xác nhận không ghi tên bệnh hay dịch vụ</label>
<label class="b-check"><input type="checkbox" name="dong_y" value="co" required><span>Tôi đồng ý để phòng khám dùng tên gọi và số điện thoại này để liên hệ về lịch khám. <a href="chinh-sach-bao-mat.html" target="_blank" rel="noopener">Chính sách bảo mật</a></span></label>
<p class="err" id="err-consent" hidden>Bạn đánh dấu đồng ý để phòng khám được gọi xác nhận lịch.</p>
</fieldset>
<div class="b-foot">
<p class="b-summary" id="summary" aria-live="polite"></p>
<button class="btn btn-primary btn-lg b-submit" type="submit" id="submit">Giữ khung giờ</button>
<p class="err" id="err-taken" hidden>Khung giờ này vừa có người đặt. Bạn chọn giờ khác nhé, các giờ đã kín đã được làm mờ.</p>
<p class="err" id="err-send" hidden>Chưa gửi được. Bạn gọi {inline(TEL_SHOW)} để giữ chỗ nhé.</p>
</div>
</div>
<div class="b-step" id="b-done" hidden>
<div class="done-card"><p class="muted">Đã giữ chỗ</p><p class="done-slot" id="done-slot"></p><p class="done-day" id="done-day"></p></div>
<h2 class="h3">Đã giữ chỗ cho bạn</h2>
<p class="muted">Phòng khám sẽ gọi để xác nhận lịch. Muốn đổi giờ, bạn gọi {inline(TEL_SHOW)} hoặc nhắn Zalo.</p>
<div class="btn-row"><a class="btn btn-primary gcal-link" href="#" target="_blank" rel="noopener">{ICON_CAL}Thêm vào Google Calendar của bạn</a><a class="btn btn-outline" href="./">Về trang chủ</a></div>
</div>
<div class="b-step" id="b-manual" hidden>
<div class="done-card"><p class="muted">Còn một bước</p><p class="done-slot" id="man-slot"></p><p class="done-day" id="man-day"></p></div>
<h2 class="h3">Gửi yêu cầu cho phòng khám</h2>
<p class="muted">Bấm gửi tin nhắn, nội dung đã soạn sẵn. Hoặc gọi thẳng để giữ chỗ.</p>
<div class="btn-row"><a class="btn btn-primary" id="sms-link" href="#">Gửi tin nhắn</a><a class="btn btn-soft gcal-link" href="#" target="_blank" rel="noopener">{ICON_CAL}Lưu vào Google Calendar</a><a class="btn btn-soft" href="{TEL_HREF}">Gọi {inline(TEL_SHOW)}</a></div>
</div>
</form>
</section>
"""
    page("dat-lich.html", "Đặt lịch khám tiết niệu, nam khoa, có buổi tối", "Chọn khung giờ khám tiết niệu, nam khoa, niệu nữ. Có buổi tối và cuối tuần, đặt bằng tên gọi khác được.",
         body, bar=False, body_cls="booking-page")


def config_js():
    data = dict(tel=TEL, telDisplay=TEL_SHOW, zalo=ZALO, formEndpoint=CFG.get("form_endpoint", "").strip(),
                calendarEndpoint=CFG.get("google_calendar_url", "").strip(),
                slotMinutes=int(CFG.get("phut_moi_luot", 30) or 30),
                clinic=CLINIC, address=rep("[địa chỉ]"),
                slots=CFG.get("khung_gio", []), slotsWeekend=CFG.get("khung_gio_cuoi_tuan") or CFG.get("khung_gio", []),
                weekend=CFG.get("ngay_cuoi_tuan", [0, 6]), eveningFrom=CFG.get("khung_gio_buoi_toi_tu", "17:00"),
                days=int(CFG.get("so_ngay_dat_truoc", 7)), closed=CFG.get("ngay_nghi_trong_tuan", []), closedDates=CFG.get("ngay_nghi", []),
                services=SERVICES)
    (ROOT / "assets/js/config.js").write_text(
        "/* Tệp này do _nguon/build.py tạo ra. Sửa trong _nguon/thong-tin.json rồi chạy lại build. */\n"
        "window.SITE = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")


def lastmod_map():
    """Ngày sửa gần nhất của từng trang, cho sitemap. Lưu dấu nội dung trong _nguon/lastmod.json;
    trang nào đổi nội dung thì lấy ngày dựng hôm nay, trang không đổi giữ ngày cũ."""
    import datetime
    f = SRC / "lastmod.json"
    old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    today = datetime.date.today().isoformat()
    new = {}
    for p in WRITTEN:
        h = hashlib.md5(re.sub(r"\?v=[0-9a-f]{8}", "", (ROOT / p).read_text(encoding="utf-8")).encode("utf-8")).hexdigest()
        prev = old.get(p)
        new[p] = {"hash": h, "date": prev["date"] if prev and prev.get("hash") == h else today}
    f.write_text(json.dumps(new, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return {p: v["date"] for p, v in new.items()}


def extras():
    dom = CFG.get("ten_mien", "").strip().rstrip("/")
    page("404.html", "Không tìm thấy trang", "Trang bạn tìm không có trên website.",
         f"""<section class="wrap page-hero"><h1 class="display-2">Không tìm thấy trang này</h1>
<p class="page-intro">Có thể đường dẫn đã đổi. Bạn về trang chủ hoặc đặt lịch khám trực tiếp.</p>
<div class="btn-row"><a class="btn btn-primary" href="{(CFG.get("ten_mien", "").strip().rstrip("/") or ".") + "/"}">Về trang chủ</a></div></section>""")
    if dom:
        lm = lastmod_map()
        urls = "".join(f"<url><loc>{dom}/{p.replace('index.html', '')}</loc><lastmod>{lm[p]}</lastmod></url>"
                       for p in WRITTEN if p != "404.html")
        (ROOT / "sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
            encoding="utf-8")
        (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {dom}/sitemap.xml\n", encoding="utf-8")


# ---------------------------------------------------------------- dữ liệu có cấu trúc (schema.org)

def _times(s):
    m = re.findall(r"(\d{1,2}):(\d{2})", s)
    return [f"{int(h):02d}:{mm}" for h, mm in m]


def clinic_schema():
    dom = CFG.get("ten_mien", "").strip().rstrip("/")
    days_en = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    weekend = CFG.get("ngay_cuoi_tuan", [0, 6])
    groups = [[days_en[i] for i in range(7) if i not in weekend], [days_en[i] for i in weekend]]
    hours = []
    for (label, txt), dlist in zip(HOURS, groups):
        t = _times(txt)
        if len(t) == 2:
            hours.append({"@type": "OpeningHoursSpecification", "dayOfWeek": dlist, "opens": t[0], "closes": t[1]})
    parts = [p.strip() for p in rep("[địa chỉ]").split(",")]
    prices = sorted(int(re.sub(r"\D", "", v)) for v in PRICES.values() if re.sub(r"\D", "", v))
    fee = re.sub(r"\D", "", rep("[số tiền]"))
    lo = int(fee) if fee else (prices[0] if prices else 0)
    o = {
        "@context": "https://schema.org", "@type": "MedicalClinic", "name": CLINIC,
        "telephone": "+84" + TEL.lstrip("0") if TEL else "",
        "address": {"@type": "PostalAddress", "streetAddress": parts[0],
                    "addressLocality": ", ".join(parts[1:-1]) or parts[-1], "addressRegion": parts[-1],
                    "addressCountry": "VN"},
        "openingHoursSpecification": hours,
        "medicalSpecialty": ["Urologic"],
        "availableService": [{"@type": "MedicalProcedure", "name": v["name"]} for v in PHAN_KHU.values()],
        "currenciesAccepted": "VND",
        "hasMap": MAPS_URL,
    }
    if prices:
        o["priceRange"] = f"{lo:,}đ – {prices[-1]:,}đ".replace(",", ".")
    if dom:
        o["url"] = dom + "/"
        o["image"] = dom + "/assets/img/bac-si.jpg"
    same = [ZALO] if ZALO else []
    same += [u.strip() for u in CFG.get("lien_ket_khac", []) if u.strip().startswith("http")]
    if same:
        o["sameAs"] = same
    if dom:
        o["logo"] = dom + "/assets/img/logo.jpg"
    toa_do = CFG.get("toa_do", {}) or {}
    if toa_do.get("lat") and toa_do.get("lng"):
        o["geo"] = {"@type": "GeoCoordinates", "latitude": toa_do["lat"], "longitude": toa_do["lng"]}
    areas = CFG.get("khu_vuc_phuc_vu", [])
    if areas:
        o["areaServed"] = [{"@type": "Place", "name": a} for a in areas]
    o["medicalSpecialty"] = ["Urologic"]
    o["employee"] = {"@type": "Physician", "name": plain(rep("[Học vị, tên bác sĩ]")),
                     **({"url": dom + "/bac-si.html"} if dom else {})}
    return o


def physician_schema(name, role):
    dom = CFG.get("ten_mien", "").strip().rstrip("/")
    o = {"@context": "https://schema.org", "@type": "Physician", "name": txt(name),
         "description": txt(role), "medicalSpecialty": "Urologic",
         "address": clinic_schema()["address"], "telephone": clinic_schema()["telephone"]}
    if dom:
        o["url"] = dom + "/bac-si.html"
        o["image"] = dom + "/assets/img/bac-si.jpg"
    return o


def faq_schema(pairs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


# ---------------------------------------------------------------- tự kiểm tra

FREQ6 = [("Không lần nào", 0), ("Ít hơn 1 trong 5 lần", 1), ("Ít hơn một nửa số lần", 2),
         ("Khoảng một nửa số lần", 3), ("Hơn một nửa số lần", 4), ("Gần như luôn luôn", 5)]
FREQ5 = [("Gần như không bao giờ", 1), ("Ít khi (ít hơn một nửa số lần)", 2), ("Thỉnh thoảng (khoảng một nửa)", 3),
         ("Thường xuyên (hơn một nửa)", 4), ("Gần như luôn luôn", 5)]
FREQ0 = [("Gần như không bao giờ", 0), ("Ít hơn một nửa số lần", 1), ("Khoảng một nửa số lần", 2),
         ("Hơn một nửa số lần", 3), ("Gần như luôn luôn", 4)]
MUC0 = [("Không chút nào", 0), ("Hơi", 1), ("Vừa phải", 2), ("Rất", 3), ("Cực kỳ", 4)]

QUIZZES = [
    dict(slug="tuyen-tien-liet", short="Tiểu đêm, tiểu khó", scale="IPSS", pk="tiet-nieu",
         title="Tự đánh giá triệu chứng tiểu tiện (thang IPSS)",
         who="Nam giới từ 40 tuổi hay tiểu đêm, dòng tiểu yếu, tiểu không hết.",
         intro="Thang điểm IPSS được bác sĩ tiết niệu khắp nơi dùng để đánh giá mức độ triệu chứng, thường gặp nhất ở phì đại tuyến tiền liệt. Trả lời theo những gì bạn gặp trong <b>một tháng vừa qua</b>.",
         qs=[("Bạn có cảm giác chưa tiểu hết sau khi đi tiểu không?", FREQ6),
             ("Bạn phải đi tiểu lại khi chưa tới 2 giờ kể từ lần trước?", FREQ6),
             ("Dòng tiểu bị ngắt quãng, dừng rồi lại chảy, trong lúc đi tiểu?", FREQ6),
             ("Bạn thấy khó nhịn tiểu, mắc là phải đi ngay?", FREQ6),
             ("Dòng tiểu yếu, tia nước tiểu nhỏ?", FREQ6),
             ("Bạn phải rặn mới bắt đầu tiểu được?", FREQ6),
             ("Mỗi đêm, từ lúc đi ngủ tới sáng, bạn thường thức dậy đi tiểu mấy lần?",
              [("Không lần nào", 0), ("1 lần", 1), ("2 lần", 2), ("3 lần", 3), ("4 lần", 4), ("5 lần trở lên", 5)])],
         extra=("Nếu phải sống với tình trạng tiểu tiện như hiện nay suốt quãng đời còn lại, bạn thấy thế nào?",
                [("Rất hài lòng", 0), ("Hài lòng", 1), ("Tạm được", 2), ("Nửa hài lòng, nửa không", 3),
                 ("Không hài lòng lắm", 4), ("Không vui", 5), ("Rất tệ", 6)]),
         bands=[(0, 7, "Triệu chứng nhẹ", "Thường chỉ cần theo dõi và chỉnh thói quen: uống ít nước trong 2 giờ trước khi ngủ, bớt cà phê, rượu bia. Nên khám nếu triệu chứng tăng dần, hoặc bạn từ 50 tuổi trở lên mà chưa tầm soát tuyến tiền liệt lần nào.", "nhe"),
                (8, 19, "Triệu chứng vừa", "Mức này thường làm mất ngủ, ảnh hưởng sinh hoạt, và thường cải thiện rõ khi điều trị đúng. Bạn nên đi khám để siêu âm, kiểm tra nước tiểu và tìm nguyên nhân.", "vua"),
                (20, 35, "Triệu chứng nặng", "Bạn nên khám sớm. Triệu chứng nặng để lâu có thể gây bí tiểu, nhiễm trùng hoặc ảnh hưởng thận. Nếu không tiểu được, bụng dưới căng đau, hãy đến cấp cứu ngay.", "nang")]),
    dict(slug="cuong-duong", short="Khả năng cương", scale="IIEF-5", pk="nam-khoa",
         title="Tự đánh giá khả năng cương (thang IIEF-5)",
         who="Nam giới thấy cương yếu, khó giữ cương hoặc mất tự tin khi quan hệ.",
         intro="IIEF-5 là bộ câu hỏi ngắn bác sĩ nam khoa dùng để sàng lọc rối loạn cương. Trả lời theo những gì bạn gặp trong <b>6 tháng vừa qua</b>. Nếu thời gian này bạn không quan hệ, kết quả sẽ không chính xác.",
         qs=[("Bạn tự tin đến mức nào rằng mình có thể cương và giữ được cương?",
              [("Rất thấp", 1), ("Thấp", 2), ("Trung bình", 3), ("Cao", 4), ("Rất cao", 5)]),
             ("Khi cương do được kích thích, bao nhiêu lần dương vật đủ cứng để quan hệ?", FREQ5),
             ("Khi quan hệ, bao nhiêu lần bạn giữ được cương sau khi đã vào trong?", FREQ5),
             ("Khi quan hệ, giữ cương cho tới lúc xong khó đến mức nào?",
              [("Cực kỳ khó", 1), ("Rất khó", 2), ("Khó", 3), ("Hơi khó", 4), ("Không khó", 5)]),
             ("Khi quan hệ, bao nhiêu lần bạn thấy thỏa mãn?", FREQ5)],
         bands=[(5, 7, "Rối loạn cương mức nặng", "Bạn nên khám sớm. Hiện có nhiều cách điều trị hiệu quả. Rối loạn cương đôi khi là dấu hiệu sớm của bệnh tim mạch hay tiểu đường, nên được kiểm tra đầy đủ.", "nang"),
                (8, 11, "Rối loạn cương mức vừa", "Nên khám để tìm nguyên nhân: nội tiết, mạch máu, tiểu đường, thuốc đang dùng hay tâm lý. Phần lớn trường hợp điều trị được.", "nang"),
                (12, 16, "Rối loạn cương mức nhẹ đến vừa", "Nên khám để tìm nguyên nhân và có hướng điều trị phù hợp. Điều chỉnh lối sống thường giúp ích nhiều.", "vua"),
                (17, 21, "Rối loạn cương mức nhẹ", "Thường liên quan căng thẳng, thiếu ngủ, rượu bia, thuốc lá. Thay đổi lối sống giúp nhiều. Nên khám nếu tình trạng kéo dài trên 3 tháng.", "vua"),
                (22, 25, "Chưa thấy dấu hiệu rối loạn cương", "Khả năng cương của bạn trong mức bình thường. Nếu còn băn khoăn khác, ví dụ về ham muốn hay xuất tinh, bạn có thể hỏi bác sĩ.", "nhe")]),
    dict(slug="xuat-tinh-som", short="Xuất tinh sớm", scale="PEDT", pk="nam-khoa",
         title="Tự đánh giá xuất tinh sớm (thang PEDT)",
         who="Nam giới thấy mình xuất tinh nhanh hơn mong muốn.",
         intro="PEDT là bộ 5 câu hỏi dùng để sàng lọc xuất tinh sớm, rối loạn tình dục hay gặp nhất ở nam giới. Trả lời theo những gì bạn thường gặp khi quan hệ.",
         qs=[("Bạn thấy khó nhịn xuất tinh đến mức nào?",
              [("Không khó chút nào", 0), ("Hơi khó", 1), ("Khó vừa", 2), ("Rất khó", 3), ("Cực kỳ khó", 4)]),
             ("Bạn xuất tinh trước khi mình muốn bao nhiêu lần?", FREQ0),
             ("Bạn xuất tinh chỉ với rất ít kích thích bao nhiêu lần?", FREQ0),
             ("Bạn bực bội đến mức nào vì xuất tinh trước khi mình muốn?", MUC0),
             ("Bạn lo lắng đến mức nào rằng thời gian xuất tinh làm bạn tình không thỏa mãn?", MUC0)],
         bands=[(0, 8, "Chưa thấy dấu hiệu xuất tinh sớm", "Kết quả trong mức bình thường. Thời gian quan hệ thay đổi theo sức khỏe, tâm lý từng lúc, đôi khi nhanh hơn là chuyện bình thường.", "nhe"),
                (9, 10, "Có thể xuất tinh sớm", "Bạn nên theo dõi thêm. Bác sĩ có thể hướng dẫn bài tập và kỹ thuật kiểm soát, nhiều người cải thiện chỉ sau vài tuần.", "vua"),
                (11, 20, "Có dấu hiệu xuất tinh sớm", "Xuất tinh sớm điều trị được: tập luyện, thuốc, hoặc chữa nguyên nhân như viêm tuyến tiền liệt. Bạn nên khám để được hướng dẫn cụ thể, không nên tự mua thuốc dùng.", "nang")]),
    dict(slug="son-tieu", short="Són tiểu", scale="ICIQ-UI SF", pk="nieu-nu",
         title="Tự đánh giá són tiểu (thang ICIQ-UI SF)",
         who="Phụ nữ, nhất là sau sinh hoặc tuổi trung niên, bị rỉ nước tiểu khi ho, cười, hắt hơi hay khi mắc tiểu gấp. Nam giới cũng dùng được.",
         intro="ICIQ-UI SF là bộ câu hỏi ngắn đánh giá mức độ són tiểu và ảnh hưởng lên cuộc sống. Trả lời theo những gì bạn gặp trong <b>4 tuần vừa qua</b>.",
         qs=[("Bạn bị rỉ nước tiểu thường xuyên đến mức nào?",
              [("Không bao giờ", 0), ("Khoảng 1 lần một tuần hoặc ít hơn", 1), ("2 đến 3 lần một tuần", 2),
               ("Khoảng 1 lần một ngày", 3), ("Vài lần một ngày", 4), ("Liên tục", 5)]),
             ("Lượng nước tiểu bị rỉ ra mỗi lần thường là bao nhiêu?",
              [("Không có", 0), ("Ít", 2), ("Vừa", 4), ("Nhiều", 6)]),
             ("Nhìn chung, són tiểu ảnh hưởng đến sinh hoạt hằng ngày của bạn bao nhiêu? (0 là không ảnh hưởng, 10 là ảnh hưởng rất nhiều)",
              [(str(i), i) for i in range(11)])],
         multi=("Bạn bị rỉ nước tiểu vào lúc nào? Chọn tất cả những lúc bạn gặp.",
                ["Trước khi kịp vào nhà vệ sinh", "Khi ho hoặc hắt hơi", "Khi vận động, tập thể dục, mang vác",
                 "Khi ngủ", "Sau khi tiểu xong và đã mặc quần", "Không rõ lý do", "Liên tục"]),
         bands=[(0, 0, "Không có dấu hiệu són tiểu", "Bạn không bị rỉ nước tiểu trong 4 tuần qua. Nếu có triệu chứng khác như tiểu gấp, tiểu nhiều lần, bạn vẫn có thể hỏi bác sĩ.", "nhe"),
                (1, 5, "Són tiểu mức nhẹ", "Tập cơ sàn chậu đúng cách thường cải thiện rõ sau 8 đến 12 tuần. Nên khám để được hướng dẫn tập đúng, vì nhiều người tự tập nhưng gồng sai cơ.", "vua"),
                (6, 12, "Són tiểu mức vừa", "Nên khám để biết bạn bị són tiểu loại nào: do gắng sức, do tiểu gấp hay cả hai. Mỗi loại điều trị khác nhau.", "vua"),
                (13, 18, "Són tiểu mức nặng", "Bạn nên khám sớm. Có nhiều lựa chọn, từ tập phục hồi sàn chậu, thuốc cho tới thủ thuật khi cần.", "nang"),
                (19, 21, "Són tiểu mức rất nặng", "Bạn nên khám sớm để được đánh giá đầy đủ và chọn cách điều trị phù hợp. Không cần chịu đựng thêm.", "nang")]),
]

# ---- Hình minh họa (SVG vẽ tay, sơ đồ đơn giản, không dùng ảnh thật)

def _wave(x, y0, y1, amp, steps=4):
    h = (y1 - y0) / steps
    d = f"M{x:.1f} {y0:.1f}"
    for i in range(steps):
        a = amp if i % 2 == 0 else -amp
        d += f" Q{x + a:.1f} {y0 + h * (i + .5):.1f} {x:.1f} {y0 + h * (i + 1):.1f}"
    return d


def svg_varicocele(grade):
    """Bìu nhìn từ phía trước. Bên trái của người bệnh nằm bên phải hình."""
    skin, line, testis, vein = "#EAD7C5", "#B98F73", "#F6E8DA", "#4F6FA8"
    veins = ""
    if grade == 1:
        veins = "".join(f'<path d="{_wave(121 + dx, 40, 80, 4)}" stroke="{vein}" stroke-width="1.6" stroke-dasharray="3 3" opacity=".75"/>' for dx in (0, 10))
    elif grade == 2:
        veins = "".join(f'<path d="{_wave(116 + dx, 38, 82, 5, 5)}" stroke="{vein}" stroke-width="2.6"/>' for dx in (0, 9, 18))
    elif grade == 3:
        veins = (f'<path d="M150 46 C172 52 174 86 156 98" fill="{skin}" stroke="{line}" stroke-width="2"/>'
                 + "".join(f'<path d="{_wave(112 + dx, 36, 88, 7, 6)}" stroke="{vein}" stroke-width="4.2" stroke-linecap="round"/>'
                           for dx in (0, 10, 20, 30)))
    return f"""<svg viewBox="0 0 200 170" role="img" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M72 6 L72 60 M128 6 L128 60" stroke="{line}" stroke-width="3" opacity=".5"/>
<path d="M100 30 C58 28 38 62 42 98 C46 138 78 152 100 142 C122 152 154 138 158 98 C162 62 142 28 100 30 Z" fill="{skin}" stroke="{line}" stroke-width="2"/>
<path d="M100 40 C97 70 103 105 100 138" stroke="{line}" stroke-width="1.2" opacity=".6"/>
<ellipse cx="72" cy="104" rx="19" ry="25" fill="{testis}" stroke="{line}" stroke-width="1.5"/>
<ellipse cx="128" cy="104" rx="19" ry="25" fill="{testis}" stroke="{line}" stroke-width="1.5"/>
{veins}
<text x="72" y="164" text-anchor="middle" font-size="12" fill="#6B7564" stroke="none" font-family="inherit">Phải</text>
<text x="128" y="164" text-anchor="middle" font-size="12" fill="#6B7564" stroke="none" font-family="inherit">Trái</text>
</svg>"""


def svg_prolapse(stage):
    """Sơ đồ ống âm đạo cắt dọc. Vạch đứt là cửa mình. Khối hồng là phần bị sa xuống."""
    wall, inside, mass, line = "#C99A9A", "#FBEDEC", "#DD8585", "#6B7564"
    if stage == 0:
        blob = '<text x="100" y="84" text-anchor="middle" font-size="13" fill="#6B7564" font-family="inherit">Bình thường</text>'
    else:
        top, bottom = {1: (28, 86), 2: (28, 128), 3: (40, 154), 4: (118, 174)}[stage]
        w = 32
        mid = (top + bottom) / 2
        blob = (f'<path d="M{100 - w} {top} C{100 - w - 3} {mid} {100 - w + 4} {bottom} 100 {bottom} '
                f'C{100 + w - 4} {bottom} {100 + w + 3} {mid} {100 + w} {top} Z" fill="{mass}"/>'
                f'<text x="100" y="{bottom - 12}" text-anchor="middle" font-size="11" font-weight="600" fill="#fff" font-family="inherit">Khối sa</text>')
    return f"""<svg viewBox="0 0 200 180" role="img" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M56 130 L56 42 C56 16 144 16 144 42 L144 130" fill="{inside}" stroke="{wall}" stroke-width="4"/>
{blob}
<path d="M20 130 L180 130" stroke="{line}" stroke-width="1.6" stroke-dasharray="5 4"/>
<text x="22" y="146" font-size="12" fill="{line}" font-family="inherit">cửa mình</text>
</svg>"""


QUIZZES += [
    dict(slug="gian-tinh-mach-thung-tinh", short="Giãn tĩnh mạch thừng tinh", scale="Có hình minh họa", label="giãn tĩnh mạch thừng tinh",
         pk="nam-khoa", phrase="có hình minh họa",
         title="Tự đánh giá giãn tĩnh mạch thừng tinh",
         who="Nam giới thấy nặng tức bìu, sờ thấy búi tĩnh mạch như búi giun, hoặc đang mong con chưa được.",
         intro="Đứng trước gương sau khi tắm nước ấm, khi bìu đang chùng. Nhìn và sờ nhẹ vùng phía trên tinh hoàn, nhất là bên trái, nơi hay bị nhất. Sau đó thử nín thở và rặn nhẹ như khi đi cầu rồi sờ lại.",
         note="Bảng này do phòng khám soạn dựa trên cách phân độ bác sĩ dùng khi khám (Dubin và Amelar), giúp bạn biết có nên đi khám không. Muốn biết chắc cần khám và siêu âm Doppler.",
         qs=[dict(type="pic", text="Hình nào giống với bìu của bạn nhất khi đứng?", opts=[
                 ("Không thấy, không sờ thấy gì lạ", 0, svg_varicocele(0), "Hai bên mềm, đều nhau."),
                 ("Chỉ sờ thấy khi nín thở rặn", 2, svg_varicocele(1), "Đứng yên thì không thấy, rặn mới sờ thấy búi nhỏ."),
                 ("Sờ thấy ngay khi đứng, không cần rặn", 4, svg_varicocele(2), "Sờ thấy búi mềm như búi giun, nhưng nhìn bên ngoài chưa rõ."),
                 ("Nhìn thấy rõ búi tĩnh mạch qua da bìu", 6, svg_varicocele(3), "Búi nổi ngoằn ngoèo, bìu bên đó to và chùng hơn.")]),
             dict(type="check", text="Bạn có gặp những điều sau không? Chọn tất cả những gì đúng, không có thì bỏ qua.", opts=[
                 ("Nặng tức hoặc đau âm ỉ ở bìu khi đứng lâu, đỡ hơn khi nằm", 1, ""),
                 ("Đau tăng khi vận động mạnh, chơi thể thao, mang vác", 1, ""),
                 ("Một bên tinh hoàn nhỏ hơn hoặc mềm hơn bên kia", 2, ""),
                 ("Vợ chồng quan hệ đều trên 1 năm mà chưa có con", 2, ""),
                 ("Từng làm tinh dịch đồ và được báo kết quả bất thường", 2, ""),
                 ("Búi tĩnh mạch chỉ có ở bên phải", 0, "Búi tĩnh mạch chỉ ở bên phải ít gặp, cần khám để loại trừ nguyên nhân khác chèn ép."),
                 ("Búi mới xuất hiện gần đây ở tuổi trưởng thành, hoặc không xẹp đi khi nằm", 0, "Búi mới xuất hiện hoặc không xẹp khi nằm cần được khám sớm để tìm nguyên nhân.")])],
         bands=[(0, 1, "Chưa thấy dấu hiệu giãn tĩnh mạch", "Bạn chưa có dấu hiệu rõ. Nếu sau này thấy nặng tức bìu hay búi tĩnh mạch, hãy làm lại bài này.", "nhe"),
                (2, 6, "Có thể giãn tĩnh mạch thừng tinh", "Giãn tĩnh mạch nhẹ đến vừa thường không nguy hiểm, nhưng nên siêu âm Doppler để biết chính xác mức độ, nhất là khi bạn đang muốn có con.", "vua"),
                (7, 14, "Nhiều khả năng giãn tĩnh mạch rõ, có ảnh hưởng", "Mức này thường gây khó chịu hoặc có thể ảnh hưởng tinh trùng. Bạn nên khám sớm để siêu âm Doppler, làm tinh dịch đồ khi cần và được tư vấn có nên can thiệp không.", "nang")]),
    dict(slug="sa-sinh-duc", short="Sa sinh dục (sa tạng chậu)", scale="Có hình minh họa", label="sa sinh dục",
         pk="nieu-nu", phrase="có hình minh họa",
         title="Tự đánh giá sa sinh dục (sa tạng chậu)",
         who="Phụ nữ sau sinh, tuổi trung niên, thấy nặng vùng kín hoặc cảm giác có khối ở cửa mình.",
         intro="Sa sinh dục là khi bàng quang, tử cung hoặc trực tràng tụt xuống âm đạo do cơ sàn chậu yếu. Bạn có thể tự cảm nhận lúc tắm: ngồi xổm hoặc đứng một chân gác lên ghế, rặn nhẹ rồi để ý xem có khối mềm phồng xuống không.",
         note="Bảng này do phòng khám soạn dựa trên cách phân độ sa tạng chậu bác sĩ dùng khi khám (POP-Q), giúp bạn biết có nên đi khám không. Muốn biết chắc cần được khám trực tiếp.",
         qs=[dict(type="pic", text="Khi rặn hoặc cuối ngày, khối phồng của bạn giống hình nào nhất?", opts=[
                 ("Không cảm thấy khối gì", 0, svg_prolapse(0), "Không nặng, không thấy gì phồng xuống."),
                 ("Có khối bên trong, chưa tới cửa mình", 2, svg_prolapse(1), "Cảm giác vướng, nặng bên trong, nhìn ngoài không thấy."),
                 ("Khối xuống tới cửa mình", 4, svg_prolapse(2), "Sờ thấy khối mềm ngay cửa mình khi rặn hay đứng lâu."),
                 ("Khối lồi ra ngoài khi rặn, nằm thì tự tụt vào", 7, svg_prolapse(3), "Thấy khối hồng lồi ra ngoài, nằm nghỉ thì lên lại."),
                 ("Khối nằm ngoài gần như suốt ngày", 9, svg_prolapse(4), "Khối luôn ở ngoài, phải đẩy mới vào.")]),
             dict(type="check", text="Bạn có gặp những điều sau không? Chọn tất cả những gì đúng, không có thì bỏ qua.", opts=[
                 ("Cảm giác nặng, kéo xuống ở vùng kín, nặng hơn vào cuối ngày", 1, ""),
                 ("Phải lấy tay đẩy khối lên mới đi tiểu hoặc đi cầu được", 2, ""),
                 ("Tiểu khó, dòng tiểu yếu, tiểu xong vẫn thấy chưa hết", 1, ""),
                 ("Són tiểu khi ho, hắt hơi, cười hoặc mang vác", 1, ""),
                 ("Táo bón, đi cầu xong vẫn thấy chưa hết", 1, ""),
                 ("Ảnh hưởng đến chuyện vợ chồng", 1, ""),
                 ("Khối lồi ra bị trầy, loét hoặc chảy máu", 0, "Khối sa bị trầy, loét hay chảy máu cần được khám sớm để chăm sóc và điều trị.")])],
         bands=[(0, 1, "Chưa thấy dấu hiệu sa sinh dục", "Bạn chưa có dấu hiệu rõ. Tập cơ sàn chậu đều đặn giúp phòng sa, nhất là sau sinh và tuổi mãn kinh.", "nhe"),
                (2, 6, "Có thể sa sinh dục mức nhẹ đến vừa", "Ở mức này tập cơ sàn chậu đúng cách, có thể kèm vòng nâng, thường giúp cải thiện rõ. Bạn nên khám để biết bộ phận nào bị sa và được hướng dẫn tập đúng.", "vua"),
                (7, 16, "Nhiều khả năng sa sinh dục mức nặng", "Khối đã ra tới hoặc ra ngoài cửa mình, hoặc gây khó tiểu, khó đi cầu. Bạn nên khám sớm để được đánh giá đầy đủ và chọn cách điều trị: vòng nâng hoặc phẫu thuật khi cần.", "nang")]),
]

QUIZ_BY_SLUG = {q["slug"]: q for q in QUIZZES}
# Ba mức khuyến cáo, dùng chung cho mọi bài
ADVICE = [("nhe", "Theo dõi tại nhà", "Chưa cần đi khám ngay. Làm lại bài sau 1 đến 3 tháng, hoặc sớm hơn nếu thấy nặng lên."),
          ("vua", "Nên đi khám", "Đặt lịch khám trong 2 đến 4 tuần tới để tìm nguyên nhân và điều trị sớm."),
          ("nang", "Nên khám sớm", "Đặt lịch khám ngay trong tuần này. Không nên tự mua thuốc dùng.")]
# Dấu hiệu cần đi cấp cứu, hiện cùng kết quả
QUIZ_ALERT = {
    "tuyen-tien-liet": "Không tiểu được, bụng dưới căng đau, sốt cao kèm tiểu buốt hoặc tiểu ra máu: đến cấp cứu ngay, không chờ đặt lịch.",
    "cuong-duong": "Dương vật cương đau kéo dài trên 4 giờ: đến cấp cứu ngay.",
    "son-tieu": "Tiểu ra máu, sốt, đau hông lưng hoặc đột ngột không tiểu được: đến cấp cứu ngay.",
    "gian-tinh-mach-thung-tinh": "Đau bìu dữ dội, đột ngột, tinh hoàn sưng to hoặc nằm lệch lên cao: đến cấp cứu ngay.",
    "sa-sinh-duc": "Không tiểu được, hoặc khối sa ra ngoài sưng đau, tím, không đẩy vào được: đến cấp cứu ngay.",
}
# Bài viết nào gợi ý bài tự kiểm tra nào
QUIZ_FOR_ARTICLE = {"tiet-nieu/phi-dai-tuyen-tien-liet": "tuyen-tien-liet",
                    "tiet-nieu/viem-tuyen-tien-liet": "tuyen-tien-liet",
                    "nam-khoa/roi-loan-cuong": "cuong-duong", "nam-khoa/xuat-tinh-som": "xuat-tinh-som",
                    "nieu-nu/tieu-khong-tu-chu": "son-tieu", "nieu-nu/bang-quang-tang-hoat": "son-tieu",
                    "nam-khoa/gian-tinh-mach-thung-tinh": "gian-tinh-mach-thung-tinh", "nam-khoa/vo-sinh-nam": "gian-tinh-mach-thung-tinh",
                    "nieu-nu/sa-tang-chau": "sa-sinh-duc",
                    "tiet-nieu/tieu-dem": "tuyen-tien-liet", "tiet-nieu/son-tieu-sau-mo-tuyen-tien-liet": "son-tieu",
                    "nieu-nu/son-tieu-sau-sinh": "son-tieu"}


def q_range(item):
    """Điểm thấp nhất và cao nhất của một câu."""
    if isinstance(item, dict):
        vals = [o[1] for o in item["opts"]]
        return (min(vals), max(vals)) if item["type"] == "pic" else (0, sum(vals))
    return min(v for _, v in item[1]), max(v for _, v in item[1])


def quiz_max(q):
    return sum(q_range(it)[1] for it in q["qs"])


def scale_phrase(q):
    return q.get("phrase") or f"theo thang {q['scale']}"


def quiz_aside(slug, r):
    q = QUIZ_BY_SLUG[slug]
    return (f'<a class="aside-card quiz-aside" href="{r}tu-kiem-tra/{slug}.html">'
            f'<p class="aside-title">Tự kiểm tra trong 2 phút</p>'
            f'<p class="aside-text">{len(q["qs"])} câu hỏi, {scale_phrase(q)}. Kết quả tính ngay trên máy bạn, không gửi đi đâu.</p>'
            f'<span class="link-strong">Làm bài tự kiểm tra</span></a>')


def load_quiz_guides():
    """Đọc _nguon/noi-dung/tu-kiem-tra.md: bài giải thích dưới mỗi trang tự kiểm tra."""
    f = ND / "tu-kiem-tra.md"
    if not f.exists():
        return {}
    out = {}
    for part in f.read_text(encoding="utf-8").split("\n## ")[1:]:
        slug, _, body = part.partition("\n")
        g = dict(seo_title="", desc="", draft=False, body=[])
        for b in blocks(body):
            if b.startswith("Tiêu đề SEO:"):
                g["seo_title"] = b.split(":", 1)[1].strip()
            elif b.startswith("Mô tả:"):
                g["desc"] = b.split(":", 1)[1].strip()
            elif b.startswith("Duyệt:"):
                g["draft"] = "chờ" in b.lower()
            else:
                g["body"].append(b)
        out[slug.strip()] = g
    return out


def quiz_pages():
    r = "../"
    cards = []
    guides = load_quiz_guides()
    for q in QUIZZES:
        pk = PHAN_KHU[q["pk"]]
        n = len(q["qs"]) + (1 if q.get("extra") else 0) + (1 if q.get("multi") else 0)
        cards.append(f'<a class="quiz-card" href="{q["slug"]}.html"><span class="qc-scale">{q["scale"]}</span>'
                     f'<span class="qc-name">{q["short"]}</span><span class="qc-who">{q["who"]}</span>'
                     f'<span class="qc-meta">{n} câu, khoảng 2 phút</span></a>')
        fs = []
        total = len(q["qs"])
        qmin = sum(q_range(it)[0] for it in q["qs"])
        qmax = quiz_max(q)
        need = sum(1 for it in q["qs"] if not (isinstance(it, dict) and it["type"] == "check"))
        for i, item in enumerate(q["qs"], 1):
            if isinstance(item, dict) and item["type"] == "pic":
                o = "".join(f'<label class="q-opt q-pic-opt"><input type="radio" name="q{i}" value="{v}" required><span>'
                            f'<span class="pic">{svg}</span><span class="pic-t"><i aria-hidden="true"></i><b>{html.escape(t)}</b></span>'
                            f'<small>{html.escape(d)}</small></span></label>' for t, v, svg, d in item["opts"])
                fs.append(f'<fieldset class="q q-pic" data-score><legend><span class="q-n">Câu {i} trên {total}</span>{html.escape(item["text"])}</legend>'
                          f'<div class="q-opts q-pics">{o}</div></fieldset>')
                continue
            if isinstance(item, dict) and item["type"] == "check":
                o = "".join(f'<label class="q-opt q-check"><input type="checkbox" name="c{i}" value="{v}"'
                            f'{f" data-flag={chr(34)}{html.escape(fl)}{chr(34)}" if fl else ""} data-label="{html.escape(t)}"><span><i aria-hidden="true"></i>{html.escape(t)}</span></label>'
                            for t, v, fl in item["opts"])
                fs.append(f'<fieldset class="q q-checks" data-score-check><legend><span class="q-n">Câu {i} trên {total}</span>{html.escape(item["text"])}</legend>'
                          f'<div class="q-opts">{o}</div></fieldset>')
                continue
            text, opts = item
            scale_cls = " q-scale" if len(opts) > 7 else ""
            o = "".join(f'<label class="q-opt"><input type="radio" name="q{i}" value="{v}" required><span><i aria-hidden="true"></i>{html.escape(t)}</span></label>'
                        for t, v in opts)
            ends = ('<p class="q-ends"><span>0: không ảnh hưởng</span><span>10: rất nhiều</span></p>' if scale_cls else "")
            fs.append(f'<fieldset class="q" data-score><legend><span class="q-n">Câu {i} trên {total}</span>{html.escape(text)}</legend>'
                      f'<div class="q-opts{scale_cls}">{o}</div>{ends}</fieldset>')
        if q.get("multi"):
            t, opts = q["multi"]
            o = "".join(f'<label class="q-opt q-check"><input type="checkbox" name="luc" value="{html.escape(x)}"><span><i aria-hidden="true"></i>{html.escape(x)}</span></label>' for x in opts)
            fs.append(f'<fieldset class="q q-free"><legend><span class="q-n">Câu thêm, không tính điểm, có thể bỏ qua</span>{html.escape(t)}</legend><div class="q-opts">{o}</div></fieldset>')
        if q.get("extra"):
            t, opts = q["extra"]
            o = "".join(f'<label class="q-opt"><input type="radio" name="qol" value="{v}"><span><i aria-hidden="true"></i>{html.escape(x)}</span></label>' for x, v in opts)
            fs.append(f'<fieldset class="q q-free"><legend><span class="q-n">Câu thêm, không tính điểm, có thể bỏ qua</span>{html.escape(t)}</legend><div class="q-opts">{o}</div></fieldset>')
        bands = json.dumps([[a, b, t, d, lv] for a, b, t, d, lv in q["bands"]], ensure_ascii=False)
        span = qmax - qmin + 1
        segs = "".join(
            f'<span class="g-seg lv-{lv}" style="flex:{(b - a + 1) / span:.4f}"><em>{a if a == b else f"{a}–{b}"}</em></span>'
            for a, b, t, d, lv in sorted(q["bands"]))
        legend = "".join(
            f'<li class="lv-{lv}"><span class="g-dot"></span><b>{a if a == b else f"{a}–{b}"}</b> {html.escape(t)}</li>'
            for a, b, t, d, lv in sorted(q["bands"]))
        steps = "".join(
            f'<li class="adv lv-{k}" data-adv="{k}"><span class="adv-n">{n}</span><div><p class="adv-t">{html.escape(t)}'
            f'<span class="adv-you">Bạn đang ở mức này</span></p><p class="adv-d">{html.escape(d)}</p></div></li>'
            for n, (k, t, d) in enumerate(ADVICE, 1))
        alert = QUIZ_ALERT.get(q["slug"], "")
        alert_html = f'<p class="qr-alert"><b>Đi cấp cứu ngay nếu:</b> {html.escape(alert.split(": ", 1)[0])}.</p>' if alert else ""
        others = "".join(f'<li><a href="{o["slug"]}.html">{o["short"]} ({o["scale"]})</a></li>' for o in QUIZZES if o is not q)
        g = guides.get(q["slug"])
        guide_html = ""
        if g:
            review = ("Nội dung để tham khảo, không thay cho việc khám trực tiếp." if g["draft"] else
                      f'Bài viết được {inline("[Học vị] [Tên bác sĩ]")} kiểm duyệt. Nội dung để tham khảo, không thay cho việc khám trực tiếp.')
            g_md = "\n\n".join(g["body"])
            guide_html = (f'<section class="prose quiz-guide">{render(g_md, shift=-1)}'
                          f'<p class="review-note">{review}</p></section>')
        body = f"""
<div class="wrap"><nav class="crumbs" aria-label="Vị trí trang"><a href="../">Trang chủ</a><span aria-hidden="true">/</span><a href="./">Tự kiểm tra</a></nav></div>
<section class="wrap quiz-wrap">
<header class="quiz-head">
<h1 class="display-2">{html.escape(q["title"])}</h1>
<p class="page-intro">{q["intro"]}</p>
{f'<p class="quiz-note">{html.escape(q["note"])}</p>' if q.get("note") else ""}
<ul class="quiz-how"><li>{"Câu có hình: chọn hình giống bạn nhất. Câu đánh dấu: chọn tất cả những gì đúng." if need < total else f"{total} câu tính điểm, mỗi câu chọn <b>một</b> đáp án đúng nhất với bạn."}</li><li>Xong bấm <b>Xem kết quả</b> để biết điểm và nên làm gì tiếp.</li></ul>
<p class="quiz-private">{ICON_LOCK}Câu trả lời chỉ được tính trên điện thoại hay máy tính của bạn, không gửi đi đâu và không lưu lại.</p>
</header>
<form class="quiz" data-quiz="{q["slug"]}" data-scale="{q.get("label", q["scale"])}" data-min="{qmin}" data-max="{qmax}" data-bands='{html.escape(bands, quote=True)}' data-dv="{pk["dv"]}" novalidate>
<div class="q-progress" aria-live="polite"><p><b data-qp-n>0</b> trên {need} câu bắt buộc đã trả lời</p><span class="qp-bar"><i data-qp-fill></i></span></div>
{"".join(fs)}
<p class="err" data-quiz-err hidden>Bạn còn câu chưa trả lời. Câu đó đã được viền đỏ.</p>
<button class="btn btn-primary btn-lg q-submit" type="submit">Xem kết quả</button>
</form>
<div class="quiz-result" data-quiz-result hidden tabindex="-1">
<div class="qr-head">
<div class="qr-scorebox"><p class="qr-label">Điểm của bạn</p><p class="qr-score"><b data-qr-score></b><span>/ {qmax}</span></p></div>
<div class="qr-levelbox"><p class="qr-label">Mức độ</p><h2 class="qr-title" data-qr-title></h2></div>
</div>
<div class="gauge" aria-hidden="true">
<div class="g-bar">{segs}<span class="g-mark" data-qr-mark></span></div>
</div>
<ul class="g-legend">{legend}</ul>
<p class="qr-text" data-qr-text></p>
<p class="qr-extra" data-qr-extra hidden></p>
<section class="advice" aria-label="Khuyến cáo">
<h3 class="advice-h">Khuyến cáo cho bạn</h3>
<ol class="advice-steps">{steps}</ol>
</section>
{alert_html}
<div class="btn-row qr-actions">
<a class="btn btn-primary btn-lg" href="../dat-lich.html?dv={pk["dv"]}">{ICON_CAL}Đặt lịch khám</a>
<button class="btn btn-zalo btn-lg" type="button" data-qr-zalo>{ICON_CHAT}Gửi kết quả cho bác sĩ qua Zalo</button>
</div>
<p class="qr-copied" data-qr-copied hidden>Đã chép kết quả. Trong Zalo, bạn nhấn giữ ô chat và chọn Dán để gửi.</p>
<p class="qr-note">Kết quả chỉ để tham khảo, không thay cho chẩn đoán của bác sĩ. Bạn chưa cần mua gói nào: khám lẻ {inline("[số tiền]")}, khám kèm siêu âm {html.escape(POPULAR.get("gia", ""))}. Bác sĩ chỉ cho làm thêm xét nghiệm khi thật sự cần.</p>
<button class="link-strong qr-again" type="button" data-qr-again>Làm lại bài</button>
</div>
{guide_html}
<aside class="quiz-more"><p class="aside-title">Bài tự kiểm tra khác</p><ul>{others}</ul>
<p class="aside-text">Đọc thêm: <a href="../{q["pk"]}/">{pk["name"]}</a></p></aside>
</section>
"""
        q_desc = f"{q['short']}: {len(q['qs'])} câu hỏi, {scale_phrase(q)}, có kết quả ngay. Không cần để lại tên hay số điện thoại."
        q_schema = None
        if g:
            qa = faq_pairs(g["body"])
            q_schema = [faq_schema(qa)] if qa else None
        page(f"tu-kiem-tra/{q['slug']}.html", txt(g["seo_title"]) if g and g["seo_title"] else q["title"],
             txt(g["desc"]) if g and g["desc"] else q_desc,
             body, active="tu-kiem-tra", schema=q_schema)
    body = f"""
<section class="wrap page-hero">
<h1 class="display-2">Tự kiểm tra trước, đi khám sau</h1>
<p class="page-intro">Những bộ câu hỏi ngắn bác sĩ vẫn dùng khi khám. Trả lời trong khoảng 2 phút để biết tình trạng của mình đang ở mức nào và có nên đi khám không. Không cần để lại tên hay số điện thoại.</p>
<p class="quiz-private">{ICON_LOCK}Câu trả lời chỉ được tính trên máy bạn, không gửi đi đâu.</p>
</section>
<section class="wrap quiz-hub"><div class="quiz-cards">{"".join(cards)}</div></section>
"""
    page("tu-kiem-tra/index.html", "Tự kiểm tra sức khỏe tiết niệu, nam khoa",
         "Bộ câu hỏi tự đánh giá tiểu đêm, tiểu khó (IPSS), khả năng cương (IIEF-5), xuất tinh sớm (PEDT), són tiểu (ICIQ). Ẩn danh, có kết quả ngay.",
         body, active="tu-kiem-tra")


# ---------------------------------------------------------------- khu vực phục vụ

AREAS = [
    ("Bình Tân", "An Lạc, Bình Trị Đông, Tân Tạo, Bình Hưng Hòa",
     "Phòng khám nằm ngay tại phường An Lạc, khu vực quận Bình Tân cũ. Người ở gần thường ghé sau giờ làm, khám xong trong buổi tối, không phải xin nghỉ."),
    ("Khu công nghiệp Tân Tạo và các xưởng lân cận", "Người làm ca ngày",
     "Phòng khám mở cửa tới 21 giờ các ngày trong tuần và cả ngày thứ bảy, chủ nhật. Bạn tan ca rồi ghé, đặt lịch trước theo giờ để không phải chờ."),
    ("Quận 6, Quận 8", "Các phường giáp Bình Tân",
     "Đặt trước một khung giờ để đến là khám ngay. Muốn hỏi trước đường đi hay chỗ để xe, bạn nhắn Zalo."),
    ("Bình Chánh", "Tân Kiên, Bình Hưng, Vĩnh Lộc và khu vực lân cận",
     "Nhiều người chọn khung giờ cuối tuần để có thời gian đi lại. Nếu cần làm xét nghiệm, phòng khám dặn trước cách chuẩn bị để bạn không phải đi hai lần."),
]


def khu_vuc():
    addr = rep("[địa chỉ]")
    dirs = chi_duong()
    secs = "".join(f'<div class="area"><h2 class="h3">{html.escape(n)}</h2><p class="area-sub">{html.escape(s)}</p><p>{html.escape(t)}</p></div>'
                   for n, s, t in AREAS)
    names = ", ".join(n for n, _, _ in AREAS if "công nghiệp" not in n)
    pk = "".join(f'<li><a href="goi-kham.html#{p["id"]}">{html.escape(p["name"])}</a><span>{html.escape(PRICES.get(p["id"], ""))}</span></li>'
                 for p in PKGS[:5])
    body = f"""
<section class="wrap page-hero">
<h1 class="display-2">Khám tiết niệu, nam khoa gần Bình Tân</h1>
<p class="page-intro">{CLINIC} ở {html.escape(addr)}, {html.escape(LANDMARK[0].lower() + LANDMARK[1:]) if LANDMARK else ""} Gần cho người ở {names}. Khám buổi tối đến 21 giờ và cả ngày cuối tuần.</p>
<div class="btn-row"><a class="btn btn-primary" href="dat-lich.html">{ICON_CAL}Đặt lịch khám</a><a class="btn btn-soft" href="{dirs}"{NEWTAB}>{ICON_PIN}Chỉ đường từ chỗ bạn</a></div>
</section>
<section class="wrap work facade" style="margin-top:0">{photo_grid("", FACADE_PHOTOS, "facade-grid")}</section>
<section class="wrap areas">{secs}</section>
<section class="wrap more"><h2 class="h3">Xem theo khu vực và dịch vụ</h2><ul class="more-list">{area_link_list("")}</ul></section>
<section class="wrap block area-facts">
<div class="note"><p><b>Tên địa danh:</b> từ ngày 1/7/2025 TP.HCM không còn cấp quận. Trang này vẫn dùng tên quận cũ cho dễ hình dung.</p></div>
<dl class="contact-list">
<div><dt>Giờ khám</dt><dd>{HOURS_LINES}</dd></div>
<div><dt>Khám lẻ</dt><dd>{inline("[số tiền]")}, bác sĩ khám và tư vấn, chỉ làm xét nghiệm khi cần</dd></div>
<div><dt>{html.escape(POPULAR.get("ten", ""))}</dt><dd>{html.escape(POPULAR.get("gia", ""))}, gói được chọn nhiều nhất</dd></div>
<div><dt>Một số gói</dt><dd><ul class="area-pk">{pk}</ul></dd></div>
<div><dt>Người khám</dt><dd><a href="bac-si.html">{inline("[Học vị, tên bác sĩ]")}</a>, {html.escape(txt("[bệnh viện]"))}</dd></div>
</dl>
</section>
"""
    page("khu-vuc.html", "Khám tiết niệu, nam khoa gần Bình Tân, Quận 6, Quận 8, Bình Chánh",
         f"{CLINIC} tại phường An Lạc: khám tiết niệu, nam khoa, niệu nữ cho người ở Bình Tân, Quận 6, Quận 8, Bình Chánh, KCN Tân Tạo. Buổi tối và cuối tuần.",
         body, schema=clinic_schema())


# ---------------------------------------------------------------- trang theo khu vực và dịch vụ tại chỗ

def load_area_pages():
    f = ND / "khu-vuc.json"
    return json.loads(f.read_text(encoding="utf-8"))["trang"] if f.exists() else []


AREA_PAGES = load_area_pages()


def area_link_list(r, skip=None):
    return "".join(f'<li><a href="{r}khu-vuc/{a["slug"]}.html">{html.escape(a["h1"])}</a></li>'
                   for a in AREA_PAGES if a["slug"] != skip)


def _page_title(rel):
    """Tên bài có sẵn, đọc từ thẻ h1 của trang đã dựng."""
    if "#" in rel and rel.split("#")[1] in PKG_BY_ID:
        return "Gói " + PKG_BY_ID[rel.split("#")[1]]["name"][0].lower() + PKG_BY_ID[rel.split("#")[1]]["name"][1:]
    f = ROOT / rel.split("#")[0]
    if f.exists():
        m = re.search(r"<h1[^>]*>(.*?)</h1>", f.read_text(encoding="utf-8"), re.S)
        if m:
            return re.sub(r"<[^>]+>", "", m.group(1)).strip()
    return rel


def area_pages():
    addr = rep("[địa chỉ]")
    r = "../"
    for a in AREA_PAGES:
        origin = a["ten_ngan"] if a["loai"] == "khu-vuc" else ""
        dirs = chi_duong(origin)
        why = "".join(f"<li>{inline(x)}</li>" for x in a["ly_do"])
        faq = "".join(f'<details class="faq"><summary>{html.escape(q)}</summary><p>{inline(t)}</p></details>'
                      for q, t in a["hoi_dap"])
        rel = "".join(f'<li><a href="{r}{u}">{html.escape(_page_title(u))}</a></li>' for u in a["lien_quan"])
        draft = "chờ" in a.get("duyet", "")
        review = ("Nội dung để tham khảo, không thay cho việc khám trực tiếp." if draft else
                  f'Nội dung được {inline("[Học vị] [Tên bác sĩ]")} kiểm duyệt. Nội dung để tham khảo, không thay cho việc khám trực tiếp.')
        bk = PKG_BY_ID.get("cat-bao-quy-dau")
        body = f"""
<div class="wrap">
<nav class="crumbs" aria-label="Vị trí trang"><a href="../">Trang chủ</a><span aria-hidden="true">/</span><a href="../khu-vuc.html">Khu vực phục vụ</a></nav>
</div>
<section class="wrap page-hero">
<h1 class="display-2">{html.escape(a["h1"])}</h1>
<p class="page-intro">{inline(a["intro"])}</p>
<div class="btn-row"><a class="btn btn-primary" href="{r}dat-lich.html{dv_query("khu-vuc/" + a["slug"] + ".html")}">{ICON_CAL}Đặt lịch khám</a><a class="btn btn-zalo" href="{ZALO_HREF}"{NEWTAB}>{ICON_CHAT}Hỏi kín qua Zalo</a><a class="btn btn-soft" href="{dirs}"{NEWTAB}>{ICON_PIN}Chỉ đường</a></div>
</section>
<section class="wrap block area-facts">
<dl class="contact-list">
<div><dt>Địa chỉ</dt><dd>{inline("[địa chỉ]")}{LANDMARK_HTML}</dd></div>
<div><dt>Giờ khám</dt><dd>{HOURS_LINES}</dd></div>
<div><dt>Chi phí</dt><dd>Khám {inline("[số tiền]")}. {html.escape(POPULAR.get("ten", ""))} {html.escape(POPULAR.get("gia", ""))}.{f" {html.escape(bk['name'])} {html.escape(PRICES.get('cat-bao-quy-dau', ''))}." if bk and PRICES.get('cat-bao-quy-dau') else ""} Không áp dụng BHYT. <a href="{r}goi-kham.html">Xem giá các gói</a></dd></div>
<div><dt>Người khám</dt><dd><a href="{r}bac-si.html">{inline("[Học vị, tên bác sĩ]")}</a>, {html.escape(txt("[bệnh viện]"))}</dd></div>
<div><dt>Gần cho</dt><dd>{html.escape(a["noi"])}</dd></div>
</dl>
</section>
<section class="wrap prose-page"><div class="prose">
<h2>Đường đi</h2>
<p>{inline(a["duong_di"])}</p>
<div class="map">{map_iframe()}</div>
<h2>Khám ở đây có gì</h2>
<ul>{why}</ul>
<h2>Câu hỏi thường gặp</h2>
<div class="faq-list" data-accordion>{faq}</div>
<h2>Bài nên đọc trước khi đến</h2>
<ul>{rel}</ul>
<p class="review-note">{review}</p>
</div></section>
<section class="wrap more">
<h2 class="h3">Khu vực và dịch vụ khác</h2>
<ul class="more-list">{area_link_list(r, a["slug"])}</ul>
</section>
"""
        page(f"khu-vuc/{a['slug']}.html", a["seo_title"], a["desc"], body,
             schema=[clinic_schema(), faq_schema(a["hoi_dap"])])


# ---------------------------------------------------------------- hỏi bác sĩ ẩn danh

def ask_form():
    opts = "".join(f'<option>{v["name"]}</option>' for v in PHAN_KHU.values())
    return f"""
<section class="wrap block ask-anon" id="hoi-an-danh">
<div class="ask-side">
<h2 class="h2">Hỏi bác sĩ, không cần xưng tên</h2>
<p>Viết điều bạn đang băn khoăn. Câu hỏi hay sẽ được bác sĩ trả lời công khai trên trang này, đã bỏ mọi chi tiết có thể nhận ra bạn. Muốn nhận trả lời riêng thì để lại số Zalo.</p>
<p class="muted">Bác sĩ không chẩn đoán hay kê đơn qua tin nhắn. Đau dữ dội, sốt cao hoặc không tiểu được, hãy đến cấp cứu ngay.</p>
</div>
<form class="ask-card" data-ask novalidate>
<label class="b-input">Câu hỏi của bạn<textarea name="cau_hoi" rows="5" maxlength="1500" required placeholder="Ví dụ: Tôi 45 tuổi, mấy tháng nay đêm nào cũng dậy đi tiểu 2 đến 3 lần, có cần đi khám không?"></textarea></label>
<label class="b-select">Chuyên khoa<select name="chuyen_khoa"><option value="">Không rõ</option>{opts}</select></label>
<label class="b-input">Số Zalo để nhận trả lời riêng <span class="muted">(không bắt buộc)</span><input type="tel" name="zalo" inputmode="tel" autocomplete="off"></label>
<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<p class="hint">Gửi câu hỏi là bạn đồng ý để phòng khám dùng nội dung này để trả lời. <a href="chinh-sach-bao-mat.html">Chính sách bảo mật</a></p>
<p class="err" data-ask-err hidden>Bạn viết câu hỏi trước khi gửi nhé.</p>
<p class="err" data-ask-fail hidden>Chưa gửi được. Bạn nhắn Zalo {inline(TEL_SHOW)} giúp phòng khám nhé.</p>
<button class="btn btn-primary" type="submit">Gửi câu hỏi</button>
<div class="ask-done" data-ask-done hidden><p class="h3">Đã gửi câu hỏi</p><p>Bác sĩ sẽ trả lời trong vài ngày. Nếu bạn để lại số Zalo, phòng khám sẽ nhắn riêng.</p></div>
<div class="ask-done" data-ask-copy hidden><p class="h3">Đã chép câu hỏi</p><p>Zalo đang mở. Bạn nhấn giữ ô chat, chọn Dán rồi gửi. Không cần xưng tên.</p></div>
</form>
</section>
"""


# ---------------------------------------------------------------- chính sách bảo mật

def bao_mat():
    ga = bool(analytics_head())
    ga_txt = ("<p>Website dùng Google Analytics để đếm lượt xem trang và số lần bấm nút Gọi, Zalo, Đặt lịch. "
              "Google Analytics không nhận tên, số điện thoại hay câu trả lời tự kiểm tra của bạn. "
              "Bạn có thể chặn bằng chế độ ẩn danh của trình duyệt hoặc tiện ích chặn theo dõi.</p>") if ga else \
             "<p>Website hiện không dùng công cụ theo dõi hay quảng cáo của bên thứ ba.</p>"
    body = f"""
<section class="wrap page-hero"><h1 class="display-2">Chính sách bảo mật</h1>
<p class="page-intro">Thông tin sức khỏe là thông tin nhạy cảm. Trang này nói rõ phòng khám nhận gì, dùng để làm gì và bạn có quyền gì, theo Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân.</p></section>
<section class="wrap prose-page"><div class="prose">
<h2>Phòng khám nhận những thông tin nào</h2>
<ul><li><b>Khi đặt lịch:</b> tên gọi (có thể là tên khác), số điện thoại, ngày giờ và chuyên khoa bạn chọn.</li>
<li><b>Khi gửi câu hỏi cho bác sĩ:</b> nội dung câu hỏi, và số Zalo nếu bạn muốn nhận trả lời riêng.</li>
<li><b>Khi làm bài tự kiểm tra:</b> không nhận gì. Điểm được tính ngay trên máy bạn.</li>
<li><b>Khi nhắn tin trong khung chat trên website, qua Facebook Messenger hoặc Zalo của phòng khám:</b> nội dung tin nhắn, tên hiển thị và mã người gửi mà Facebook hoặc Zalo cung cấp cho phòng khám, và số điện thoại nếu bạn để lại. Phòng khám không nhận mật khẩu, danh sách bạn bè hay thông tin nào khác trong tài khoản của bạn.</li></ul>
<h2>Dùng để làm gì</h2>
<p>Chỉ để tư vấn, gọi xác nhận, nhắc lịch và trả lời câu hỏi của bạn. Tin nhắn từ website, Messenger và Zalo được gom vào phần mềm chăm sóc khách hàng riêng của phòng khám, chạy trên máy chủ Cloudflare; chỉ nhân viên phòng khám đăng nhập mới xem được. Phòng khám không bán, không chia sẻ thông tin cho bên khác và không dùng để quảng cáo.</p>
<p>Nếu bạn chọn "tin nhắn không ghi tên bệnh", mọi tin nhắn và cuộc gọi chỉ nói "lịch hẹn tại phòng khám".</p>
<h2>Ai xem được, lưu bao lâu</h2>
<p>Chỉ bác sĩ và nhân viên tiếp nhận của phòng khám. Lịch hẹn được lưu trong lịch làm việc của phòng khám. Thông tin đặt lịch của người không đến khám được xóa sau 6 tháng. Hồ sơ khám bệnh được lưu theo quy định của Luật Khám bệnh, chữa bệnh.</p>
<h2>Quyền của bạn</h2>
<p>Bạn có quyền xem, sửa, yêu cầu xóa thông tin của mình hoặc rút lại sự đồng ý bất cứ lúc nào. Chỉ cần gọi hoặc nhắn Zalo {inline(TEL_SHOW)}.</p>
<h2 id="xoa-du-lieu">Cách yêu cầu xóa dữ liệu</h2>
<p>Bạn có thể yêu cầu xóa toàn bộ tin nhắn và thông tin của mình, kể cả tin nhắn gửi qua Facebook Messenger hoặc Zalo:</p>
<ol><li>Nhắn vào Fanpage hoặc Zalo của phòng khám câu "Xóa dữ liệu của tôi", hoặc gọi {inline(TEL_SHOW)}.</li>
<li>Phòng khám xóa cuộc trò chuyện, tên, số điện thoại và lịch hẹn của bạn khỏi phần mềm trong vòng 7 ngày làm việc và nhắn lại để xác nhận.</li></ol>
<p>Hồ sơ khám bệnh (nếu bạn đã đến khám) được giữ theo thời hạn mà Luật Khám bệnh, chữa bệnh bắt buộc.</p>
<h2>Công cụ đo lường</h2>
{ga_txt}
<h2>Liên hệ</h2>
<p>{CLINIC}, {inline("[địa chỉ]")}. Điện thoại và Zalo: <a href="{TEL_HREF}">{inline(TEL_SHOW)}</a>.</p>
</div></section>
"""
    page("chinh-sach-bao-mat.html", "Chính sách bảo mật", f"Cách {CLINIC} nhận, dùng và bảo vệ thông tin của người bệnh.", body)


def main():
    chung = "\n" + (ND / "chung.md").read_text(encoding="utf-8")
    seo_table(chung)
    bai = {}
    for key, info in PHAN_KHU.items():
        if not info["file"]:
            overview_page(key, info, chung, [{**bai[b], "url": f"../{b}.html"} for b in info["bai"]])
            continue
        md = (ND / info["file"]).read_text(encoding="utf-8")
        arts = article_pages(md, key, info, chung)
        bai.update({f"{key}/{a['slug']}": a for a in arts})
        overview_page(key, info, chung, arts)
    home(chung)
    goi_kham(chung)
    bac_si(chung)
    hoi_dap(chung)
    lien_he(chung)
    dat_lich()
    quiz_pages()
    khu_vuc()
    area_pages()
    bao_mat()
    config_js()
    extras()
    print(f"Đã tạo {len(WRITTEN)} trang.")


if __name__ == "__main__":
    main()
