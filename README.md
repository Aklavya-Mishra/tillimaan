# TILLIMAAN - auto posting (@tillimaan)

Posts one part of the TILLIMAAN stick-fight series a day to Instagram, same setup as the cupnotic repo.

- `posts.json` - the queue (video, cover, caption, first comment), in order.
- `posted.json` - what is already live. The workflow commits it after each post and deletes that part's video + cover.
- `scripts/post_instagram.py` - Instagram Graph API upload (resumable reel upload, publish, first comment).
- `.github/workflows/daily-reel.yml` - daily at 13:47 UTC (19:17 IST). Several early cron triggers wait for that time; the 12 h gap check blocks double posts.

Videos are rendered by `F:\Instagram\stickfight\engine\season1\partNN.py` and copied to `reels/s1_partNN.mp4`; covers are frames of the title card.

## One-time setup

1. @tillimaan must be a **professional account** (Creator) linked to a **Facebook Page**.
2. In the Meta developer app (the one used for cupnotic works), add the @tillimaan account and make a long-lived token with
   `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `pages_show_list`, `pages_read_engagement`.
3. Repo secrets: `IG_USER_ID` (the @tillimaan Instagram business account id) and `IG_ACCESS_TOKEN`.
4. The repo must be **public**: Instagram fetches the cover image from `raw.githubusercontent.com`.
5. Test from the Actions tab: run **Daily part** with `dry-run`, then `verify` (uploads, does not publish).

## Local commands

```
python scripts/post_instagram.py --dry-run   # show the next part
python scripts/post_instagram.py --verify    # full rehearsal, nothing goes live (needs env vars)
```
