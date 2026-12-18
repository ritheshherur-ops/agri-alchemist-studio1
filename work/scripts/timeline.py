"""Edit decision list, source->output time mapping, punch-in plan, caption lines."""
FPS = 30
def fr(t): return round(t * FPS) / FPS

# keep ranges in SOURCE seconds (each cut sits in a measured silence), snapped to frames
EDL = [(0.00, 3.44), (5.76, 9.53), (9.73, 11.86), (11.98, 13.86), (14.04, 16.36), (16.46, 19.52),
       (19.72, 25.84), (26.20, 67.56), (70.06, 75.70)]
EDL = [(fr(a), fr(b)) for a, b in EDL]
OUT_STARTS = []
_acc = 0.0
for a, b in EDL:
    OUT_STARTS.append(_acc); _acc += b - a
CUT_TOTAL = round(_acc, 4)          # length of the cut footage
END_HOLD = 1.70                     # brand signature over the frozen last frame
TOTAL = round(CUT_TOTAL + END_HOLD, 4)
LAST_SRC = EDL[-1][1] - 1 / FPS

def o(src):
    """Source time -> output time. A time inside a removed gap maps to the start of the next kept range."""
    for (a, b), s0 in zip(EDL, OUT_STARTS):
        if src < a: return s0
        if src <= b: return s0 + (src - a)
    return CUT_TOTAL

def src_of(out):
    for (a, b), s0 in zip(EDL, OUT_STARTS):
        if out < s0 + (b - a) - 1e-9: return a + (out - s0)
    return LAST_SRC

# punch-in plan, OUTPUT seconds: (start, end, zoom_from, zoom_to). Fixed point keeps the face in place.
FX, FY = 0.5, 0.60
def _zp():
    Z = [
        (0.0, o(3.44), 1.08, 1.14),                 # hook: subtle push
        (o(5.76), o(9.53), 1.00, 1.00),             # P3 wide
        (o(9.53), o(11.98), 1.00, 1.00),            # (under paper)
        (o(11.98), o(14.04), 1.12, 1.12),           # P5 definition
        (o(14.04), o(16.46), 1.00, 1.00),           # P6a
        (o(16.46), o(19.72), 1.12, 1.12),           # P6b "touch"
        (o(19.72), o(22.05), 1.12, 1.12),           # (under paper)
        (o(22.05), o(26.20), 1.10, 1.10),           # P8 mechanosensing
        (o(26.20), o(27.94), 1.00, 1.00),           # P9
        (o(27.94), o(30.98), 1.00, 1.00),           # (under paper)
        (o(30.98), o(35.12), 1.00, 1.00),           # P11
        (o(35.12), o(39.76), 1.10, 1.10),           # P12 spiral
        (o(39.76), o(41.80), 1.20, 1.20),           # P13 differential growth
        (o(41.80), o(51.10), 1.00, 1.00),           # (under paper) / P17
        (o(51.10), o(54.22), 1.00, 1.00),           # P17 cling
        (o(54.22), o(57.17), 1.00, 1.10),           # P18 anticipation push
        (o(57.17), o(58.12), 1.20, 1.20),           # "thigmotropism" punch
        (o(58.12), o(63.52), 1.04, 1.10),           # P19-20 definition, slow push
        (o(63.52), o(70.06), 1.00, 1.00),           # (under paper)
        (o(70.06), o(73.50), 1.10, 1.10),           # P24
        (o(73.50), CUT_TOTAL, 1.00, 1.00),          # P25 CTA
        (CUT_TOTAL, TOTAL, 1.00, 1.05),             # end hold push
    ]
    return Z
ZOOM = _zp()
def zoom_at(t):
    for a, b, z0, z1 in ZOOM:
        if a - 1e-6 <= t < b:
            u = (t - a) / max(b - a, 1e-6); u = u * u * (3 - 2 * u)
            return z0 + (z1 - z0) * u
    return 1.0

# caption lines (SOURCE times), Hinglish in Roman script, cleaned by hand from both transcripts
CAPS = [
 (0.00, 0.74, "Kabhi socha hai,"), (0.74, 1.46, "climbers ko kaise"), (1.46, 2.26, "maloom padta hai"),
 (2.26, 2.68, "ki kahaan par"), (2.68, 3.40, "grab karna hai?"),
 (5.82, 6.30, "Dekhiye,"), (6.56, 7.66, "climbers of course"), (7.66, 8.10, "follow karte hain"),
 (8.10, 9.14, "circumnutation process."), (9.28, 9.50, "Yaani,"), (9.80, 11.16, "plant ek circular motion"),
 (11.16, 11.76, "mein grow hote hain,"), (12.04, 13.06, "toh isse hum kehte hain"), (13.06, 13.80, "circumnutation."),
 (14.10, 14.68, "Toh plant jab"), (14.68, 15.74, "circular motion mein"), (15.74, 16.30, "grow hote hain,"),
 (16.50, 17.18, "toh plant ka"), (17.18, 18.12, "koi na koi part"), (18.12, 18.88, "ek object se"),
 (18.88, 19.46, "touch hota hai."), (19.78, 21.04, "Toh isse activate hote hain"), (21.04, 21.96, "calcium signals."),
 (22.10, 23.08, "Toh plant next phase"), (23.08, 23.72, "mein enter hota hai,"), (23.76, 24.22, "usse hum kehte hain"),
 (24.22, 25.30, "mechanosensing."), (25.58, 25.80, "Yaani,"), (26.26, 27.18, "plant ek object ko"),
 (27.18, 27.94, "sense karta hai,"), (27.94, 28.90, "toh uske baad"), (28.90, 30.12, "uske calcium channels"),
 (30.12, 30.98, "on ho jaate hain."), (30.98, 31.92, "Toh plant kya karta hai,"), (31.98, 32.88, "uske tendrils ko"),
 (32.88, 34.20, "wo object ki taraf"), (34.20, 35.06, "turn kar deta hai."), (35.18, 36.40, "Jab tendrils object ko"),
 (36.40, 37.14, "touch karte hain,"), (37.22, 37.84, "wo tendrils ko"), (37.84, 38.62, "object ki taraf"),
 (38.62, 39.66, "spiral hona padta hai."), (39.82, 40.82, "Toh yahaan par aata hai"), (40.82, 41.72, "differential growth."),
 (41.86, 42.62, "Yaani, tendril ki"), (42.62, 43.40, "ek taraf ke cells"), (43.40, 44.46, "bahut kam"),
 (44.46, 45.28, "elongate hote hain,"), (45.30, 45.86, "aur tendril ki"), (45.86, 46.78, "doosri taraf ki growth"),
 (46.78, 47.48, "bahut zyada"), (47.48, 48.42, "elongate hoti hai."), (48.46, 49.36, "Toh isse kya hota hai,"),
 (49.46, 50.48, "tendril ek curve"), (50.48, 51.06, "le leti hai,"), (51.16, 52.56, "yaani circular motion mein"),
 (52.56, 53.46, "wo object par cling"), (53.46, 54.20, "karti hai."), (54.20, 55.74, "Aur ye saara process"),
 (55.74, 56.80, "ko hum bolte hain..."),
 (58.18, 59.38, "Yaani, plant ki movement"), (59.38, 60.22, "aur direction"), (60.22, 61.04, "ek object ki"),
 (61.04, 61.94, "taraf se hoti hai,"), (62.02, 62.82, "yaani touch reception"), (62.82, 63.48, "ki taraf se."),
 (63.58, 64.72, "Yaani, plant jo bhi"), (64.72, 65.62, "object ko touch"), (65.62, 66.08, "karta hai,"),
 (66.18, 66.82, "wahi disha mein"), (66.82, 67.50, "plant grow hota hai."),
 (70.14, 71.26, "Normally saare climbers"), (71.26, 72.20, "ye thigmotropism"), (72.20, 72.66, "ki process ko"),
 (72.66, 73.46, "follow karte hain."), (73.56, 74.32, "Samajh aaya toh"), (74.32, 74.92, "neeche comment mein"),
 (74.92, 75.40, "bata dena."),
]
KEYWORDS = {"climbers", "grab", "circumnutation", "circular", "touch", "calcium", "signals", "mechanosensing", "sense",
            "channels", "tendrils", "tendril", "spiral", "differential", "growth", "cells", "elongate", "curve", "cling",
            "direction", "disha", "thigmotropism", "comment"}
