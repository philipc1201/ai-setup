"""HTML typesetting engine for zh-Hant-HK ad posters.

Usage:
    python -I render.py spec.json out.png [--keep-html] [--report] [--no-qa] [--strict]
                                          [--browser PATH] [--budget MS]

Reads a JSON spec, fills an HTML template from templates/, then screenshots it with
headless Microsoft Edge (or Chrome). Standard library only.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = ENGINE_DIR / "templates"
MAX_INFO = 5
PNG_MAGIC = bytes([0x89]) + b"PNG" + bytes([13, 10, 26, 10])

FONT_STACKS = {
    "serif": '"PE Serif HK", "PE Serif TC", serif',
    "sans": '"PE Sans HK", "PE Sans TC", "Microsoft JhengHei", sans-serif',
    "kai": '"PE Kai", "PE Serif HK", serif',
}
DEFAULT_COLORS = {"ink": "#1B1B1B", "accent": "#3A4F66", "accent_large": "#55708F", "paper": "#F7F5F0"}  # neutral default; brand colours come from brands/<brand>.md

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
]


class SpecError(Exception):
    pass


# ---------------------------------------------------------------- helpers

def find_browser(explicit: str | None) -> str:
    for cand in [explicit, os.environ.get("POSTER_BROWSER")] + BROWSER_CANDIDATES:
        if cand and Path(cand).is_file():
            return cand
    raise SpecError("No Edge or Chrome found. Pass --browser PATH or set POSTER_BROWSER.")


def find_fonts_dir() -> Path:
    windir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    user = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"
    for d in (windir, user):
        if (d / "NotoSerifHK-VF.ttf").is_file():
            return d
    return windir


def png_size(path: Path) -> tuple[int, int]:
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise SpecError(f"Not a PNG: {path}")
    return struct.unpack(">II", head[16:24])


def alpha_bbox(path: Path) -> tuple[int, int, int, int, int, int] | None:
    """Return (left, top, right, bottom, width, height) of the non-transparent area of a PNG.

    Uses Pillow when available, else a small stdlib decoder (8-bit RGBA / grey+alpha,
    non-interlaced). Returns None when the image has no alpha or cannot be read.
    """
    try:
        from PIL import Image  # optional
        with Image.open(path) as im:
            if "A" not in im.getbands():
                return None
            box = im.getchannel("A").getbbox()
            return (*box, *im.size) if box else None
    except ImportError:
        pass
    except Exception:
        return None
    import zlib
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, idat, hdr = 8, [], None
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            hdr = struct.unpack(">IIBBBBB", body)
        elif typ == b"IDAT":
            idat.append(body)
        pos += 12 + ln
    if not hdr:
        return None
    w, h, depth, ctype, _, _, interlace = hdr
    if depth != 8 or interlace or ctype not in (4, 6):
        return None
    bpp = 4 if ctype == 6 else 2
    raw = zlib.decompress(b"".join(idat))
    stride = w * bpp
    prev = bytearray(stride)
    left, top, right, bottom = w, h, -1, -1
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if f == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b, c = prev[i], (prev[i - bpp] if i >= bpp else 0)
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        alphas = line[bpp - 1::bpp]
        if any(alphas):
            xs = [x for x, v in enumerate(alphas) if v]
            left, right = min(left, xs[0]), max(right, xs[-1])
            top = min(top, y)
            bottom = y
        prev = line
    if right < 0:
        return None
    return left, top, right + 1, bottom + 1, w, h


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def resolve_asset(value: str | None, base: Path, what: str) -> str | None:
    if not value:
        return None
    p = Path(value)
    if not p.is_absolute():
        p = (base / p).resolve()
    if not p.is_file():
        raise SpecError(f"{what} not found: {p}")
    return p.as_uri()


def css_value(v) -> str:
    s = str(v)
    if re.search(r"[;{}<>]", s):
        raise SpecError(f"Unsafe CSS value: {s!r}")
    return s


# ---------------------------------------------------------------- build

def load_spec(spec_path: Path) -> dict:
    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SpecError(f"Spec is not valid JSON: {e}") from e
    if not isinstance(spec, dict):
        raise SpecError("Spec must be a JSON object")
    return spec


def build_html(spec: dict, base: Path, warnings: list[str]) -> tuple[str, int, int]:
    name = spec.get("template")
    if not name or not re.fullmatch(r"[a-z0-9-]+", name):
        raise SpecError("spec.template is required (e.g. band-top, panel-bottom, centered-classic)")
    tpl_path = TEMPLATES_DIR / f"{name}.html"
    if not tpl_path.is_file():
        avail = sorted(p.stem for p in TEMPLATES_DIR.glob("*.html"))
        raise SpecError(f"Unknown template {name!r}. Available: {', '.join(avail)}")

    w, h = int(spec.get("width", 1080)), int(spec.get("height", 1350))
    if not (200 <= w <= 4000 and 200 <= h <= 6000):
        raise SpecError(f"Unreasonable size {w}x{h}")

    safe = spec.get("safe_area", "auto")
    if safe == "auto":
        safe = "story" if h / w >= 1.6 else "none"
    if safe not in ("story", "none"):
        raise SpecError("safe_area must be auto, story or none")
    pad = 64
    safe_top = round(h * 0.14) if safe == "story" else pad
    safe_bottom = round(h * 0.20) if safe == "story" else pad

    font = spec.get("font", "serif")
    body_font = spec.get("body_font", "serif" if font == "kai" else font)
    for f in (font, body_font):
        if f not in FONT_STACKS:
            raise SpecError(f"font must be one of {', '.join(FONT_STACKS)}")

    colors = dict(DEFAULT_COLORS)
    colors.update(spec.get("colors") or {})

    title = spec.get("title", "")
    lines = title if isinstance(title, list) else str(title).split("\n")
    lines = [ln for ln in (str(x).strip() for x in lines) if ln]
    if not lines:
        raise SpecError("spec.title is required")
    title_html = "".join(f'<span class="line">{esc(ln)}</span>' for ln in lines)

    info = [str(x).strip() for x in (spec.get("info") or []) if str(x).strip()]
    if len(info) > MAX_INFO:
        warnings.append(f"info has {len(info)} lines; only the first {MAX_INFO} are used")
        info = info[:MAX_INFO]
    info_html = "".join(
        f'<li class="row"><span class="num">{i:02d}</span>'
        f'<span class="txt" data-fit data-qa="info-{i}">{esc(t)}</span></li>'
        for i, t in enumerate(info, 1)
    )

    subtitle = str(spec.get("subtitle", "")).strip()
    cta = str(spec.get("cta", "")).strip()

    bg_uri = resolve_asset(spec.get("background"), base, "background")
    logo_uri = resolve_asset(spec.get("logo"), base, "logo")
    logo_style = ""
    if logo_uri and spec.get("logo_trim", True):
        # Crop transparent margins so the visible mark aligns with the layout grid.
        from urllib.request import url2pathname
        from urllib.parse import urlparse
        bbox = alpha_bbox(Path(url2pathname(urlparse(logo_uri).path)))
        if bbox:
            l, t, r, b, iw, ih = bbox
            if (l, t, r, b) != (0, 0, iw, ih):
                logo_style = f' style="object-view-box: inset({t}px {iw - r}px {ih - b}px {l}px)"'
    if not bg_uri:
        warnings.append("no background image; paper colour only")

    root_vars = {
        "--w": f"{w}px", "--h": f"{h}px", "--pad": f"{pad}px",
        "--safe-top": f"{safe_top}px", "--safe-bottom": f"{safe_bottom}px",
        "--ink": colors["ink"], "--accent": colors["accent"],
        "--accent-large": colors["accent_large"], "--paper": colors["paper"],
        "--font-display": FONT_STACKS[font], "--font-body": FONT_STACKS[body_font],
    }
    # Spec overrides beat template defaults (including body.safe-story rules) via !important.
    user_vars: dict = {}
    if spec.get("background_position"):
        user_vars["--bg-pos"] = spec["background_position"]
    if spec.get("logo_height"):
        user_vars["--logo-h"] = f"{int(spec['logo_height'])}px"
    for k, v in (spec.get("vars") or {}).items():
        if not re.fullmatch(r"--[a-z0-9-]+", k):
            raise SpecError(f"vars key must look like --name: {k!r}")
        user_vars[k] = v
    root_css = ":root{" + "".join(f"{k}:{css_value(v)};" for k, v in root_vars.items()) + "}"
    if user_vars:
        root_css += "\n:root, body{" + "".join(
            f"{k}:{css_value(v)} !important;" for k, v in user_vars.items()) + "}"

    fonts_dir = find_fonts_dir()
    if not (fonts_dir / "NotoSerifHK-VF.ttf").is_file():
        warnings.append(f"NotoSerifHK-VF.ttf not found in {fonts_dir}; relying on local() only")
    base_css = (TEMPLATES_DIR / "_base.css").read_text(encoding="utf-8")
    base_css = base_css.replace("{{FONTS_URI}}", fonts_dir.as_uri())

    flags = {"bg": bool(bg_uri), "logo": bool(logo_uri), "subtitle": bool(subtitle),
             "info": bool(info), "cta": bool(cta)}
    body_classes = [f"tpl-{name}", f"font-{font}", f"safe-{safe}"] + \
                   [f"has-{k}" if v else f"no-{k}" for k, v in flags.items()] + [f"info-{len(info)}"]
    body_attrs = (f'class="{" ".join(body_classes)}" data-safe-mode="{safe}" '
                  f'data-safe-top="{safe_top}" data-safe-bottom="{safe_bottom}" data-w="{w}" data-h="{h}"')

    doc = tpl_path.read_text(encoding="utf-8")

    def cond(m: re.Match) -> str:
        key = m.group(1)
        if key not in flags:
            raise SpecError(f"template uses unknown condition {key!r}")
        return m.group(2) if flags[key] else ""

    prev = None
    while prev != doc:  # repeat so nested conditions resolve
        prev = doc
        doc = re.sub(r"<!--if:(\w+)-->(.*?)<!--end:\1-->", cond, doc, flags=re.S)

    replacements = {
        "{{LANG}}": "zh-Hant-HK",
        "{{BASE_CSS}}": base_css,
        "{{ROOT_VARS}}": root_css,
        "{{EXTRA_CSS}}": str(spec.get("css", "")).replace("</", "<\\/"),
        "{{BODY_ATTRS}}": body_attrs,
        "{{BG}}": f'<img class="bg" data-qa="background" alt="" src="{esc(bg_uri)}">' if bg_uri else "",
        "{{LOGO}}": f'<img class="logo" data-qa="logo" alt=""{logo_style} src="{esc(logo_uri)}">' if logo_uri else "",
        "{{TITLE}}": title_html,
        "{{SUBTITLE}}": esc(subtitle),
        "{{INFO}}": info_html,
        "{{CTA}}": esc(cta),
        "{{QA_SCRIPT}}": (TEMPLATES_DIR / "_qa.js").read_text(encoding="utf-8"),
    }
    for k, v in replacements.items():
        doc = doc.replace(k, v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", doc)
    if left:
        raise SpecError(f"template has unknown placeholders: {sorted(set(left))}")
    return doc, w, h


# ---------------------------------------------------------------- browser

def browser_args(browser: str, w: int, h: int, profile: Path, budget: int) -> list[str]:
    return [
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", f"--window-size={w},{h}",
        f"--user-data-dir={profile}", "--no-first-run", "--no-default-browser-check",
        "--disable-extensions", "--disable-sync", "--mute-audio",
        "--disable-background-networking", "--disable-component-update",
        "--allow-file-access-from-files", f"--virtual-time-budget={budget}",
    ]


def png_complete(path: Path) -> bool:
    try:
        with open(path, "rb") as f:
            if f.read(8) != PNG_MAGIC:
                return False
            f.seek(-12, os.SEEK_END)
            return f.read(12)[4:8] == b"IEND"
    except OSError:
        return False


def dom_complete(path: Path) -> bool:
    try:
        return path.read_bytes().rstrip().endswith(b"</html>")
    except OSError:
        return False


def kill_tree(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        proc.kill()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass


def run_browsers(jobs: list[tuple[list[str], Path, Path, callable]], timeout: float) -> None:
    """Start every job at once. Each job is (argv, stdout_file, result_file, is_complete).

    Headless Edge writes its result within a few seconds but can take 15 to 30 s to exit,
    so each process tree is killed as soon as its result file is complete.
    """
    running = []
    for argv, stdout_file, result, done in jobs:
        fh = open(stdout_file, "wb")
        proc = subprocess.Popen(argv, stdout=fh, stderr=subprocess.DEVNULL)
        running.append((proc, fh, result, done))
    deadline = time.monotonic() + timeout
    try:
        while running and time.monotonic() < deadline:
            for item in list(running):
                proc, fh, result, done = item
                if done(result):
                    time.sleep(0.2)  # let the writer flush and close
                    kill_tree(proc)
                    fh.close()
                    running.remove(item)
                elif proc.poll() is not None:
                    fh.close()
                    running.remove(item)
            time.sleep(0.1)
    finally:
        for proc, fh, _, _ in running:
            kill_tree(proc)
            fh.close()


def parse_qa(dom_file: Path) -> dict | None:
    if not dom_file.is_file():
        return None
    out = dom_file.read_bytes().decode("utf-8", errors="replace")
    # The script source also contains the marker text, so take the last <pre> that parses.
    for chunk in reversed(re.findall(r'<pre id="qa-report">(\{[^<]*\})</pre>', out)):
        try:
            return json.loads(html.unescape(chunk))
        except json.JSONDecodeError:
            continue
    return None


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Render a zh-HK poster spec to PNG via headless Edge/Chrome.")
    ap.add_argument("spec")
    ap.add_argument("out")
    ap.add_argument("--keep-html", action="store_true", help="also save the built page as <out>.html")
    ap.add_argument("--report", action="store_true", help="also save the QA report as <out>.qa.json")
    ap.add_argument("--no-qa", action="store_true", help="skip the QA pass (faster)")
    ap.add_argument("--strict", action="store_true", help="exit 1 if QA has any warning")
    ap.add_argument("--browser", help="path to msedge.exe or chrome.exe")
    ap.add_argument("--budget", type=int, default=4000, help="virtual time budget in ms (default 4000)")
    ap.add_argument("--timeout", type=float, default=90, help="seconds to wait for the browser (default 90)")
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass

    spec_path = Path(a.spec).resolve()
    out = Path(a.out).resolve()
    warnings: list[str] = []
    try:
        spec = load_spec(spec_path)
        page, w, h = build_html(spec, spec_path.parent, warnings)
        browser = find_browser(a.browser)
        out.parent.mkdir(parents=True, exist_ok=True)

        work = Path(tempfile.mkdtemp(prefix="zhposter-"))
        try:
            page_path = work / "page.html"
            page_path.write_text(page, encoding="utf-8")
            url = page_path.as_uri()
            tmp_png, dom_file = work / "shot.png", work / "dom.html"
            report = None
            if not a.no_qa:
                # Pass 1: run the page script (auto-fit + checks) and read the report from the DOM.
                run_browsers([(browser_args(browser, w, h, work / "profile-qa", a.budget)
                               + ["--dump-dom", url], dom_file, dom_file, dom_complete)], a.timeout)
                report = parse_qa(dom_file)
                if report is None:
                    warnings.append("QA pass returned no report (page script did not finish in time?)")
                elif report["fitted"]:
                    # Bake the fitted sizes so the screenshot never depends on script timing.
                    baked = "".join(
                        f'[data-qa="{f["el"]}"]{{font-size:{float(f["to"]):.0f}px !important}}'
                        for f in report["fitted"] if re.fullmatch(r"[\w-]+", str(f["el"])))
                    page = page.replace("</head>", f'<style id="baked-fit">{baked}</style>\n</head>', 1)
                    page_path.write_text(page, encoding="utf-8")
            # Pass 2: screenshot.
            run_browsers([(browser_args(browser, w, h, work / "profile-shot", a.budget)
                           + [f"--screenshot={tmp_png}", url], work / "shot.log", tmp_png, png_complete)],
                         a.timeout)
            if not png_complete(tmp_png):
                raise SpecError(f"Browser did not write a complete screenshot within {a.timeout}s")
            got = png_size(tmp_png)
            if got != (w, h):
                raise SpecError(f"Screenshot is {got[0]}x{got[1]}, expected {w}x{h}")
            shutil.copyfile(tmp_png, out)
            if a.keep_html:
                out.with_suffix(".html").write_text(page, encoding="utf-8")
        finally:
            shutil.rmtree(work, ignore_errors=True)
    except (SpecError, subprocess.TimeoutExpired, OSError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    print(f"OK {out} {w}x{h} template={spec['template']} browser={Path(browser).name}")
    if report:
        used = sorted({f["family"] for f in report["fonts"] if f["status"] == "loaded"})
        print("fonts loaded: " + (", ".join(used) if used else "NONE"))
        if not used:
            warnings.append("no web font loaded; text is in a system fallback font")
        for f in report["fitted"]:
            print(f"auto-fit: {f['el']} {f['from']:.0f}px -> {f['to']:.0f}px")
        warnings += report["warnings"]
        if a.report:
            out.with_suffix(".qa.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                                   encoding="utf-8")
    for wmsg in warnings:
        print(f"WARN: {wmsg}")
    return 1 if (a.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
