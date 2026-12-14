# Abul Kalam Kinetix: free daily automation kit

Roz 3 posts (Nepal time): 8:00 AM 3D exercise carousel, 3:00 PM practical guide, 7:00 PM motivation.
Har post: trend research -> likhna -> fact-check -> design (alag rang/layout) -> post (Instagram + Facebook).

## Ek baar ka setup (lagbhag 1-2 ghante)

1. **GitHub**: free account banao, ek **public** repository banao (Meta ko image URL chahiye) aur is poore folder ko usme daalo.
2. **Gemini key (free)**: Google AI Studio se API key lo. GitHub repo -> Settings -> Secrets and variables -> Actions -> New secret: `GEMINI_API_KEY`.
3. **Meta (Instagram + Facebook)**: Page ID aur Instagram ID workflow me pehle se hain. Sirf ek secret chahiye: `META_PAGE_ACCESS_TOKEN`. Neeche ke steps tab chahiye jab token abhi banana ho.
   - Detail:
   - Instagram ko Professional account rakho aur Facebook Page se link karo.
   - developers.facebook.com par app banao, aur apne Page + Instagram ke liye permissions lo: `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`.
   - Apne hi account ke liye app "Development mode" me chal sakta hai (app review ki zaroorat nahi, jahan tak mujhe pata hai).
   - Long-lived **Page access token** nikalo. Secrets me daalo: `META_ACCESS_TOKEN`, `IG_USER_ID` (Instagram business account id), `FB_PAGE_ID`.
4. **3D images (optional, free)**: Cloudflare account -> Workers AI -> API token. Secrets: `CF_ACCOUNT_ID`, `CF_API_TOKEN`. Iske bina 3D carousel "needs_image" rahega aur post nahi hoga (khaali placeholder kabhi publish nahi hota).
5. **Pehle test**: Actions tab -> "AKK daily posts" -> Run workflow -> slot=motivation. `public/<date>/<slot>/` me slides aur `post.json` dekho.
6. **Auto-post on**: jab output pasand aaye, Settings -> Variables -> `AUTO_POST` = `true`.
   Meri salah: pehle 30 din sirf `motivation` aur `practical` auto rakho, `guide3d` ko roz ek baar dekh kar hi publish karo
   (AI se galat exercise form ban sakta hai).

## Safety rules jo code me hain

- Fact-check pass: dusra Gemini call sab claims check karta hai; `ok=false` ho to post nahi hoti.
- 3D slides bina image ke publish nahi hote.
- History se wahi topic / rang / layout repeat nahi hote.
- Har guide par disclaimer: "General jaankari hai, medical advice nahi."
- Realistic AI *photos* mat lagao (Instagram ka AI-label rule). Yahan sab stylized/infographic hai.

## Jo automation nahi karta

- Comments ka jawab dena (roz 10 minute khud karo, reach badhta hai).
- Hafte me ek baar Insights dekh kar bata do kaun sa post chala, hum topics uske hisaab se badlenge.

## Files

- `run.py` pipeline, `content.py` Gemini research/likhna/fact-check, `render.py` design engine (10 palettes, 5 backgrounds, kai layouts),
  `imagegen.py` free 3D image (Cloudflare), `post.py` Instagram + Facebook posting, `.github/workflows/daily.yml` schedule.
- Local test bina keys ke: `python run.py make motivation --mock` (pehle `pip install -r requirements.txt && playwright install chromium`).


## Content queue (verified posts, no AI quota needed)

Free Gemini has **no web-search quota** on current models, so research and fact-checking are done in advance and saved here:

- `content/queue/<YYYY-MM-DD>/<slot>.json` (slot = `guide3d`, `practical`, `motivation`)
- `python run.py make <slot>` uses today's (Nepal date) queued post if it exists. No AI call, so no quota errors and no invented facts.
- Each file lists its `sources`. Numbers are approximate where marked.
- If no queued post exists for today, the pipeline asks Gemini for a draft but marks it `needs_review` and **never auto-publishes it**.
- `guide3d` posts stay `needs_image` until Cloudflare image keys are added (see step 4); they are never published with placeholder images.
- Refill the queue by asking Claude for the next batch (about every 1-2 weeks).
