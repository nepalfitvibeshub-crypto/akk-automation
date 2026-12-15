"""Original flat vector icons (64x64) used when no photo is available. Colours use CSS variables where useful."""

S = 'viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"'
K = 'stroke="#1b1b1b" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"'

ICONS = {
    "egg": f'<svg {S}><path d="M32 5C21 5 12 24 12 38c0 12 9 21 20 21s20-9 20-21C52 24 43 5 32 5z" fill="#fffaf0" {K}/>'
           f'<circle cx="32" cy="40" r="11" fill="#ffb703" {K}/><circle cx="28" cy="36" r="3" fill="#ffe08a"/></svg>',
    "paneer": f'<svg {S}><path d="M6 22L22 14l16 8-16 8z" fill="#fffdf0" {K}/><path d="M6 22l16 8v18L6 40z" fill="#f2e4b8" {K}/>'
              f'<path d="M22 30l16-8v18L22 48z" fill="#e6d49a" {K}/><path d="M34 40l12-6 12 6-12 6z" fill="#fffdf0" {K}/>'
              f'<path d="M34 40l12 6v10l-12-6z" fill="#f2e4b8" {K}/><path d="M46 46l12-6v10l-12 6z" fill="#e6d49a" {K}/></svg>',
    "dal": f'<svg {S}><path d="M7 30h50a25 24 0 0 1-50 0z" fill="#c8553d" {K}/><ellipse cx="32" cy="30" rx="25" ry="6" fill="#f6b21a" {K}/>'
           f'<path d="M22 22c-3-3 3-5 0-9M32 22c-3-3 3-5 0-11M42 22c-3-3 3-5 0-9" fill="none" stroke="#9a9a9a" stroke-width="2.5" stroke-linecap="round"/></svg>',
    "soya": f'<svg {S}><ellipse cx="22" cy="24" rx="15" ry="11" transform="rotate(-20 22 24)" fill="#b07a3b" {K}/>'
            f'<ellipse cx="42" cy="38" rx="15" ry="11" transform="rotate(15 42 38)" fill="#9a6a2e" {K}/>'
            f'<ellipse cx="24" cy="46" rx="11" ry="8" transform="rotate(-10 24 46)" fill="#c18c4a" {K}/>'
            f'<circle cx="18" cy="22" r="2" fill="#7a5222"/><circle cx="27" cy="27" r="2" fill="#7a5222"/><circle cx="42" cy="36" r="2" fill="#6f4a1f"/><circle cx="47" cy="41" r="2" fill="#6f4a1f"/></svg>',
    "curd": f'<svg {S}><path d="M8 28h48a24 24 0 0 1-48 0z" fill="#4f8fdc" {K}/><ellipse cx="32" cy="28" rx="24" ry="6" fill="#ffffff" {K}/>'
            f'<path d="M20 26c4-10 20-10 24 0" fill="#ffffff" {K}/></svg>',
    "dumbbell": f'<svg {S}><rect x="4" y="22" width="9" height="20" rx="3" fill="#2f3542" {K}/><rect x="13" y="26" width="6" height="12" rx="2" fill="#57606f" {K}/>'
                f'<rect x="19" y="30" width="26" height="4" fill="#a4b0be" {K}/><rect x="45" y="26" width="6" height="12" rx="2" fill="#57606f" {K}/>'
                f'<rect x="51" y="22" width="9" height="20" rx="3" fill="#2f3542" {K}/></svg>',
    "kettlebell": f'<svg {S}><path d="M22 20c0-14 20-14 20 0" fill="none" stroke="#1b1b1b" stroke-width="6" stroke-linecap="round"/>'
                  f'<circle cx="32" cy="38" r="19" fill="#3a3f4b" {K}/><ellipse cx="25" cy="32" rx="5" ry="3" transform="rotate(-30 25 32)" fill="#707a8a"/></svg>',
    "moon": f'<svg {S}><path d="M40 6A26 26 0 1 0 58 44 21 21 0 0 1 40 6z" fill="#ffd166" {K}/>'
            f'<circle cx="50" cy="14" r="2.5" fill="#ffd166"/><circle cx="56" cy="26" r="2" fill="#ffd166"/></svg>',
    "clock": f'<svg {S}><circle cx="32" cy="32" r="25" fill="#ffffff" {K}/><path d="M32 16v17l11 7" fill="none" {K}/><circle cx="32" cy="32" r="2.5" fill="#1b1b1b"/></svg>',
    "check": f'<svg {S}><circle cx="32" cy="32" r="26" fill="#22c55e" {K}/><path d="M19 33l9 9 18-19" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "drop": f'<svg {S}><path d="M32 5C27 14 13 28 13 40a19 19 0 0 0 38 0C51 28 37 14 32 5z" fill="#38bdf8" {K}/><path d="M23 40a9 9 0 0 0 7 9" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/></svg>',
    "heart": f'<svg {S}><path d="M32 56S6 40 6 22C6 13 13 8 20 8c5 0 9 3 12 8 3-5 7-8 12-8 7 0 14 5 14 14 0 18-26 34-26 34z" fill="#ef4444" {K}/></svg>',
    "calendar": f'<svg {S}><rect x="7" y="12" width="50" height="45" rx="6" fill="#ffffff" {K}/><path d="M7 25h50" {K}/><rect x="7" y="12" width="50" height="13" rx="6" fill="#ef4444" {K}/>'
                f'<path d="M20 6v10M44 6v10" {K}/><circle cx="20" cy="36" r="3" fill="#1b1b1b"/><circle cx="32" cy="36" r="3" fill="#1b1b1b"/><circle cx="44" cy="36" r="3" fill="#1b1b1b"/><circle cx="20" cy="47" r="3" fill="#1b1b1b"/><path d="M29 47l3 3 6-7" fill="none" stroke="#22c55e" stroke-width="3.5" stroke-linecap="round"/></svg>',
    "flame": f'<svg {S}><path d="M32 4c2 10 14 16 14 32a14 14 0 0 1-28 0c0-8 5-11 7-17 3 4 4 6 5 8 3-6 3-14 2-23z" fill="#fb923c" {K}/><path d="M32 30c1 6 7 8 7 15a7 7 0 0 1-14 0c0-5 5-7 7-15z" fill="#fde047" {K}/></svg>',
    "notebook": f'<svg {S}><rect x="10" y="7" width="38" height="50" rx="4" fill="#ffffff" {K}/><path d="M18 20h22M18 30h22M18 40h14" {K}/>'
                f'<path d="M46 40l10-10 5 5-10 10-7 2z" fill="#fbbf24" {K}/></svg>',
    "scale": f'<svg {S}><rect x="8" y="10" width="48" height="46" rx="8" fill="#e5e7eb" {K}/><path d="M18 26a14 14 0 0 1 28 0z" fill="#ffffff" {K}/><path d="M32 26l6-8" {K}/></svg>',
    "sunrise": f'<svg {S}><path d="M12 42a20 20 0 0 1 40 0z" fill="#fbbf24" {K}/><path d="M4 42h56M32 8v8M12 18l5 5M52 18l-5 5M5 32h7M52 32h7" fill="none" {K}/><path d="M10 50h44M18 57h28" fill="none" {K}/></svg>',
    "stairs": f'<svg {S}><path d="M4 58h14V46h14V34h14V22h14v36z" fill="#94a3b8" {K}/><path d="M46 22V6l12 5-12 5" fill="#ef4444" {K}/></svg>',
    "warn": f'<svg {S}><path d="M32 6L58 54H6z" fill="#fbbf24" {K}/><path d="M32 24v14" stroke="#1b1b1b" stroke-width="5" stroke-linecap="round"/><circle cx="32" cy="46" r="3" fill="#1b1b1b"/></svg>',
}

# generic fallbacks by keyword so queue files can use plain words
ALIASES = {"bowl": "dal", "weights": "dumbbell", "time": "clock", "sleep": "moon", "streak": "flame", "goal": "stairs"}


def svg(name):
    name = ALIASES.get(name, name)
    return ICONS.get(name, "")


# ---------------------------------------------------------------- legend silhouettes (original vector art, no real faces)
# pose = head(cx,cy), torso (neck->hip), limbs as joint lists; extras = ball/bat/gloves
POSES = {
    "boxer": dict(head=(205, 95), torso=[(205, 150), (200, 295)],
                  limbs=[[(205, 165), (270, 225), (262, 150)], [(205, 170), (140, 230), (175, 160)],
                         [(200, 295), (260, 385), (285, 480)], [(200, 295), (140, 390), (105, 480)]],
                  extra='<circle cx="262" cy="138" r="30"/><circle cx="175" cy="148" r="30"/>'),
    "sprinter": dict(head=(165, 105), torso=[(180, 160), (215, 300)],
                     limbs=[[(185, 170), (260, 110), (340, 35)], [(180, 175), (120, 235), (185, 255)],
                            [(215, 300), (285, 360), (225, 470)], [(215, 300), (160, 395), (85, 440)]],
                     extra=""),
    "batsman": dict(head=(190, 100), torso=[(195, 155), (210, 300)],
                    limbs=[[(195, 170), (275, 205), (320, 140)], [(195, 175), (265, 190), (315, 135)],
                           [(210, 300), (265, 385), (255, 480)], [(210, 300), (150, 390), (130, 480)]],
                    extra='<path d="M320 140 L380 20" stroke-width="30"/><path d="M320 140 L300 200" stroke-width="12"/>'),
    "footballer": dict(head=(180, 95), torso=[(185, 150), (200, 295)],
                       limbs=[[(185, 165), (120, 215), (80, 175)], [(185, 165), (255, 205), (300, 165)],
                              [(200, 295), (190, 385), (190, 480)], [(200, 295), (290, 335), (360, 290)]],
                       extra='<circle cx="385" cy="262" r="30"/>'),
    "bodybuilder": dict(head=(200, 90), torso=[(200, 150), (200, 300)],
                        limbs=[[(200, 170), (110, 190), (95, 110)], [(200, 170), (290, 190), (305, 110)],
                               [(200, 300), (250, 390), (255, 480)], [(200, 300), (150, 390), (145, 480)]],
                        extra='<circle cx="95" cy="104" r="22"/><circle cx="305" cy="104" r="22"/>'),
    "martial": dict(head=(130, 110), torso=[(140, 165), (170, 300)],
                    limbs=[[(140, 175), (90, 230), (50, 190)], [(140, 180), (215, 215), (235, 160)],
                           [(170, 300), (170, 390), (150, 480)], [(170, 300), (270, 285), (380, 265)]],
                    extra=""),
    "actor": dict(head=(200, 95), torso=[(200, 150), (200, 300)],
                  limbs=[[(200, 170), (125, 230), (130, 300)], [(200, 170), (275, 230), (270, 300)],
                         [(200, 300), (235, 390), (235, 480)], [(200, 300), (165, 390), (165, 480)]],
                  extra=""),
}
POSE_ALIAS = {"cricket": "batsman", "football": "footballer", "gym": "bodybuilder", "runner": "sprinter",
              "bruce": "martial", "boxing": "boxer", "athlete": "sprinter"}


def figure(kind, color="currentColor"):
    """Muscular silhouette: V-taper torso, thick upper arms/thighs tapering to forearms/calves, hands/feet."""
    kind = POSE_ALIAS.get(kind, kind)
    p = POSES.get(kind) or POSES["boxer"]
    (nx, ny), (hx, hy) = p["torso"]
    # V-taper torso polygon: wide shoulders -> narrow waist
    tor = [(nx - 62, ny + 6), (nx + 62, ny + 6), (nx + 34, hy), (nx - 34, hy)]
    torso = '<polygon points="%s" stroke-width="14"/>' % " ".join("%d,%d" % q for q in tor)
    neck = '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke-width="34"/>' % (nx, ny - 10, nx, ny + 20)
    limbs = ""
    for l in p["limbs"]:
        up, lo = [l[0], l[1]], [l[1], l[2]]
        thick = 46 if l[0][1] < hy - 20 else 54  # arms vs legs
        limbs += '<polyline points="%s" fill="none" stroke-width="%d"/>' % (" ".join("%d,%d" % q for q in up), thick)
        limbs += '<polyline points="%s" fill="none" stroke-width="%d"/>' % (" ".join("%d,%d" % q for q in lo), int(thick * .68))
        limbs += '<circle cx="%d" cy="%d" r="%d" stroke="none"/>' % (l[1][0], l[1][1], int(thick * .5))
    head = '<ellipse cx="%d" cy="%d" rx="36" ry="42" stroke="none"/>' % p["head"]
    return ('<svg viewBox="0 0 440 500" xmlns="http://www.w3.org/2000/svg" fill="%s" stroke="%s" '
            'stroke-linecap="round" stroke-linejoin="round">%s%s%s%s%s</svg>' % (color, color, neck, torso, limbs, p["extra"], head))
