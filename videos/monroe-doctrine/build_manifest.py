"""Build scenes/manifest.json for "The Monroe Doctrine: The Silent Wars", anchored to audio/timestamps.json words.
Usage: python videos/monroe-doctrine/build_manifest.py   (re-run after re-generating audio; anchors re-time automatically)"""
import json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VDIR = Path(__file__).resolve().parent
FPS = 30
words = json.load(open(VDIR / "timestamps.json"))["words"]
lipsync = json.load(open(VDIR / "lipsync.json"))
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
W = [norm(w["word"]) for w in words]

def at(phrase, nth=1, end=False):
    """Seconds where `phrase` (consecutive spoken words) starts (or ends). Fails loudly if not found."""
    p = [norm(x) for x in phrase.split()]
    hits = [i for i in range(len(W) - len(p) + 1) if W[i:i + len(p)] == p]
    assert len(hits) >= nth, f"anchor not found: {phrase!r} (hits={len(hits)})"
    i = hits[nth - 1]
    return words[i + len(p) - 1]["end"] if end else words[i]["start"]

F = lambda s: max(0, round(s * FPS))

POSES = {
    "rest": {"arm_left": 0, "forearm_left": 0, "arm_right": 0, "forearm_right": 0, "head": 0, "torso": 0},
    "explain": {"arm_left": 15, "forearm_left": -70, "arm_right": -15, "forearm_right": 70, "head": 0, "torso": 0},
    "point": {"arm_left": 0, "forearm_left": 0, "arm_right": -110, "forearm_right": -10, "head": -4, "torso": -2},
    "shrug": {"arm_left": 40, "forearm_left": -100, "arm_right": -40, "forearm_right": 100, "head": 6, "torso": 0},
    "fist": {"arm_left": 0, "forearm_left": 0, "arm_right": -150, "forearm_right": -20, "head": 0, "torso": -3},
    "worried": {"arm_left": 10, "forearm_left": -95, "arm_right": -10, "forearm_right": 95, "head": -6, "torso": 0},
    "lean": {"arm_left": 5, "forearm_left": -40, "arm_right": -5, "forearm_right": 40, "head": 5, "torso": 3},
}

def beat(t, pose=None, expr=None, **tr):
    b = {"frame": F(t)}
    if pose: b["pose"] = POSES[pose]
    if expr: b["expression"] = expr
    if tr: b["transform"] = tr
    return b

def char(cid, asset, x, t0=None, t1=None, scale=0.75, y=985, talking=False, beats=(), anim="slide_up"):
    c = {"id": cid, "asset": asset, "rig": {"transform": {"x": x, "y": y, "scale": scale}}, "talking": talking,
         "animation": anim, "beats": list(beats)}
    if t0 is not None: c["enter_frame"] = F(t0)
    if t1 is not None: c["exit_frame"] = F(t1)
    return c

def host(x=560, t0=None, t1=None, beats=()):
    return char("host", "host", x, t0, t1, talking=True, beats=beats)

def march(cid, x, y, t0, t1, dx=-160, scale=0.5):
    """Background soldier sliding in with a simple leg swing every 10 frames."""
    bs, f, i = [], F(t0) + 4, 0
    while f < F(t1) - 4:
        s = 1 if i % 2 else -1
        bs.append({"frame": f, "pose": {"leg_left": 14 * s, "leg_right": -14 * s, "arm_left": -8 * s, "arm_right": -8 * s},
                   "transform": {"x": x + dx * (f - F(t0)) / max(1, F(t1) - F(t0)), "y": y, "scale": scale}})
        f, i = f + 10, i + 1
    bs.append({"frame": F(t1), "pose": {"leg_left": 0, "leg_right": 0, "arm_left": 0, "arm_right": 0}})
    return char(cid, "silhouette_soldier", x, t0, None, scale=scale, y=y, beats=bs, anim="fade")

def prop(pid, asset, x, y, t0, t1=None, scale=1.0, anim="pop", text=None, rot=0):
    p = {"id": pid, "asset": asset, "transform": {"x": x, "y": y, "scale": scale, "rotation": rot},
         "enter_frame": F(t0), "animation": anim}
    if t1 is not None: p["exit_frame"] = F(t1)
    if text: p["text"] = text
    return p

def lower_third(pid, title, sub, t0, t1):
    return prop(pid, "lower_third", 480, 120, t0, t1, scale=0.85, anim="slide_up", text={"title": title, "subtitle": sub})

TEXT_POS = {"title": (960, 360), "subtitle": (960, 450), "date": (1640, 170), "caption": (1300, 300), "quote": (1180, 280)}
def text(s, t0, style="caption", t1=None, x=None, y=None, anim="pop"):
    dx, dy = TEXT_POS[style]
    t = {"text": s, "x": x if x is not None else dx, "y": y if y is not None else dy, "enter_frame": F(t0), "style": style, "animation": anim}
    if t1 is not None: t["exit_frame"] = F(t1)
    return t

def cam(x=0, y=0, zoom=1.0, easing="easeInOutCubic"):
    return {"x": x, "y": y, "zoom": zoom, "easing": easing}

END = lipsync["metadata"]["duration"] + 0.5  # half-second tail; final mux uses -shortest anyway
L = 0.25  # cut lead-in before the first word of a scene

# Scene boundaries: each starts just before its anchor sentence.
cuts = [
    ("s01_cold_open", 0.0, "war_room"),
    ("s02_monroe_warning", at("President James Monroe") - L, "war_room"),
    ("s03_no_navy", at("There was just one problem") - L, "war_room"),
    ("s04_france_mexico", at("Then in the") - L, "battlefield"),
    ("s05_roosevelt_corollary", at("The promise to keep") - L, "war_room"),
    ("s06_banana_wars", at("What followed") - L, "battlefield"),
    ("s07_smedley_butler", at("Major General Smedley") - L, "war_room"),
    ("s08_cold_war", at("In 1933") - L, "war_room"),
    ("s09_coups_and_cuba", at("In 1954") - L, "battlefield"),
    ("s10_chile_and_80s", at("In Chile") - L, "war_room"),
    ("s11_never_declared", at("None of these") - L, "battlefield"),
    ("s12_alive_and_well", at("In 2013") - L, "war_room"),
    ("s13_closing", at("Two centuries after") - L, "battlefield"),
]
bounds = {sid: (t0, cuts[i + 1][1] if i + 1 < len(cuts) else END, bg) for i, (sid, t0, bg) in enumerate(cuts)}

def scene(sid, camera, camera_end, characters=(), props=(), texts=()):
    t0, t1, bg = bounds[sid]
    return {"id": sid, "start_frame": F(t0), "end_frame": F(t1), "background": bg, "camera": camera,
            "camera_end": camera_end, "characters": list(characters), "props": list(props), "text": list(texts)}

S = []
S.append(scene("s01_cold_open", cam(0, 0, 1.0), cam(60, -20, 1.12),
    [host(560, at("In 1823"), beats=[beat(at("In 1823") + .4, "explain"), beat(at("bold promise"), "lean"),
          beat(at("Americas", 1) - .3, "point", "angry")])],
    [],
    [text("THE MONROE DOCTRINE", 0.0, "title", t1=at("In 1823") - .2),
     text("THE SILENT WARS", at("The Silent Wars"), "subtitle", t1=at("In 1823") - .2),
     text("1823", at("In 1823"), "date", anim="slam"),
     text("STAY OUT OF THE AMERICAS", at("Americas", 1) - .3, "quote", anim="slam")]))

S.append(scene("s02_monroe_warning", cam(-40, 0, 1.0), cam(40, 0, 1.06),
    [host(520, beats=[beat(at("President James Monroe"), "rest", "neutral"), beat(at("Europe was not"), "point"),
          beat(at("In return"), "explain"), beat(at("Europe's wars") - .1, "shrug")])],
    [lower_third("lt_monroe", "PRESIDENT JAMES MONROE", "Message to Congress · December 2, 1823",
                 at("President James Monroe"), at("Europe was not") + .3),
     prop("map", "campaign_map", 1290, 470, at("Europe was not"), scale=0.62, anim="wipe",
          text={"city_1": "WASHINGTON", "city_2": "LONDON", "city_3": "PARIS"})],
    [text("NO NEW COLONIES", at("plant new colonies"), "caption", x=1290, y=170, anim="slam"),
     text("U.S. STAYS OUT OF EUROPE", at("In return"), "caption", x=1290, y=790)]))

S.append(scene("s03_no_navy", cam(0, 0, 1.08), cam(-30, 0, 1.0),
    [host(520, beats=[beat(at("one problem"), "worried", "worried"), beat(at("almost no navy"), "shrug"), beat(at("back it up"), "explain", "neutral"),
          beat(at("British Royal Navy"), "point", "neutral"), beat(at("trade of Latin"), "explain")])],
    [prop("navy_chart", "bar_chart", 1300, 470, at("almost no navy"), scale=0.9, anim="slide_up",
          text={"chart_title": "NAVAL POWER, 1820s", "value_host": "WEAK", "value_rival": "DOMINANT",
                "label_host": "U.S.", "label_rival": "BRITAIN"})],
    [text("ONE PROBLEM", at("one problem") - .2, "caption", x=1300, y=150, anim="slam", t1=at("almost no navy")),
     text("BRITAIN WANTED THE TRADE", at("trade of Latin"), "caption", x=1300, y=150)]))

S.append(scene("s04_france_mexico", cam(-80, 0, 1.0), cam(80, -10, 1.1),
    [host(480, beats=[beat(at("Then in the"), "explain", "neutral"), beat(at("civil war"), "worried", "worried"),
          beat(at("France installed"), "point", "angry"), beat(at("Washington sent"), "fist", "angry"),
          beat(at("By 1867"), "rest", "neutral"), beat(at("executed"), "worried", "shocked")]),
     char("rival", "rival", 1420, at("France installed"), at("executed", end=True) + .3,
          beats=[beat(at("emperor in Mexico"), "explain"), beat(at("pressed Paris"), "worried", "worried"),
                 beat(at("the French were gone"), "shrug", "shocked")]),
     march("troop_1", 1880, 940, at("sent troops"), at("By 1867")),
     march("troop_2", 2040, 950, at("sent troops") + .3, at("By 1867"))],
    [lower_third("lt_max", "EMPEROR MAXIMILIAN", "Installed in Mexico by France, 1864", at("emperor in Mexico"), at("When the war")),
     prop("flag_fr", "flag_rival", 1760, 700, at("France installed"), at("the French were gone"), scale=0.7, anim="slide_up"),
     prop("push_arrow", "arrow", 1250, 560, at("pressed Paris"), at("By 1867"), anim="wipe", rot=180)],
    [text("1860s", at("Then in the") + .3, "date", t1=at("By 1867") - .1, anim="slam"),
     text("1867", at("By 1867"), "date", anim="slam"),
     text("THE FRENCH LEAVE MEXICO", at("the French were gone"), "caption", x=960, y=300)]))

S.append(scene("s05_roosevelt_corollary", cam(0, 0, 1.0), cam(0, -30, 1.15),
    [host(560, beats=[beat(at("The promise to keep"), "explain", "neutral"), beat(at("step in"), "shrug"),
          beat(at("In 1904"), "rest"), beat(at("If a nation"), "point", "angry"), beat(at("pay its debts"), "shrug", "worried"),
          beat(at("international police"), "fist", "angry")])],
    [lower_third("lt_tr", "THEODORE ROOSEVELT", "The Roosevelt Corollary, 1904", at("President Theodore"), at("If a nation")),
     prop("police_stamp", "stamp_classified", 1300, 520, at("international police"), scale=0.9, anim="slam",
          text={"label": "POLICE POWER"}, rot=0)],
    [text("KEEP EUROPE OUT", at("The promise to keep"), "caption", x=1300, y=360, t1=at("step in") - .3),
     text("STEP IN", at("step in"), "title", x=1300, y=480, t1=at("In 1904"), anim="slam"),
     text("1904", at("In 1904"), "date", anim="slam"),
     text("CAN'T KEEP ORDER? CAN'T PAY DEBTS?", at("If a nation"), "caption", x=1300, y=300)]))

S.append(scene("s06_banana_wars", cam(80, 0, 1.12), cam(-80, 0, 1.0),
    [host(480, beats=[beat(at("What followed"), "explain", "neutral"), beat(at("rarely declared"), "worried", "worried"),
          beat(at("American Marines"), "point", "neutral"), beat(at("they held Haiti"), "explain"),
          beat(at("Dominican Republic"), "point")]),
     march("m1", 1900, 940, at("American Marines"), at("For about")),
     march("m2", 2060, 950, at("American Marines") + .3, at("For about")),
     march("m3", 2220, 945, at("American Marines") + .6, at("For about"))],
    [prop("tank1", "tank", 1520, 880, at("they held Haiti"), scale=0.6, anim="slide_up")],
    [text("THE BANANA WARS", at("banana wars"), "title", x=1200, y=330, t1=at("American Marines"), anim="slam"),
     text("QUIET · UNDECLARED · FORGOTTEN", at("quiet conflicts"), "subtitle", x=1200, y=420, t1=at("American Marines")),
     text("NICARAGUA  1912–1933", at("Nicaragua", 1), "caption", x=1280, y=200),
     text("HAITI  1915–1934", at("they held Haiti"), "caption", x=1280, y=280),
     text("DOMINICAN REPUBLIC  1916–1924", at("Dominican Republic"), "caption", x=1280, y=360)]))

S.append(scene("s07_smedley_butler", cam(0, 0, 1.0), cam(40, -40, 1.18),
    [host(560, beats=[beat(at("Major General Smedley"), "rest", "neutral"), beat(at("most decorated"), "explain"),
          beat(at("later admitted"), "lean", "worried"), beat(at("gangster for capitalism") - .2, "shrug", "shocked")])],
    [lower_third("lt_butler", "MAJ. GEN. SMEDLEY BUTLER", "U.S. Marine Corps · two Medals of Honor",
                 at("Major General Smedley"), at("later admitted"))],
    [text("“A GANGSTER FOR CAPITALISM”", at("gangster for capitalism") - .2, "quote", x=1260, y=420, anim="slam")]))

S.append(scene("s08_cold_war", cam(0, 0, 1.0), cam(0, 0, 1.1),
    [host(520, beats=[beat(at("In 1933"), "explain", "neutral"), beat(at("Marines came home"), "shrug"),
          beat(at("silent wars did not end"), "worried", "worried"), beat(at("They changed shape"), "point", "angry"),
          beat(at("It was communism"), "fist", "angry"), beat(at("spies money"), "explain", "neutral")]),
     char("rival", "rival", 1420, at("The enemy was no longer"), None,
          beats=[beat(at("It was communism"), "explain", "angry"), beat(at("proxy armies"), "point")])],
    [],
    [text("1933", at("In 1933"), "date", t1=at("They changed shape"), anim="slam"),
     text("GOOD NEIGHBOR POLICY", at("good neighbor"), "caption", x=1300, y=300, t1=at("They changed shape")),
     text("THE COLD WAR", at("Cold War"), "title", x=1000, y=300, t1=at("It was communism"), anim="slam"),
     text("SPIES", at("spies"), "caption", x=960, y=200, anim="slam"),
     text("MONEY", at("money"), "caption", x=960, y=270, anim="slam"),
     text("PROXY ARMIES", at("proxy armies"), "caption", x=960, y=340, anim="slam")]))

S.append(scene("s09_coups_and_cuba", cam(-60, 0, 1.0), cam(60, -20, 1.12),
    [host(480, beats=[beat(at("In 1954"), "explain", "neutral"), beat(at("overthrew"), "point", "angry"),
          beat(at("In 1961"), "explain", "neutral"), beat(at("Bay of Pigs"), "point"),
          beat(at("defeated within"), "shrug", "shocked"), beat(at("Soviet missiles"), "worried", "shocked"),
          beat(at("nuclear war"), "worried", "worried")])],
    [prop("cia_stamp", "stamp_classified", 1320, 520, at("CIA", 1), at("In 1961"), scale=0.9, anim="slam"),
     prop("bay_arrow", "arrow", 1300, 600, at("landed at"), at("A year later"), anim="wipe"),
     prop("tank_bop", "tank", 1600, 860, at("Bay of Pigs"), at("A year later"), scale=0.6, anim="slide_up"),
     prop("boom", "explosion", 1560, 640, at("defeated within"), at("A year later"), scale=0.8, anim="pop"),
     prop("missile_stamp", "stamp_classified", 1320, 520, at("Soviet missiles"), scale=0.9, anim="slam",
          text={"label": "MISSILES"})],
    [text("1954", at("In 1954"), "date", t1=at("In 1961"), anim="slam"),
     text("GUATEMALA · ÁRBENZ OVERTHROWN", at("Guatemala's"), "caption", x=1300, y=280, t1=at("In 1961")),
     text("1961", at("In 1961"), "date", t1=at("A year later"), anim="slam"),
     text("BAY OF PIGS", at("Bay of Pigs"), "caption", x=1300, y=280, t1=at("A year later")),
     text("1962", at("A year later"), "date", anim="slam"),
     text("CUBAN MISSILE CRISIS", at("Soviet missiles"), "caption", x=1300, y=280)]))

S.append(scene("s10_chile_and_80s", cam(40, 0, 1.0), cam(-40, -20, 1.1),
    [host(520, beats=[beat(at("In Chile"), "explain", "neutral"), beat(at("undermine"), "point", "angry"),
          beat(at("military coup"), "worried", "shocked"), beat(at("In the 1980s"), "explain", "neutral"),
          beat(at("contra rebels"), "point"), beat(at("invaded the island"), "fist", "angry"),
          beat(at("capture its leader"), "point", "angry")]),
     char("rival", "rival", 1420, at("military coup"), at("In the 1980s") + .5,
          beats=[beat(at("General Augusto"), "fist", "angry")])],
    [lower_third("lt_chile", "CHILE, 1973", "Allende's elected government overthrown", at("In Chile"), at("General Augusto")),
     prop("chile_stamp", "stamp_classified", 1320, 520, at("undermine"), at("military coup"), scale=0.9, anim="slam"),
     lower_third("lt_pinochet", "GEN. AUGUSTO PINOCHET", "Seizes power, September 1973", at("General Augusto"), at("In the 1980s")),
     prop("map80", "campaign_map", 1290, 480, at("In the 1980s"), scale=0.62, anim="wipe",
          text={"city_1": "NICARAGUA", "city_2": "GRENADA", "city_3": "PANAMA"})],
    [text("1973", at("military coup"), "date", t1=at("In the 1980s"), anim="slam"),
     text("1980s", at("In the 1980s"), "date", anim="slam"),
     text("CONTRA REBELS FUNDED", at("contra rebels"), "caption", x=1290, y=800, t1=at("invaded the island")),
     text("GRENADA INVADED · 1983", at("invaded the island"), "caption", x=1290, y=800, t1=at("in 1989")),
     text("PANAMA · 1989", at("in 1989"), "caption", x=1290, y=800)]))

S.append(scene("s11_never_declared", cam(0, 0, 1.15), cam(0, 0, 1.0),
    [host(560, beats=[beat(at("None of these"), "shrug", "worried"), beat(at("formal declaration"), "explain", "neutral"),
          beat(at("entire hemisphere"), "point", "neutral")]),
     march("s1", 1700, 930, at("None of these"), at("formal declaration"), dx=-120, scale=0.45),
     march("s2", 1860, 940, at("None of these") + .3, at("formal declaration"), dx=-120, scale=0.45)],
    [prop("map_end", "campaign_map", 1290, 470, at("they shaped"), scale=0.62, anim="wipe",
          text={"city_1": "WASHINGTON", "city_2": "HAVANA", "city_3": "MANAGUA"})],
    [text("NO DECLARATION OF WAR", at("formal declaration"), "title", x=1100, y=200, anim="slam", t1=at("they shaped"))]))

S.append(scene("s12_alive_and_well", cam(-30, 0, 1.0), cam(30, -20, 1.1),
    [host(520, beats=[beat(at("In 2013"), "explain", "neutral"), beat(at("was over"), "shrug"),
          beat(at("Just six years"), "worried", "shocked"), beat(at("alive and well"), "point", "angry")])],
    [lower_third("lt_kerry", "JOHN KERRY", "U.S. Secretary of State, 2013", at("Secretary of State"), at("Just six years")),
     lower_third("lt_bolton", "WHITE HOUSE, 2019", "National Security Adviser", at("national security"), None),
     prop("over_stamp", "stamp_classified", 1320, 560, at("was over"), at("Just six years"), scale=0.8, anim="slam",
          text={"label": "IT'S OVER"}, rot=0)],
    [text("2013", at("In 2013"), "date", t1=at("Just six years"), anim="slam"),
     text("“THE ERA OF THE MONROE DOCTRINE IS OVER”", at("announced that"), "quote", x=1240, y=330, t1=at("Just six years")),
     text("2019", at("Just six years"), "date", anim="slam"),
     text("“ALIVE AND WELL”", at("alive and well"), "quote", x=1260, y=420, anim="slam")]))

S.append(scene("s13_closing", cam(40, -20, 1.12), cam(0, 0, 1.0),
    [host(520, beats=[beat(at("Two centuries"), "explain", "neutral"), beat(at("drew a line"), "point"),
          beat(at("never truly"), "worried", "worried"), beat(at("The Monroe Doctrine was never"), "rest", "neutral"),
          beat(at("opening move"), "fist", "angry"), beat(at("control of the"), "explain", "neutral")])],
    [prop("map_close", "campaign_map", 1290, 470, at("drew a line"), at("The Monroe Doctrine was never"), scale=0.62, anim="wipe",
          text={"city_1": "", "city_2": "", "city_3": ""}),
     prop("flag_end", "flag_host", 180, 700, at("opening move"), scale=0.8, anim="slide_up")],
    [text("THE MONROE DOCTRINE", at("The Monroe Doctrine was never"), "title", x=1000, y=300, anim="slam"),
     text("THE SILENT WARS", at("silent struggle"), "subtitle", x=1000, y=400)]))

# Fill any >4 s stretch without a new event with a host gesture (pacing rule), alternating poses.
for sc in S:
    host_c = next(c for c in sc["characters"] if c["id"] == "host")
    ev = sorted({sc["start_frame"], sc["end_frame"]} | {b["frame"] for c in sc["characters"] for b in c["beats"]}
                | {x["enter_frame"] for x in sc["props"] + sc["text"]})
    for k, (a0, a1) in enumerate(zip(ev, ev[1:])):
        if a1 - a0 > 4 * FPS:
            host_c["beats"].append({"frame": (a0 + a1) // 2, "pose": POSES["lean" if k % 2 else "explain"]})
    host_c["beats"].sort(key=lambda b: b["frame"])

manifest = {"title": "The Monroe Doctrine: The Silent Wars", "fps": FPS, "width": 1920, "height": 1080,
            "lipsync": "videos/monroe-doctrine/lipsync.json", "scenes": S}
out = VDIR / "manifest.json"
out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

# Self-check: pacing rule (a visual change every <=4 s) across the whole timeline.
events = sorted({s["start_frame"] for s in S}
                | {b["frame"] for s in S for c in s["characters"] for b in c["beats"]}
                | {x["enter_frame"] for s in S for x in s["props"] + s["text"]}
                | {c["enter_frame"] for s in S for c in s["characters"] if "enter_frame" in c})
gaps = [(a / FPS, (b - a) / FPS) for a, b in zip(events, events[1:] + [S[-1]["end_frame"]]) if b - a > 4 * FPS]
print(f"scenes={len(S)} frames={S[-1]['end_frame']} events={len(events)} gaps>4s={[(round(t,1), round(g,1)) for t,g in gaps]}")
