from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, NamedTuple


class Site(NamedTuple):
    category: str
    name:     str
    url:      str       # page of the user, {u} is the name
    missing:  str       # text of a page without a user; with "+" in front: text of one with a user
    check:    str       # address that is asked instead of the page, "" = the page itself


# Sites that never answer this check, or have closed, are left out.
SITES: List[Site] = [Site(*row) for row in (
    # ── Social ──────────────────────────────────────────────────
    ("Social", "Instagram", "https://www.instagram.com/{u}", "", ""),
    ("Social", "Facebook", "https://www.facebook.com/{u}", "", ""),
    ("Social", "Twitter/X", "https://x.com/{u}", "", ""),
    ("Social", "VK", "https://vk.com/{u}", "", ""),
    ("Social", "Pinterest", "https://www.pinterest.com/{u}", "", ""),
    ("Social", "About.me", "https://about.me/{u}", "", ""),
    ("Social", "TripAdvisor", "https://tripadvisor.com/members/{u}", "", ""),
    ("Social", "Threads", "https://www.threads.com/@{u}", "", ""),
    ("Social", "Bluesky", "https://bsky.app/profile/{u}.bsky.social",
     "",
     "https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile?actor={u}.bsky.social"),
    ("Social", "Mastodon", "https://mastodon.social/@{u}", "", ""),
    ("Social", "Linktree", "https://linktr.ee/{u}", "", ""),
    # ── Video ───────────────────────────────────────────────────
    ("Video", "YouTube", "https://www.youtube.com/@{u}", "", ""),
    ("Video", "DailyMotion", "https://www.dailymotion.com/{u}", "", ""),
    ("Video", "Twitch", "https://www.twitch.tv/{u}", "", ""),
    # ── Blog ────────────────────────────────────────────────────
    ("Blog", "Blogger", "https://{u}.blogspot.com", "", ""),
    ("Blog", "Wordpress", "https://{u}.wordpress.com",
     "Do you want to register", ""),
    ("Blog", "Tumblr", "https://{u}.tumblr.com", "", ""),
    ("Blog", "Medium", "https://medium.com/@{u}", "", ""),
    ("Blog", "LiveJournal", "https://{u}.livejournal.com", "", ""),
    ("Blog", "HubPages", "https://hubpages.com/@{u}", "", ""),
    ("Blog", "Wattpad", "https://www.wattpad.com/user/{u}", "", ""),
    ("Blog", "Substack", "https://{u}.substack.com", "", ""),
    # ── Dev ─────────────────────────────────────────────────────
    ("Dev", "GitHub", "https://www.github.com/{u}", "", ""),
    ("Dev", "GitLab", "https://gitlab.com/{u}",
     '+"username"',
     "https://gitlab.com/api/v4/users?username={u}"),
    ("Dev", "BitBucket", "https://bitbucket.org/{u}", "", ""),
    ("Dev", "HackerNews", "https://news.ycombinator.com/user?id={u}",
     "No such user", ""),
    ("Dev", "Keybase", "https://keybase.io/{u}", "", ""),
    ("Dev", "Codecademy", "https://www.codecademy.com/{u}", "", ""),
    ("Dev", "CodeMentor", "https://www.codementor.io/@{u}", "", ""),
    ("Dev", "Replit", "https://replit.com/@{u}", "", ""),
    ("Dev", "Pastebin", "https://pastebin.com/u/{u}", "", ""),
    ("Dev", "Dev.to", "https://dev.to/{u}", "", ""),
    ("Dev", "Codeberg", "https://codeberg.org/{u}", "", ""),
    ("Dev", "Docker Hub", "https://hub.docker.com/u/{u}",
     "",
     "https://hub.docker.com/v2/users/{u}/"),
    ("Dev", "Hugging Face", "https://huggingface.co/{u}", "", ""),
    ("Dev", "Launchpad", "https://launchpad.net/~{u}", "", ""),
    ("Dev", "Hackaday", "https://hackaday.io/{u}", "", ""),
    # ── Creative ────────────────────────────────────────────────
    ("Creative", "DeviantART", "https://{u}.deviantart.com", "", ""),
    ("Creative", "Behance", "https://www.behance.net/{u}", "", ""),
    ("Creative", "Dribbble", "https://dribbble.com/{u}", "", ""),
    ("Creative", "500px", "https://500px.com/{u}", "", ""),
    ("Creative", "Flickr", "https://www.flickr.com/people/{u}", "", ""),
    ("Creative", "Canva", "https://www.canva.com/{u}", "", ""),
    ("Creative", "CreativeMarket", "https://creativemarket.com/{u}", "", ""),
    ("Creative", "Designspiration", "https://www.designspiration.net/{u}", "", ""),
    ("Creative", "ColourLovers", "https://www.colourlovers.com/love/{u}", "", ""),
    ("Creative", "Gravatar", "https://en.gravatar.com/{u}", "", ""),
    # ── Music ───────────────────────────────────────────────────
    ("Music", "SoundCloud", "https://soundcloud.com/{u}", "", ""),
    ("Music", "MixCloud", "https://www.mixcloud.com/{u}", "", ""),
    ("Music", "Last.fm", "https://last.fm/user/{u}", "", ""),
    ("Music", "Bandcamp", "https://{u}.bandcamp.com", "", ""),
    ("Music", "ReverbNation", "https://www.reverbnation.com/{u}", "", ""),
    ("Music", "Spotify", "https://open.spotify.com/user/{u}", "", ""),
    # ── Gaming ──────────────────────────────────────────────────
    ("Gaming", "Steam", "https://steamcommunity.com/id/{u}",
     "The specified profile could not be found", ""),
    ("Gaming", "Roblox", "https://www.roblox.com/user.aspx?username={u}", "", ""),
    ("Gaming", "Newgrounds", "https://{u}.newgrounds.com", "", ""),
    ("Gaming", "Trakt", "https://www.trakt.tv/users/{u}", "", ""),
    ("Gaming", "Chess.com", "https://www.chess.com/member/{u}",
     "",
     "https://api.chess.com/pub/player/{u}"),
    ("Gaming", "Lichess", "https://lichess.org/@/{u}",
     "",
     "https://lichess.org/api/user/{u}"),
    # ── Commerce ────────────────────────────────────────────────
    ("Commerce", "Etsy", "https://www.etsy.com/shop/{u}", "", ""),
    ("Commerce", "Gumroad", "https://www.gumroad.com/{u}", "", ""),
    ("Commerce", "Patreon", "https://www.patreon.com/{u}", "", ""),
    ("Commerce", "Ebay", "https://www.ebay.com/usr/{u}",
     "eBay Profile - error", ""),
    # ── Other ───────────────────────────────────────────────────
    ("Other", "Reddit", "https://www.reddit.com/user/{u}", "", ""),
    ("Other", "Imgur", "https://imgur.com/user/{u}", "", ""),
    ("Other", "Flipboard", "https://flipboard.com/@{u}", "", ""),
    ("Other", "SlideShare", "https://slideshare.net/{u}", "", ""),
    ("Other", "Scribd", "https://www.scribd.com/{u}", "", ""),
    ("Other", "Disqus", "https://disqus.com/{u}", "", ""),
    ("Other", "GoodReads", "https://www.goodreads.com/{u}", "", ""),
    ("Other", "Instructables", "https://www.instructables.com/member/{u}", "", ""),
    ("Other", "Buzzfeed", "https://buzzfeed.com/{u}", "", ""),
    ("Other", "Wikipedia", "https://en.wikipedia.org/wiki/User:{u}", "", ""),
    ("Other", "Houzz", "https://houzz.com/user/{u}", "", ""),
    ("Other", "IFTTT", "https://www.ifttt.com/p/{u}", "", ""),
    ("Other", "MyAnimeList", "https://myanimelist.net/profile/{u}", "", ""),
)]

_current: List[Site] = []           # list of the user, empty = the one above


def get_sites() -> List[Site]:
    return _current or SITES


def load_sites(path: str) -> List[Site]:
    """Sites of a JSON file; raises ValueError with the reason."""
    try:
        data = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    except OSError as e:
        raise ValueError(f"cannot read {path}: {e.strerror or e}") from e
    except ValueError as e:
        raise ValueError(f"{path}: not valid JSON ({e})") from e
    if not isinstance(data, list) or not data:
        raise ValueError(f"{path}: needs a list of sites")
    sites = []
    for i, item in enumerate(data, 1):
        fields = [str(item.get(k) or "") for k in Site._fields] if isinstance(item, dict) else ["", "", "", "", ""]
        site = Site(fields[0] or "Own", *fields[1:])
        if not site.name:
            raise ValueError(f"{path}: site {i} has no name")
        for url in (site.url, site.check or site.url):
            if not re.match(r"https?://", url) or "{u}" not in url:
                raise ValueError(f"{path}: {site.name}: an address needs https:// and {{u}} for the name")
        sites.append(site)
    return sites


def use_sites(path: str) -> int:
    """Use the sites of a file from now on; returns their number."""
    _current[:] = load_sites(path)
    return len(_current)


def sites_as_json() -> str:
    rows: List[Dict[str, str]] = [{k: v for k, v in s._asdict().items() if v} for s in get_sites()]
    return json.dumps(rows, indent=2, ensure_ascii=False) + "\n"
