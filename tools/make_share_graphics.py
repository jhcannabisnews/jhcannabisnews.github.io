"""Generate the shareable 1600x900 PNG graphics in ../graphics/.

Run:   py -3 tools/make_share_graphics.py            (uses today's date for "as of")
       py -3 tools/make_share_graphics.py --asof "Dec 15, 2026"

Facts come only from the site's pages and the verified episode fact checks
(ep47 Dec 11 hemp rule, ep48 Congress math, ep49 Texas Senate and polls).
To update a number, edit the FACTS block below and re-run. Needs Pillow.
Style: black background, white text, red accents. No yellow, no leaf imagery.
"""
import argparse
import datetime
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
BLACK, WHITE, RED = (0, 0, 0), (255, 255, 255), (226, 54, 54)
GREY, DGREY, PANEL = (160, 165, 170), (70, 72, 78), (24, 24, 28)
FONTS = r"C:\Windows\Fonts"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "graphics")
FOOTER = "Source: J&H Cannabis News | jhcannabisnews.com"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


BLK = lambda s: font("ariblk.ttf", s)
IMP = lambda s: font("impact.ttf", s)
REG = lambda s: font("arial.ttf", s)
BOLD = lambda s: font("arialbd.ttf", s)

# ----------------------------- FACTS (edit here) -----------------------------
FACTS = {
    # ep47 fact_check (Dec 11 rule), site explainer federal-hemp-ban-explained.html
    "dec11_date": "Dec 11, 2026",
    "hemp_mg": "0.4 mg",
    # ep49 fact_check: Republicans hold 19 of 31, 16 = simple majority
    "senate_total": 31, "senate_gop": 19, "senate_majority": 16,
    # ep48 fact_check: Senate 56 incl. 2 independents; cloture 60
    "fed_senate": 56, "fed_cloture": 60,
    # ep49 fact_check: Texas Politics Project, June 2025
    "poll_oppose": 53, "poll_support": 31,
}
# ------------------------------------------------------------------------------


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, xy, text, f, fill, maxw, gap=10):
    x, y = xy
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill)
        y += int(f.size * 1.2) + gap
    return y


def canvas(title, subtitle, asof):
    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=RED)
    d.text((70, 48), "J&H CANNABIS NEWS", font=BLK(26), fill=RED)
    tf = BLK(62)
    for sz in range(62, 47, -2):  # shrink to keep the title on one line if possible
        tf = BLK(sz)
        if d.textlength(title, font=tf) <= W - 140:
            break
    y = para(d, (70, 92), title, tf, WHITE, W - 140, gap=0)
    if subtitle:
        para(d, (70, y + 8), subtitle, REG(28), GREY, W - 140, gap=2)
    d.line([70, H - 80, W - 70, H - 80], fill=DGREY, width=2)
    d.text((70, H - 62), FOOTER, font=BOLD(26), fill=WHITE)
    s = f"as of {asof}"
    d.text((W - 70 - d.textlength(s, font=REG(26)), H - 62), s, font=REG(26), fill=GREY)
    return im, d


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    im.save(p, optimize=True)
    print("wrote", os.path.normpath(p))


def panel(d, box, accent=RED):
    d.rounded_rectangle(box, radius=16, fill=PANEL)
    d.rectangle([box[0], box[1] + 12, box[0] + 8, box[3] - 12], fill=accent)


# ------------------------------- graphics -------------------------------------
def g_dec11(asof):
    im, d = canvas("What changes on Dec 11", "Federal definition of hemp, as passed in the 2025 spending law and delayed by the September 2026 stopgap", asof)
    d.text((70, 275), FACTS["hemp_mg"], font=IMP(230), fill=RED)
    d.text((70, 520), "total THC per container", font=BLK(40), fill=WHITE)
    d.text((70, 575), "for finished hemp-derived products", font=REG(28), fill=GREY)
    x = 700
    rows = [
        ("Over the cap = not hemp", "Finished hemp-derived cannabinoid products over 0.4 mg total THC (and similar cannabinoids) per container stop counting as hemp under federal law."),
        ("THCA now counts", "Hemp is measured by total THC, which includes THCA."),
        ("Not hit by the per-container cap", "Industrial hemp (fiber, grain, seed oil) and CBD isolate."),
    ]
    y = 275
    for head, body in rows:
        box = (x, y, W - 70, y + 170 if len(body) > 90 else y + 120)
        panel(d, box)
        d.text((x + 34, y + 16), head, font=BLK(30), fill=WHITE)
        para(d, (x + 34, y + 62), body, REG(24), GREY, W - 70 - x - 60, gap=4)
        y = box[3] + 18
    d.text((70, 640), f"Effective {FACTS['dec11_date']}", font=BLK(34), fill=WHITE)
    para(d, (70, 690), "Cannabinoids made outside the plant, like THC-O, lost hemp status Nov 12.", REG(24), GREY, 580, gap=2)
    return im


def g_senate(asof):
    n, gop, maj = FACTS["senate_total"], FACTS["senate_gop"], FACTS["senate_majority"]
    im, d = canvas(f"Texas Senate math: {gop} of {n}, {maj} to change the rules",
                   "The Lieutenant Governor's power comes mostly from Senate rules, and the rules are set at the start of each session. The 2027 session opens Jan 12.", asof)
    cols, size, gapx = 11, 80, 14
    x0, y0 = 70, 330
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = x0 + c * (size + gapx), y0 + r * (size + gapx)
        is_gop = i < gop
        d.rounded_rectangle([x, y, x + size, y + size], radius=10, fill=RED if is_gop else DGREY)
        t = str(i + 1)
        f = BLK(28)
        d.text((x + (size - d.textlength(t, font=f)) / 2, y + 24), t, font=f, fill=WHITE)
        if i + 1 == maj:
            d.rounded_rectangle([x - 5, y - 5, x + size + 5, y + size + 5], radius=13, outline=WHITE, width=4)
    tx = 70 + cols * (size + gapx) + 40
    d.text((tx, 330), f"{gop}", font=IMP(150), fill=RED)
    d.text((tx + 150, 372), "seats held by\nRepublicans", font=BOLD(30), fill=WHITE, spacing=4)
    d.text((tx, 500), f"{n - gop} other seats (grey)", font=BOLD(30), fill=GREY)
    para(d, (tx, 560), f"{maj} of {n} senators is a simple majority, enough to change Senate rules (white outline).", REG(28), WHITE, W - tx - 70, gap=6)
    para(d, (tx, 680), "We found no Republican senator publicly committed to a rules change. Patrick says the Senate should do it.", REG(24), GREY, W - tx - 70, gap=4)
    return im


def g_bills(asof):
    im, d = canvas("Texas 2027 legalization bills", "Three adult-use bills filed Nov 9, 2026 for the session that opens Jan 12, 2027. Filed is not law.", asof)
    cards = [
        ("HB 362", "Rep. Bucy (D)", ["Texas House", "Adults 21 and up", "Up to 2 oz", "Licensed businesses", "Tax revenue: half to schools,", "a quarter to veterans"]),
        ("HB 369", "Rep. Moody (D)", ["Texas House", "Adults 21 and up", "Up to 2 oz", "Licensed businesses", "Tax revenue: half to schools,", "a quarter to veterans"]),
        ("SB 237", "Sen. Alvarado (D)", ["Texas Senate", "Up to 2.5 oz", "Counties may opt out", "Relies on license fees,", "no new excise taxes"]),
    ]
    cw, gap = 456, 43
    for i, (num, who, lines) in enumerate(cards):
        x = 70 + i * (cw + gap)
        panel(d, (x, 320, x + cw, 780))
        d.text((x + 34, 340), num, font=IMP(86), fill=RED)
        d.text((x + 34, 440), who, font=BOLD(28), fill=WHITE)
        y = 495
        for ln in lines:
            d.text((x + 34, y), ln, font=REG(26), fill=GREY)
            y += 40
    return im


def g_fed60(asof):
    s, c = FACTS["fed_senate"], FACTS["fed_cloture"]
    im, d = canvas("Senate math for federal legalization: 60 votes",
                   "Debate on a bill is ended by a 60-vote cloture vote. Final passage then needs a simple majority.", asof)
    x0, y0, bw, bh = 70, 330, 1460, 90
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=DGREY)
    d.rectangle([x0, y0, x0 + bw * s / 100, y0 + bh], fill=RED)
    lx = x0 + bw * c / 100
    d.line([lx, y0 - 30, lx, y0 + bh + 30], fill=WHITE, width=6)
    d.text((x0 + 14, y0 + 20), f"{s} seats (incl. 2 independents)", font=BLK(40), fill=WHITE)
    t = f"{c} needed"
    d.text((lx - d.textlength(t, font=BLK(32)) / 2, y0 - 76), t, font=BLK(32), fill=WHITE)
    d.text((x0, y0 + bh + 40), "0", font=REG(24), fill=GREY)
    d.text((x0 + bw - 40, y0 + bh + 40), "100", font=REG(24), fill=GREY)
    d.text((70, 560), f"{c - s} more", font=IMP(120), fill=RED)
    d.text((70, 700), "votes needed: at least 4 Republicans if all 56 vote yes", font=BOLD(30), fill=WHITE)
    para(d, (760, 560), "The House passed federal legalization (the MORE Act) in 2020 and 2022. The Senate never did. The SAFE Banking bill passed the House seven times and never passed the Senate.", REG(26), GREY, 760, gap=6)
    return im


def g_poll(asof):
    o, s = FACTS["poll_oppose"], FACTS["poll_support"]
    im, d = canvas("Texas voters on the THC ban", "Texas Politics Project poll, June 2025, on the bill to ban hemp-derived cannabis products (SB 3)", asof)
    x0, y0, bw, bh = 70, 360, 1460, 140
    tot = o + s
    ow = bw * o / tot
    d.rectangle([x0, y0, x0 + ow, y0 + bh], fill=RED)
    d.rectangle([x0 + ow, y0, x0 + bw, y0 + bh], fill=DGREY)
    d.text((x0 + 30, y0 + 8), f"{o}%", font=IMP(120), fill=WHITE)
    d.text((x0 + ow + 30, y0 + 8), f"{s}%", font=IMP(120), fill=WHITE)
    d.text((x0 + 30, y0 + bh + 20), "opposed the ban", font=BLK(38), fill=WHITE)
    d.text((x0 + ow + 30, y0 + bh + 20), "supported it", font=BLK(38), fill=GREY)
    para(d, (70, 640), "Republicans were split: 46% supported the ban and 39% opposed it.", REG(32), WHITE, 1400)
    para(d, (70, 700), "Bar shows opposed vs. supported only; other answers are not drawn.", REG(24), GREY, 1400)
    return im


def g_dates(asof):
    im, d = canvas("Key dates", "Three dates that shape cannabis and hemp policy this winter", asof)
    items = [
        ("DEC 11", "2026", "Federal hemp definition changes", "0.4 mg total THC per container cap for finished hemp-derived cannabinoid products"),
        ("JAN 12", "2027", "Texas Legislature opens", "The Senate sets its rules at the start of the session"),
        ("JAN 19", "2027", "New Texas governor takes office", "Gina Hinojosa takes office as Governor at noon"),
    ]
    cw, gap = 456, 43
    for i, (day, yr, head, body) in enumerate(items):
        x = 70 + i * (cw + gap)
        panel(d, (x, 300, x + cw, 780))
        d.text((x + 34, 322), day, font=IMP(110), fill=RED)
        d.text((x + 34, 448), yr, font=BLK(36), fill=WHITE)
        y = para(d, (x + 34, 520), head, BLK(30), WHITE, cw - 68, gap=4)
        para(d, (x + 34, y + 12), body, REG(25), GREY, cw - 68, gap=4)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asof", help='date text for the "as of" line, e.g. "Dec 15, 2026"')
    a = ap.parse_args()
    t = datetime.date.today()
    asof = a.asof or f"{t.strftime('%b')} {t.day}, {t.year}"
    for name, fn in [
        ("what-changes-dec-11.png", g_dec11),
        ("texas-senate-math.png", g_senate),
        ("texas-2027-legalization-bills.png", g_bills),
        ("federal-legalization-60-votes.png", g_fed60),
        ("texas-voters-thc-ban-poll.png", g_poll),
        ("key-dates.png", g_dates),
    ]:
        save(fn(asof), name)


if __name__ == "__main__":
    main()
