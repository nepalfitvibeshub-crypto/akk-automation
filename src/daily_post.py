from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timezone
from pathlib import Path
import json, textwrap

W, H = 1080, 1350
OUT = Path("output")
OUT.mkdir(exist_ok=True)
today = datetime.now(timezone.utc).date()
day = today.toordinal() % 3

POSTS = [
    {
        "pillar": "3D EXERCISE & MUSCLE GUIDE",
        "title": "BUILD STRONGER LEGS",
        "subtitle": "3 foundational movements • Train with control",
        "items": [
            ("01", "BARBELL SQUAT", "3 sets × 6–10 reps", "Brace your core • Keep a stable foot"),
            ("02", "ROMANIAN DEADLIFT", "3 sets × 8–12 reps", "Hinge at hips • Keep weights close"),
            ("03", "REVERSE LUNGE", "2–3 sets × 8–10 / leg", "Step back softly • Stay balanced"),
        ],
        "tip": "Use a load you can control. Stop if you feel sharp pain.",
        "caption": "Build your legs with three foundational movements:\n1) Barbell squat — 3 × 6–10\n2) Romanian deadlift — 3 × 8–12\n3) Reverse lunge — 2–3 × 8–10 per leg\n\nWarm up first, use controlled reps and progress gradually. Adjust range of motion to your mobility and comfort.\n\nSave this guide for leg day. Follow ABUL KALAM KINETIX for practical fitness education.\n\n#LegWorkout #StrengthTraining #GymNepal #FitnessNepal #WorkoutGuide #AbulKalamKinetix"
    },
    {
        "pillar": "PRACTICAL FITNESS GUIDE",
        "title": "A SIMPLE PLATE FOR PROGRESS",
        "subtitle": "Affordable everyday nutrition • No extreme diets",
        "items": [
            ("01", "PROTEIN", "Include a source at meals", "Eggs • dal • milk/curd • soy • fish"),
            ("02", "VEGETABLES", "Add colour and variety", "Seasonal greens • carrots • tomatoes"),
            ("03", "ENERGY FOODS", "Match portions to activity", "Rice • roti • potatoes • oats"),
        ],
        "tip": "Drink water regularly. Your needs vary with heat and activity.",
        "caption": "Healthy eating does not need to be complicated or expensive. Build balanced meals with a protein source, vegetables or fruit, and an energy-giving staple such as rice, roti or potatoes.\n\nUse portions that suit your hunger, activity and goals. Consistency matters more than a perfect meal.\n\nSave this simple plate guide and share it with a friend.\n\n#HealthyEating #NepalNutrition #FitnessNutrition #BalancedDiet #FitnessNepal #AbulKalamKinetix"
    },
    {
        "pillar": "MOTIVATION & DISCIPLINE",
        "title": "START SMALL. SHOW UP.",
        "subtitle": "You do not need a perfect day to begin.",
        "items": [
            ("01", "MAKE IT EASY", "Choose a 15-minute start", "A walk • mobility • a short workout"),
            ("02", "KEEP YOUR PROMISE", "Set a realistic weekly target", "Put your session on the calendar"),
            ("03", "REPEAT, THEN BUILD", "Add difficulty gradually", "Small actions become a routine"),
        ],
        "tip": "Rest is part of progress. Sustainable effort beats burnout.",
        "caption": "You do not need to transform your whole life today. Start with one manageable action: a short walk, a simple workout or one balanced meal.\n\nRepeat it, build gradually and allow recovery. Discipline is not punishment; it is keeping realistic promises to yourself.\n\nWhat small step will you take today?\n\n#FitnessMotivation #DailyDiscipline #StartToday #HealthyHabits #GymMotivation #AbulKalamKinetix"
    }
]
post = POSTS[day]
# High contrast, clean editorial poster with rotating palettes.
palettes = [
    {"bg":(13,20,34),"panel":(25,37,57),"accent":(87,226,190),"text":(246,248,250),"muted":(177,192,207)},
    {"bg":(30,22,38),"panel":(48,36,58),"accent":(255,184,92),"text":(250,247,244),"muted":(205,190,208)},
    {"bg":(14,35,39),"panel":(24,53,56),"accent":(245,112,133),"text":(247,249,246),"muted":(177,205,197)},
]
p = palettes[day]
im = Image.new("RGB", (W,H), p["bg"])
d = ImageDraw.Draw(im)
try:
    bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
    med = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 23)
    label = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    huge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 68)
except OSError:
    bold=med=small=label=huge=ImageFont.load_default()

def fit(text, font, max_width):
    while d.textbbox((0,0), text, font=font)[2] > max_width and getattr(font, "size", 12) > 16:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font.size-2)
    return font

# Header
d.rounded_rectangle((54,48,1026,104), radius=20, fill=p["panel"])
d.text((80,63), "ABUL KALAM KINETIX", font=label, fill=p["accent"])
d.text((800,65), "DAILY FITNESS", font=small, fill=p["muted"])
d.text((62,145), post["pillar"], font=label, fill=p["accent"])
title_font = fit(post["title"], huge, 950)
d.text((58,190), post["title"], font=title_font, fill=p["text"])
d.text((62,286), post["subtitle"], font=med, fill=p["muted"])

# Abstract decorative shapes
d.ellipse((850,245,1010,405), outline=p["accent"], width=5)
d.arc((870,265,990,385), 20, 300, fill=p["accent"], width=8)

# Three content panels
y = 390
for idx, (num, name, dose, cue) in enumerate(post["items"]):
    h = 205
    d.rounded_rectangle((56,y,1024,y+h), radius=28, fill=p["panel"], outline=(55,70,88), width=2)
    d.rounded_rectangle((78,y+32,150,y+104), radius=18, fill=p["accent"])
    d.text((91,y+51), num, font=label, fill=p["bg"])
    d.text((178,y+28), name, font=bold, fill=p["text"])
    d.text((180,y+91), dose, font=med, fill=p["accent"])
    # wrap cue to fit
    words = cue.split()
    lines, line = [], ""
    for word in words:
        candidate = (line+" "+word).strip()
        if d.textbbox((0,0), candidate, font=small)[2] > 780:
            lines.append(line); line=word
        else: line=candidate
    if line: lines.append(line)
    for j, ln in enumerate(lines[:2]):
        d.text((180,y+143+j*30), ln, font=small, fill=p["muted"])
    y += 222

# Takeaway strip
d.rounded_rectangle((56,1070,1024,1192), radius=26, fill=p["accent"])
d.text((84,1090), "KINETIX TIP", font=label, fill=p["bg"])
tip_words=post["tip"].split()
lines=[]; line=""
for word in tip_words:
    cand=(line+" "+word).strip()
    if d.textbbox((0,0), cand, font=small)[2] > 875:
        lines.append(line); line=word
    else: line=cand
if line: lines.append(line)
for j, ln in enumerate(lines[:2]):
    d.text((84,1128+j*30), ln, font=small, fill=p["bg"])

d.text((60,1240), "TRANSFORM  •  TRAIN  •  DISCIPLINE  •  GUIDE  •  INSPIRE", font=small, fill=p["muted"])
d.text((60,1290), "ABUL KALAM KINETIX", font=label, fill=p["text"])
d.text((790,1293), today.isoformat(), font=small, fill=p["muted"])

im.save(OUT/"latest.png", quality=95)
(OUT/"latest.txt").write_text(post["caption"]+"\n", encoding="utf-8")
(OUT/"latest.json").write_text(json.dumps({"date":today.isoformat(),"pillar":post["pillar"],"title":post["title"]},ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Generated {OUT/'latest.png'} for {today}: {post['pillar']}")
