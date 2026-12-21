# Brand values for the reel engine, read from brand/design.json.
# font_css() (local copies of Google Fonts so renders are deterministic) is from ytb-edit-kit's theme.py by Mo (MIT).
import json, pathlib, re

DEFAULT = {
    "background": "#F7EFE7", "panel": "#FFF9F3", "text": "#4A0F14", "accent": "#6B1E24", "accent_soft": "#EAD9C6",
    "muted": "#B08A7A", "caption_text": "#FFFFFF", "caption_highlight": "#6B1E24", "caption_highlight_text": "#FFFFFF",
    "good": "#1E8E3E", "bad": "#D93025",
    "font_title": "Poppins ExtraBold", "font_body": "Inter SemiBold", "font_mono": "JetBrains Mono",
    "caption_size": 66, "caption_words": 3, "captions": True,
}


class Theme:
    def __init__(self, root):
        f = pathlib.Path(root) / "brand" / "design.json"
        d = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}
        self.found = bool(d)
        self.v = {**DEFAULT, **{k: v for k, v in d.items() if v is not None}}

    def __getitem__(self, k): return self.v[k]
    def get(self, k, default=None): return self.v.get(k, default)

    @staticmethod
    def family(name):   # "Poppins ExtraBold" -> "Poppins"
        w = {"thin", "light", "regular", "medium", "semibold", "bold", "extrabold", "black"}
        p = name.split(); return " ".join(p[:-1]) if len(p) > 1 and p[-1].lower() in w else name

    @staticmethod
    def weight(name, default=700):
        w = {"thin": 100, "light": 300, "regular": 400, "medium": 500, "semibold": 600, "bold": 700, "extrabold": 800, "black": 900}
        p = name.split(); return w.get(p[-1].lower(), default) if len(p) > 1 else default

    def css_vars(self):
        v = self.v
        return (f':root{{--bg:{v["background"]};--panel:{v["panel"]};--ink:{v["text"]};--ac:{v["accent"]};'
                f'--acs:{v["accent_soft"]};--mut:{v["muted"]};--good:{v["good"]};--bad:{v["bad"]};'
                f'--ct:{v["caption_text"]};--ch:{v["caption_highlight"]};--cht:{v["caption_highlight_text"]};'
                f'--ft:"{self.family(v["font_title"])}";--fb:"{self.family(v["font_body"])}";--fm:"{self.family(v["font_mono"])}";'
                f'--wt:{self.weight(v["font_title"], 800)};--wb:{self.weight(v["font_body"], 600)};}}')

    def font_css(self, project_dir):
        """Download Google Fonts .woff2 locally so HyperFrames renders deterministically and single-weight fonts never 400."""
        import urllib.request
        fams = list(dict.fromkeys([self.family(self.v["font_title"]), self.family(self.v["font_body"]), self.family(self.v["font_mono"])]))
        fdir = pathlib.Path(project_dir) / "assets" / "fonts"
        fdir.mkdir(parents=True, exist_ok=True)
        ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
        css_blocks, fallback_links = [], []
        for fam in fams:
            slug = fam.replace(" ", "+")
            css_text = None
            for suffix in (":wght@400;500;600;700;800;900", ":wght@400;700", ""):
                url = f"https://fonts.googleapis.com/css2?family={slug}{suffix}&display=block"
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": ua})
                    with urllib.request.urlopen(req, timeout=6) as r:
                        css_text = r.read().decode("utf8")
                        break
                except Exception:
                    continue
            if not css_text:
                fallback_links.append(f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={slug}&display=block" />')
                continue

            def _save_font(m):
                u = m.group(1)
                name = re.sub(r"[^a-zA-Z0-9._-]", "_", fam) + "_" + u.rsplit("/", 1)[-1]
                dst = fdir / name
                if not dst.exists():
                    try:
                        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": ua}), timeout=8) as r:
                            dst.write_bytes(r.read())
                    except Exception:
                        return m.group(0)
                return f'url("assets/fonts/{name}")'
            css_blocks.append(re.sub(r"url\((https://[^)]+)\)", _save_font, css_text))
        out = "\n      ".join(fallback_links)
        if css_blocks:
            out += ("\n      " if out else "") + "<style>\n" + "\n".join(css_blocks) + "\n      </style>"
        return out
