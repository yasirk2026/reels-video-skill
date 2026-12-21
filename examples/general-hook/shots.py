# Example reel plan, general across niches. It shows every kind once so you can copy from it.
# The Search Console numbers below are EXAMPLES: replace them with your own real numbers before you render.
AVATAR = "avatar.mp4"
FACE_Y = 0.32
CAPTIONS = True

SHOTS = [
    # hook: face + the two big words, in the first second
    dict(at="Your business ranks on Google", kind="words", lines=[["RANKS", "ON"], ["GOOGLE..."]], gold={"GOOGLE..."}, size=130),
    dict(at="but ask ChatGPT", kind="talk", punch_at="ChatGPT"),
    dict(at="and you don't exist", kind="words", lines=[["YOU", "DON'T"], ["EXIST"]], gold={"EXIST"}, size=140),
    dict(at="You see, I checked this", kind="list", title="Same story for:",
         items=[("A dentist", None, "dentist"), ("A plumber", None, "plumber"), ("A law firm", None, "law")]),
    dict(at="Same story", kind="talk"),
    dict(at="Look at this Search Console", kind="gsc", clicks="312", impressions="48.3K", ctr="0.6%", position="9.4",
         on=("clicks", "impressions"), range="Last 3 months", dates=("Sep 21", "Dec 20"),
         series={"impressions": [8, 9, 11, 10, 14, 17, 19, 22, 26, 29, 33, 38],
                 "clicks": [30, 28, 31, 29, 27, 30, 28, 29, 27, 28, 26, 27]},
         draw_at="Impressions", mark="clicks", mark_at="flat", sticker=("Clicks: flat", "flat")),
    dict(at="People get the answer from AI", kind="talk"),
    dict(at="So I asked ChatGPT", kind="chat", prompt="best dentist near me",
         answer="Here are three well-reviewed clinics nearby: Bright Smile Dental, Lakeside Family Dentistry and Oak Street Dental Care. All three have strong reviews and clear pages about treatments and prices.",
         highlight=["strong reviews", "clear pages"], answer_at="It", sources=["google.com/maps", "yelp.com", "healthgrades.com"]),
    dict(at="Not one of them ranks", kind="words", lines=[["NOT", "ONE"], ["RANKS", "#1"]], gold={"#1"}, size=130),
    dict(at="Why? Because AI reads", kind="talk", punch_at="reads"),
    dict(at="Reviews. Directories.", kind="list",
         items=[("Reviews", "g", "Reviews"), ("Directories", "g", "Directories"), ("Real answers", "g", "answers")]),
    dict(at="Most websites just say", kind="versus", left=("What sites say", ["Book a call."]),
         right=("What clients ask", ["Do I even need this?"]), right_at="Clients", strike_at="Clients"),
    dict(at="Answer that question", kind="talk", punch_at="quoting"),
    dict(at="Want me to check yours", kind="cta", line="Free SEO + AI search audit", button="Link in bio", button_at="link"),
]
