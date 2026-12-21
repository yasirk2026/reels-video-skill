# Reel kit: layouts and shot kinds

One `dict(...)` per shot in the reel's `shots.py`. Every shot needs:
- `at`: the first words it starts on, written exactly as `audio/words_final.json` has them;
- `kind`: one of the kinds below.

Options ending in `_at` are cue words inside the shot: that part lands when you say that word.
Files are paths inside the reel's `assets/` folder. Colours and fonts come from `brand/design.json`.

## Layouts (where the avatar goes)

Every shot has a `layout`. Leave it out and the kind's default is used.

| layout | What you see | Use it for |
|---|---|---|
| `talk` | Your avatar full screen. Text or a pop-up card floats in the top third. | The hook, opinions, turns ("but here's the thing"), the ending |
| `split` | The screen or graphic on top, your avatar under it, captions on the seam | Showing proof while you keep talking: Search Console, ChatGPT, Google |
| `pip` | The screen big, your face in a small round bubble bottom-left | A screen that needs more room, like a long answer |
| `full` | Only the screen, no face | Rarely: a recording that must fill the frame |

The avatar never stops: it is one continuous video that moves between layouts on each shot, like the jump cuts
of a creator talking to camera. Consecutive face shots alternate between a normal and a slightly closer framing.

Options for any shot:
- `layout="split"` to override the default.
- `punch_at="word"`: snap in closer on a word you stress (talk and split).
- `zoom_avatar=1.2`: framing for this shot only.
- `sticker=("Clicks: flat", "flat")`: a small maroon label pops on the box on that word.
- `captions=False`: hide captions while this shot is on (for a screen full of text).
- `sfx="pop"`: your own `sfx/pop.*` on the shot's first frame (no sound files ship with the kit).
- `hold=True`: silence the "held too long" warning when a long hold is on purpose.

In `shots.py` you can also set `FACE_Y` (where the face sits in the avatar video, 0 top to 1 bottom; default 0.32),
`AVATAR` (file name in assets/) and `CAPTIONS`.

## Talking
- **talk**: just you. `dict(at="here's the thing", kind="talk", punch_at="thing")`
- **words**: big words that rise as you say them; words in `gold` go on a maroon pill. Use your exact spoken words.
  `dict(at="nobody asks for that", kind="words", lines=[["NOBODY", "ASKS"], ["FOR", "THAT"]], gold={"NOBODY"}, size=120)`
  Default layout `talk` (white text over you). With `layout="split"` it sits on a cream card above you.
  With the coded 3D avatar, always use `layout="split"` (size 86-102) so the words never cover its head or eyes.
- **cta**: the ending. `dict(at="want me to check yours", kind="cta", layout="split", line="Free SEO, GEO & AEO audit", button="Link in bio", button_at="link", sub="or DM me AUDIT")`
  With the coded avatar use `layout="split"`: dark text on the cream card above the avatar, its hands open below.

## Proof on screen
- **screen**: your screenshot (`.png`/`.jpg`) or screen recording (`.mp4`) in a browser window.
  `dict(at="look at this", kind="screen", src="screens/gsc.png", label="search.google.com/search-console", mark=(820, 410, 360, 120), mark_at="impressions", zoom=1.6)`
  - `mark=(x, y, w, h)` in the screenshot's own pixels (read them off the image): one box, the rest dims.
  - `zoom=1.6` zooms on the mark (or on `focus=(x, y)`) on `zoom_at`, or right after the mark lands.
  - `scroll=600` starts 600 image pixels down. `mstart=3.0` starts a recording 3 s in.
  - Mockups from `tools/make_mockups.py` (educational reels only) go here too; they must not draw their own browser bar.
- **gsc**: a clean re-drawn Search Console Performance card with your real numbers and line chart.
  `dict(at="impressions going up", kind="gsc", clicks="312", impressions="48.3K", ctr="0.6%", position="9.4", on=("clicks", "impressions"), range="Last 3 months", dates=("Sep 21", "Dec 20"), series={"impressions": [8, 11, 14, 19, 26, 38], "clicks": [30, 29, 31, 28, 27, 27]}, draw_at="up", mark="clicks", mark_at="flat")`
  Only real numbers from your own Search Console. Give only the tiles you have. `series` is the line's shape
  (read the points off your chart or export); each line is scaled to its own height, as Search Console does.
  A real screenshot (`screen`) is always more convincing when you have one.
- **chat**: a ChatGPT-style chat. The prompt types in, the answer streams in, phrases in `highlight` get the maroon pill.
  `dict(at="so I asked ChatGPT", kind="chat", prompt="best dentist near me", answer="...the real answer...", highlight=["strong reviews"], answer_at="it", sources=["yelp.com", "healthgrades.com"])`
  Paste the real answer you got (shorten it with "..." if needed). A screenshot of the real chat also works (`screen`).
- **aio**: a Google search with an AI Overview. `dict(at="Google's AI says", kind="aio", query="do I need a lawyer for a minor accident", text="...", highlight=["..."], sources=[("Title", "site.com")], mark_source=0, mark_at="you")`
- **serp**: Google results. `dict(at="page one", kind="serp", query="emergency plumber near me", results=[("Title", "site.com", "snippet")], mark=1, mark_at="yours")`

## Explaining
- **list**: up to 4 points that come in on their words. Mark `"g"` = green check, `"x"` = red cross, `None` = number.
  `dict(at="three things", kind="list", title="What AI reads", items=[("Reviews", "g", "reviews"), ("Directories", "g", "directories")])`
- **versus**: two stacked cards; the second comes in on `right_at`, an optional red line strikes the first.
  `dict(at="most websites say", kind="versus", left=("What sites say", ["Book a call."]), right=("What clients ask", ["Do I even need this?"]), right_at="clients", strike_at="clients")`
- **stat**: one big number that counts up. Real numbers with a source only.
  `dict(at="forty percent more", kind="stat", value="40%", label="more AI visibility", source="Princeton GEO study", count_at="forty")`
- **pop**: a screenshot card pops over you (default `talk` layout), like the quick proof pop-ups creators use.
  `dict(at="a client sent me this", kind="pop", src="pops/review.png", cap="5 new reviews", pop_at="this")`

## Safe areas (Instagram covers parts of the frame)
- Top ~220 px: reel title and account. Bottom ~400 px: caption, name and audio line. Right ~130 px from about
  y 1100 to 1650: like, comment and share buttons. The layouts keep text out of these; keep your own text out too.
