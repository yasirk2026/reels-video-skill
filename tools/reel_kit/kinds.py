# Shot kinds for vertical reels. Each kind returns the HTML for one shot inside its content box and appends
# GSAP calls (helpers in JSLIB) to c.js. Times are seconds inside the section. See KINDS.md for every option.
# Written for this kit; the idea of word-cued kinds and the "words" reveal come from ytb-edit-kit by Mo (MIT).
import re

JSLIB = r"""
const tl = gsap.timeline({ paused: true });
const $ = (id) => "#" + id;
function hide(id) { gsap.set($(id), { opacity: 0 }); }
function showAt(id, a) { tl.set($(id), { opacity: 1 }, a); }
function hideAt(id, a) { tl.set($(id), { opacity: 0 }, a); }
function setAt(id, p, a) { tl.set($(id), p, a); }
function rise(id, a) { tl.fromTo($(id), { y: 46, opacity: 0 }, { y: 0, opacity: 1, duration: 0.32, ease: "expo.out" }, a); }
function popIn(id, a) { tl.fromTo($(id), { scale: 0.82, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "back.out(1.8)" }, a); }
function slideUp(id, a) { tl.fromTo($(id), { yPercent: 115 }, { yPercent: 0, duration: 0.4, ease: "expo.out" }, a); }
function drawLine(id, a, d) {
  const el = document.getElementById(id); const L = el.getTotalLength();
  gsap.set(el, { strokeDasharray: L, strokeDashoffset: L });
  tl.to(el, { strokeDashoffset: 0, duration: d, ease: "power2.out" }, a);
}
function countUp(id, a, d, to, dec, pre, suf) {
  const el = document.getElementById(id); const o = { v: 0 };
  el.textContent = pre + (0).toFixed(dec) + suf;
  tl.to(o, { v: to, duration: d, ease: "power2.out", onUpdate: () => { el.textContent = pre + o.v.toFixed(dec) + suf; } }, a);
}
function zoomTo(id, a, s, ox, oy) { tl.to($(id), { scale: s, transformOrigin: ox + "% " + oy + "%", duration: 0.55, ease: "power2.inOut" }, a); }
"""

CSS = r"""
.box { position: absolute; }
.panelc { position: absolute; inset: 0; border-radius: 34px; background: var(--panel); box-shadow: 0 30px 80px rgba(40,10,12,.18); overflow: hidden; }
/* words */
.words { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .06em;
  font-family: var(--ft); font-weight: var(--wt); color: var(--ink); text-transform: uppercase; line-height: 1.02; text-align: center; }
.words .ln { display: flex; gap: .24em; flex-wrap: wrap; justify-content: center; }
.words .m { overflow: hidden; display: inline-block; padding: .05em .03em; }
.words .u { display: inline-block; }
.words .g { background: var(--ac); color: var(--panel); padding: 0 .16em; border-radius: .12em; }
.words.over { color: #fff; text-shadow: 0 6px 28px rgba(0,0,0,.6), 0 2px 4px rgba(0,0,0,.5); }
.words.over .g { color: #fff; text-shadow: none; }
/* browser window for screens */
.win { position: absolute; inset: 0; border-radius: 28px; overflow: hidden; background: #fff; box-shadow: 0 30px 80px rgba(40,10,12,.22), 0 0 0 2px rgba(0,0,0,.06); }
.wbar { position: absolute; left: 0; right: 0; top: 0; height: 64px; background: #EEF0F3; display: flex; align-items: center; gap: 12px; padding: 0 22px; }
.wbar i { width: 16px; height: 16px; border-radius: 50%; background: #C9CDD3; display: block; flex: none; }
.wbar .url { flex: 1; height: 40px; margin-left: 10px; border-radius: 20px; background: #fff; font: 500 23px var(--fm), monospace; color: #50555C;
  display: flex; align-items: center; padding: 0 18px; white-space: nowrap; overflow: hidden; }
.wview { position: absolute; left: 0; right: 0; top: 64px; bottom: 0; overflow: hidden; background: #fff; }
.wz { position: absolute; inset: 0; transform-origin: 50% 0; }
.wz img, .wz video { position: absolute; left: 0; width: 100%; display: block; }
.mk { position: absolute; border: 6px solid var(--ac); border-radius: 14px; box-shadow: 0 0 0 4000px rgba(20,8,10,.30); }
/* sticker (any kind) */
.stk { position: absolute; right: 18px; top: -26px; padding: 14px 26px; border-radius: 18px; background: var(--ac); color: #fff;
  font: var(--wt) 38px var(--ft); box-shadow: 0 14px 34px rgba(40,10,12,.35); white-space: nowrap; z-index: 5; }
/* Search Console */
.gsc { position: absolute; inset: 0; border-radius: 28px; background: #fff; overflow: hidden; box-shadow: 0 30px 80px rgba(40,10,12,.2); font-family: var(--fb); }
.gsc .hd { position: absolute; left: 34px; right: 34px; top: 26px; height: 60px; display: flex; align-items: center; justify-content: space-between; }
.gsc .hd b { font: 600 36px var(--fb); color: #202124; }
.gsc .hd span { font: 500 24px var(--fb); color: #5F6368; border: 2px solid #DADCE0; border-radius: 30px; padding: 8px 20px; }
.gsc .tiles { position: absolute; left: 30px; right: 30px; top: 104px; height: 150px; display: flex; gap: 14px; }
.gsc .tile { flex: 1; border-radius: 14px; padding: 18px 20px; color: #fff; display: flex; flex-direction: column; justify-content: space-between; }
.gsc .tile.off { background: #fff !important; color: #5F6368; border: 2px solid #DADCE0; }
.gsc .tile small { font: 500 22px var(--fb); opacity: .95; }
.gsc .tile big { font: 600 52px var(--fb); }
.gsc svg { position: absolute; left: 30px; top: 280px; }
.gsc .ax { position: absolute; bottom: 20px; font: 500 22px var(--fb); color: #80868B; }
/* chat (ChatGPT style, generic) */
.chat { position: absolute; inset: 0; border-radius: 28px; background: #212121; overflow: hidden; box-shadow: 0 30px 80px rgba(0,0,0,.35); font-family: var(--fb); }
.chat .hd { height: 74px; display: flex; align-items: center; justify-content: center; gap: 12px; color: #ECECEC; font: 600 30px var(--fb); border-bottom: 1px solid #333; }
.chat .hd i { width: 30px; height: 30px; border-radius: 50%; border: 3px solid #ECECEC; display: block; }
.chat .body { position: absolute; left: 36px; right: 36px; top: 104px; bottom: 30px; display: flex; flex-direction: column; gap: 26px; }
.chat .ub { align-self: flex-end; max-width: 82%; background: #303030; color: #ECECEC; border-radius: 30px; padding: 20px 28px; line-height: 1.35; }
.chat .ans { color: #ECECEC; line-height: 1.45; }
.chat .ans span, .chat .ub span, .srch .bar span { opacity: 0; }
.chat .hl, .aio .hl { border-radius: 8px; padding: 0 4px; }
.chat .src { display: flex; flex-wrap: wrap; gap: 12px; }
.chat .src b { font: 500 22px var(--fb); color: #CFCFCF; background: #2F2F2F; border-radius: 20px; padding: 8px 16px; }
/* Google search / AI Overview */
.srch { position: absolute; inset: 0; border-radius: 28px; background: #fff; overflow: hidden; box-shadow: 0 30px 80px rgba(40,10,12,.2); font-family: Arial, var(--fb); }
.srch .bar { position: absolute; left: 30px; right: 30px; top: 28px; height: 78px; border-radius: 39px; border: 2px solid #DFE1E5; box-shadow: 0 2px 8px rgba(32,33,36,.12);
  display: flex; align-items: center; padding: 0 30px; font: 400 32px Arial, var(--fb); color: #202124; white-space: nowrap; overflow: hidden; }
.srch .list { position: absolute; left: 40px; right: 40px; top: 136px; display: flex; flex-direction: column; gap: 26px; }
.srch .res { position: relative; padding: 14px 18px; border-radius: 16px; }
.srch .res em { display: block; font: 400 22px Arial; color: #4D5156; font-style: normal; margin-bottom: 4px; }
.srch .res b { display: block; font: 400 32px Arial; color: #1A0DAB; margin-bottom: 6px; }
.srch .res p { font: 400 24px/1.4 Arial; color: #4D5156; }
.srch .res.mkd { outline: 6px solid var(--ac); }
.aio { position: absolute; left: 30px; right: 30px; top: 132px; bottom: 26px; border-radius: 22px; background: #F3F6FC; padding: 26px 30px; }
.aio .ttl { font: 700 28px Arial; color: #202124; margin-bottom: 16px; display: flex; gap: 12px; align-items: center; }
.aio .ttl i { width: 30px; height: 30px; display: block; background: linear-gradient(135deg, #4285F4, #9B72CB, #D96570); clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); }
.aio .txt { font: 400 29px/1.5 Arial; color: #202124; }
.aio .txt span { opacity: 0; }
.aio .cards { position: absolute; left: 30px; right: 30px; bottom: 26px; display: flex; gap: 14px; }
.aio .card { flex: 1; background: #fff; border-radius: 16px; padding: 14px 16px; border: 2px solid #E3E7EE; }
.aio .card b { display: block; font: 700 22px/1.3 Arial; color: #202124; } .aio .card em { font: 400 19px Arial; color: #5F6368; font-style: normal; }
.aio .card.mkd { border: 5px solid var(--ac); }
/* list */
.lst { position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center; gap: 30px; padding: 40px 48px; }
.lst h3 { font: var(--wt) 54px/1.1 var(--ft); color: var(--ink); margin-bottom: 8px; }
.lst .row { display: flex; align-items: center; gap: 26px; font: var(--wb) 44px/1.2 var(--fb); color: var(--ink); }
.lst .ic { width: 66px; height: 66px; border-radius: 50%; flex: none; display: flex; align-items: center; justify-content: center; color: #fff; font: 800 40px var(--fb); }
/* versus */
.vs { position: absolute; inset: 0; display: flex; flex-direction: column; gap: 22px; }
.vs .half { flex: 1; border-radius: 30px; padding: 30px 40px; display: flex; flex-direction: column; justify-content: center; gap: 14px; position: relative; }
.vs .half h4 { font: var(--wt) 40px var(--ft); text-transform: uppercase; letter-spacing: .02em; }
.vs .half p { font: var(--wb) 40px/1.25 var(--fb); }
.vs .a { background: var(--acs); color: var(--ink); } .vs .b { background: var(--ac); color: #fff; }
.vs .strike { position: absolute; left: 30px; right: 30px; top: 50%; height: 8px; border-radius: 4px; background: var(--bad); transform-origin: 0 50%; }
/* stat */
.stat { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; text-align: center; }
.stat big { font: var(--wt) 230px/1 var(--ft); color: var(--ac); }
.stat p { font: var(--wb) 50px/1.2 var(--fb); color: var(--ink); max-width: 900px; }
.stat small { font: 500 26px var(--fb); color: var(--mut); }
.stat.over big, .stat.over p, .stat.over small { color: #fff; text-shadow: 0 6px 26px rgba(0,0,0,.6); }
/* pop-up image card */
.popc { position: absolute; border-radius: 26px; overflow: hidden; background: #fff; border: 10px solid #fff; box-shadow: 0 30px 80px rgba(0,0,0,.45); }
.popc img, .popc video { width: 100%; height: 100%; object-fit: cover; display: block; border-radius: 16px; }
.popcap { position: absolute; left: 0; right: 0; text-align: center; font: var(--wt) 44px var(--ft); color: #fff; text-shadow: 0 4px 20px rgba(0,0,0,.6); }
/* call to action */
.cta { position: absolute; left: 0; right: 0; top: 0; bottom: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 28px; text-align: center; }
.cta h2 { font: var(--wt) 64px/1.1 var(--ft); color: #fff; text-shadow: 0 6px 26px rgba(0,0,0,.6); max-width: 920px; }
.cta .btn { background: var(--ac); color: #fff; border-radius: 60px; padding: 26px 56px; font: var(--wt) 54px var(--ft); box-shadow: 0 20px 50px rgba(0,0,0,.4); }
.cta small { font: 600 34px var(--fb); color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,.6); }
/* on the cream card (split, pip, full) the CTA text is dark, not white (fixed Dec 21, reel ai-answers-honest-pages) */
.cta.card h2 { color: #4A0F14; color: var(--ink); text-shadow: none; }
.cta.card small { color: #6B1E24; color: var(--ac); text-shadow: none; }
"""

ICON_OK, ICON_NO = "&#10003;", "&#10005;"


def _tokens(text):
    return re.findall(r"\S+", text)


def _mark_phrases(toks, phrases, norm):
    """Indexes of tokens that belong to any of the phrases (case and punctuation ignored)."""
    hit = set(); nt = [norm(t) for t in toks]
    for ph in phrases or []:
        want = [norm(p) for p in ph.split() if norm(p)]
        for i in range(len(nt) - len(want) + 1):
            if nt[i:i + len(want)] == want: hit.update(range(i, i + len(want)))
    return hit


def _fit_font(text_len, width, height, start, lo=22, lh=1.45, cw=0.52):
    fs = start
    while fs > lo:
        per_line = max(1, int(width / (cw * fs)))
        if (text_len / per_line + 1) * fs * lh <= height: break
        fs -= 1
    return fs


def k_talk(s, c):
    return ""


def k_words(s, c):
    size = s.get("size", 120); gold = set(s.get("gold", [])); lines = ""; n = 0; ci = 0; cands = c.words
    for ln in s["lines"]:
        sp = ""
        chars = sum(len(w) for w in ln) + len(ln) - 1
        if chars * 0.66 * size > c.box[2] - 40: c.warn(f'words line "{" ".join(ln)}" may be too wide at size {size}: lower size=')
        for wd in ln:
            at = None
            for q in range(ci, len(cands)):
                if c.norm(cands[q]["w"]) == c.norm(wd): at = cands[q]["s"]; ci = q + 1; break
            if at is None: at = c.t + 0.12 * n
            i = c.id(f"u{n}"); cls = "u g" if wd in gold else "u"
            sp += f'<span class="m"><span class="{cls}" id="{i}">{c.esc(wd)}</span></span>'
            c.js.append(f'slideUp("{i}",{max(at - .05, c.t):.3f});'); n += 1
        lines += f'<div class="ln">{sp}</div>'
    return f'<div class="words{" over" if c.over else ""}" style="font-size:{size}px">{lines}</div>'


def k_screen(s, c):
    src = s["src"]; bw, bh = c.box[2], c.box[3]; vh = bh - 64
    iw, ih = c.size(src); k = bw / iw if iw else 1.0
    shift = s.get("scroll", 0) * k
    vid = src.lower().endswith((".mp4", ".mov", ".webm", ".m4v"))
    sty = f'top:{-shift:.0f}px'
    inner = (c.vid(c.id("v"), src, c.t, c.d, s.get("mstart", 0), f' style="{sty}"') if vid
             else f'<img id="{c.id("im")}" src="{c.asset(src)}" alt="" style="{sty}" />')
    mk = ""; ox, oy = 50, 0
    if s.get("mark"):
        x, y, w, h = s["mark"]; L, T, W, Hh = x * k, y * k - shift, w * k, h * k
        mk = f'<div class="mk" id="{c.id("mk")}" style="left:{L - 8:.0f}px;top:{T - 8:.0f}px;width:{W + 16:.0f}px;height:{Hh + 16:.0f}px"></div>'
        ma = c.at(s.get("mark_at"), c.t + 0.8)
        c.js.append(f'hide("{c.id("mk")}");popIn("{c.id("mk")}",{ma:.3f});')
        ox, oy = min(95, max(5, (L + W / 2) / bw * 100)), min(95, max(5, (T + Hh / 2) / vh * 100))
    if s.get("focus"):
        fx, fy = s["focus"]; ox, oy = fx * k / bw * 100, (fy * k - shift) / vh * 100
    if s.get("zoom"):
        za = c.at(s.get("zoom_at") or s.get("mark_at"), c.t + 0.8) + (0.35 if s.get("mark") else 0)
        c.js.append(f'zoomTo("{c.id("z")}",{za:.3f},{float(s["zoom"]):.2f},{ox:.1f},{oy:.1f});')
    label = c.esc(s.get("label", ""))
    return (f'<div class="win"><div class="wbar"><i></i><i></i><i></i><div class="url">{label}</div></div>'
            f'<div class="wview"><div class="wz" id="{c.id("z")}">{inner}{mk}</div></div></div>')


GSC_M = [("clicks", "Total clicks", "#1A73E8"), ("impressions", "Total impressions", "#5E35B1"),
         ("ctr", "Average CTR", "#00897B"), ("position", "Average position", "#E8710A")]


def k_gsc(s, c):
    bw, bh = c.box[2], c.box[3]
    on = set(s.get("on", ("clicks", "impressions")))
    shown = [m for m in GSC_M if s.get(m[0]) is not None]
    if not shown: c.warn("gsc shot has no numbers: give clicks=, impressions=, ctr= or position= (real numbers only)")
    tiles = ""
    for key, lab, col in shown:
        tid = c.id("t" + key)
        tiles += (f'<div class="tile{"" if key in on else " off"}" id="{tid}" style="background:{col}">'
                  f'<small>{lab}</small><big>{c.esc(str(s[key]))}</big></div>')
    cw, ch = bw - 60, bh - 280 - 60
    grid = "".join(f'<line x1="0" x2="{cw}" y1="{ch * q / 4:.0f}" y2="{ch * q / 4:.0f}" stroke="#E8EAED" stroke-width="2"/>' for q in range(1, 4))
    paths = ""; da = c.at(s.get("draw_at"), c.t + 0.35)
    for key, lab, col in GSC_M:
        ser = (s.get("series") or {}).get(key)
        if not ser or key not in on: continue
        mx, mn = max(ser), min(ser); rng = (mx - mn) or 1
        pts = [(cw * q / max(1, len(ser) - 1), 16 + (ch - 32) * (1 - (v - mn) / rng)) for q, v in enumerate(ser)]
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts); pid = c.id("p" + key)
        paths += f'<path id="{pid}" d="{d}" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
        c.js.append(f'drawLine("{pid}",{da:.3f},1.3);')
    dates = s.get("dates", ("", ""))
    if s.get("mark"):
        tid = c.id("t" + s["mark"]); ma = c.at(s.get("mark_at"), c.t + 1.2)
        c.js.append(f'tl.fromTo("#{tid}",{{scale:1}},{{scale:1.08,duration:.25,ease:"back.out(2)",yoyo:true,repeat:1}},{ma:.3f});')
        c.js.append(f'setAt("{tid}",{{boxShadow:"0 0 0 6px {c.theme["accent"]}"}},{ma:.3f});')
    return (f'<div class="gsc"><div class="hd"><b>Performance</b><span>{c.esc(s.get("range", "Last 3 months"))}</span></div>'
            f'<div class="tiles">{tiles}</div>'
            f'<svg width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}">{grid}{paths}</svg>'
            f'<div class="ax" style="left:34px">{c.esc(dates[0])}</div><div class="ax" style="right:34px">{c.esc(dates[1])}</div></div>')


def _type_on(c, ids, start, per):
    for q, i in enumerate(ids): c.js.append(f'showAt("{i}",{start + q * per:.3f});')
    return start + len(ids) * per


def k_chat(s, c):
    bw, bh = c.box[2], c.box[3]
    prompt = s["prompt"]; ans = _tokens(s.get("answer", ""))
    hl = _mark_phrases(ans, s.get("highlight"), c.norm)
    fs = _fit_font(len(s.get("answer", "")) + len(prompt) + 40, bw - 72, bh - 150 - (60 if s.get("sources") else 0), 36)
    pid = [c.id(f"c{q}") for q in range(len(prompt))]
    ub = "".join(f'<span id="{i}">{c.esc(ch)}</span>' for i, ch in zip(pid, prompt))
    per = min(0.035, 1.2 / max(1, len(prompt)))
    end_p = _type_on(c, pid, c.t + 0.15, per)
    a0 = c.at(s.get("answer_at"), end_p + 0.35)
    aid = [c.id(f"a{q}") for q in range(len(ans))]
    room = max(0.6, c.e - a0 - 0.5); step = min(0.07, room / max(1, len(ans)))
    spans = ""
    for q, (i, w) in enumerate(zip(aid, ans)):
        spans += f'<span id="{i}"{" class=hl" if q in hl else ""}>{c.esc(w)}</span> '
    _type_on(c, aid, a0, step)
    if hl:
        ha = c.at(s.get("highlight_at"), a0 + step * (min(hl) + 1) + 0.1)
        for q in sorted(hl): c.js.append(f'setAt("{aid[q]}",{{backgroundColor:"{c.theme["accent"]}",color:"#fff"}},{ha:.3f});')
    src = ""
    if s.get("sources"):
        sid = c.id("src"); src = f'<div class="src" id="{sid}">' + "".join(f"<b>{c.esc(x)}</b>" for x in s["sources"]) + "</div>"
        c.js.append(f'hide("{sid}");rise("{sid}",{a0 + step * len(ans) + 0.15:.3f});')
    return (f'<div class="chat"><div class="hd"><i></i>{c.esc(s.get("title", "ChatGPT"))}</div>'
            f'<div class="body" style="font-size:{fs}px"><div class="ub">{ub}</div><div class="ans">{spans}</div>{src}</div></div>')


def _search_bar(s, c):
    q = s.get("query", ""); qid = [c.id(f"q{n}") for n in range(len(q))]
    bar = "".join(f'<span id="{i}">{c.esc(ch)}</span>' for i, ch in zip(qid, q))
    end = _type_on(c, qid, c.t + 0.1, min(0.03, 0.9 / max(1, len(q))))
    return f'<div class="bar">{bar}</div>', end


def k_serp(s, c):
    bar, end = _search_bar(s, c); rows = ""
    for n, r in enumerate(s.get("results", [])):
        title, url = r[0], r[1]; snip = r[2] if len(r) > 2 else ""
        rid = c.id(f"r{n}")
        rows += f'<div class="res" id="{rid}"><em>{c.esc(url)}</em><b>{c.esc(title)}</b><p>{c.esc(snip)}</p></div>'
        c.js.append(f'hide("{rid}");rise("{rid}",{end + 0.2 + 0.22 * n:.3f});')
    if s.get("mark") is not None:
        ma = c.at(s.get("mark_at"), end + 1.2); mid = c.id(f'r{s["mark"]}')
        c.js.append(f'setAt("{mid}",{{outline:"6px solid {c.theme["accent"]}"}},{ma:.3f});')
        for n in range(len(s.get("results", []))):
            if n != s["mark"]: c.js.append(f'tl.to("#{c.id(f"r{n}")}",{{opacity:.35,duration:.25}},{ma:.3f});')
    return f'<div class="srch">{bar}<div class="list">{rows}</div></div>'


def k_aio(s, c):
    bar, end = _search_bar(s, c)
    toks = _tokens(s.get("text", "")); hl = _mark_phrases(toks, s.get("highlight"), c.norm)
    ids = [c.id(f"w{n}") for n in range(len(toks))]
    a0 = c.at(s.get("text_at"), end + 0.35); step = min(0.05, max(0.6, c.e - a0 - 0.8) / max(1, len(toks)))
    txt = "".join(f'<span id="{i}"{" class=hl" if n in hl else ""}>{c.esc(w)}</span> ' for n, (i, w) in enumerate(zip(ids, toks)))
    _type_on(c, ids, a0, step)
    if hl:
        ha = c.at(s.get("highlight_at"), a0 + step * (min(hl) + 1) + 0.1)
        for n in sorted(hl): c.js.append(f'setAt("{ids[n]}",{{backgroundColor:"{c.theme["accent"]}",color:"#fff"}},{ha:.3f});')
    cards = ""
    for n, src in enumerate(s.get("sources", [])[:3]):
        cid = c.id(f"k{n}"); title, site = (src if isinstance(src, (list, tuple)) else (src, ""))
        cards += f'<div class="card" id="{cid}"><b>{c.esc(title)}</b><em>{c.esc(site)}</em></div>'
        c.js.append(f'hide("{cid}");rise("{cid}",{a0 + step * len(toks) + 0.1 + 0.15 * n:.3f});')
    if s.get("mark_source") is not None:
        ma = c.at(s.get("mark_at"), c.e - 1.0)
        c.js.append(f'setAt("{c.id("k" + str(s["mark_source"]))}",{{border:"5px solid {c.theme["accent"]}"}},{ma:.3f});')
    fs = _fit_font(len(s.get("text", "")), c.box[2] - 120, c.box[3] - 132 - 200, 29, lh=1.5)
    return (f'<div class="srch">{bar}<div class="aio"><div class="ttl"><i></i>AI Overview</div>'
            f'<div class="txt" style="font-size:{fs}px">{txt}</div><div class="cards">{cards}</div></div></div>')


def k_list(s, c):
    rows = ""; col = {"g": ("var(--good)", ICON_OK), "x": ("var(--bad)", ICON_NO)}
    h = f'<h3 id="{c.id("h")}">{c.esc(s["title"])}</h3>' if s.get("title") else ""
    if h: c.js.append(f'hide("{c.id("h")}");rise("{c.id("h")}",{c.t + .05:.3f});')
    for n, it in enumerate(s["items"]):
        text, mark, word = (list(it) + [None, None])[:3]
        bg, ic = col.get(mark, ("var(--ac)", str(n + 1)))
        rid = c.id(f"r{n}"); at = c.at(word, c.t + 0.25 + 0.5 * n)
        rows += f'<div class="row" id="{rid}"><div class="ic" style="background:{bg}">{ic}</div><div>{c.esc(text)}</div></div>'
        c.js.append(f'hide("{rid}");rise("{rid}",{at:.3f});')
    return f'<div class="panelc"><div class="lst">{h}{rows}</div></div>'


def k_versus(s, c):
    (lt, li), (rt, ri) = s["left"], s["right"]
    ra = c.at(s.get("right_at"), c.t + c.d / 2)
    a, b = c.id("a"), c.id("b")
    c.js.append(f'hide("{a}");rise("{a}",{c.t + .05:.3f});hide("{b}");rise("{b}",{ra:.3f});')
    strike = ""
    if s.get("strike_at"):
        st = c.id("st"); strike = f'<div class="strike" id="{st}"></div>'
        c.js.append(f'tl.fromTo("#{st}",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"power2.out"}},{c.at(s["strike_at"], ra - .3):.3f});')
    ps = lambda items: "".join(f"<p>{c.esc(x)}</p>" for x in items)
    return (f'<div class="vs"><div class="half a" id="{a}"><h4>{c.esc(lt)}</h4>{ps(li)}{strike}</div>'
            f'<div class="half b" id="{b}"><h4>{c.esc(rt)}</h4>{ps(ri)}</div></div>')


def k_stat(s, c):
    val = str(s["value"]); m = re.match(r"^([^\d]*)([\d.,]+)(.*)$", val); vid = c.id("v")
    at = c.at(s.get("count_at"), c.t + 0.1)
    if m:
        num = float(m.group(2).replace(",", "")); dec = len(m.group(2).split(".")[1]) if "." in m.group(2) else 0
        c.js.append(f'countUp("{vid}",{at:.3f},.9,{num},{dec},"{c.esc(m.group(1))}","{c.esc(m.group(3))}");')
    lid = c.id("l"); c.js.append(f'hide("{lid}");rise("{lid}",{at + .3:.3f});')
    src = f'<small>{c.esc(s["source"])}</small>' if s.get("source") else ""
    inner = f'<div class="stat{" over" if c.over else ""}"><big id="{vid}">{c.esc(val)}</big><p id="{lid}">{c.esc(s.get("label", ""))}</p>{src}</div>'
    return inner if c.over else f'<div class="panelc">{inner}</div>'


def k_pop(s, c):
    src = s["src"]; bw, bh = c.box[2], c.box[3]; iw, ih = c.size(src)
    cap_h = 70 if s.get("cap") else 0
    k = min((bw - 40) / iw, (bh - cap_h - 20) / ih) if iw and ih else 1
    w, h = iw * k, ih * k; L, T = (bw - w) / 2, 0
    pid = c.id("p"); at = c.at(s.get("pop_at"), c.t + 0.05)
    vid = src.lower().endswith((".mp4", ".mov", ".webm", ".m4v"))
    inner = c.vid(c.id("v"), src, c.t, c.d, s.get("mstart", 0)) if vid else f'<img src="{c.asset(src)}" alt="" />'
    c.js.append(f'hide("{pid}");popIn("{pid}",{at:.3f});')
    cap = ""
    if s.get("cap"):
        cid = c.id("cp"); cap = f'<div class="popcap" id="{cid}" style="top:{T + h + 18:.0f}px">{c.esc(s["cap"])}</div>'
        c.js.append(f'hide("{cid}");rise("{cid}",{at + .2:.3f});')
    return f'<div class="popc" id="{pid}" style="left:{L:.0f}px;top:{T:.0f}px;width:{w:.0f}px;height:{h:.0f}px">{inner}</div>{cap}'


def k_cta(s, c):
    h, b = c.id("h"), c.id("b"); ba = c.at(s.get("button_at"), c.t + 0.6)
    c.js.append(f'hide("{h}");rise("{h}",{c.t + .05:.3f});hide("{b}");popIn("{b}",{ba:.3f});')
    sub = ""
    if s.get("sub"):
        sid = c.id("s"); sub = f'<small id="{sid}">{c.esc(s["sub"])}</small>'; c.js.append(f'hide("{sid}");rise("{sid}",{ba + .25:.3f});')
    return (f'<div class="cta{"" if c.over else " card"}"><h2 id="{h}">{c.esc(s.get("line", "Free SEO + AI search audit"))}</h2>'
            f'<div class="btn" id="{b}">{c.esc(s.get("button", "Link in bio"))}</div>{sub}</div>')


KINDS = {"talk": k_talk, "words": k_words, "screen": k_screen, "gsc": k_gsc, "chat": k_chat, "serp": k_serp, "aio": k_aio,
         "list": k_list, "versus": k_versus, "stat": k_stat, "pop": k_pop, "cta": k_cta}
# where each kind goes when the shot doesn't say: avatar full screen ("talk"), content on top with the avatar under
# it ("split"), content with a small round avatar ("pip"), or content only ("full")
DEFAULT_LAYOUT = {"talk": "talk", "words": "talk", "pop": "talk", "cta": "talk", "stat": "split", "screen": "split",
                  "gsc": "split", "chat": "split", "serp": "split", "aio": "split", "list": "split", "versus": "split"}
