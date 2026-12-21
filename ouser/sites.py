from __future__ import annotations

from typing import List, Tuple

def get_sites(username: str) -> List[Tuple[str, str, str, str]]:
    """Returns list of (category, name, url, error_string)."""
    u = username
    return [
        # ── Social ────────────────────────────────────────────
        ("Social",    "Instagram",       f"https://www.instagram.com/{u}",                   "The link you followed may be broken"),
        ("Social",    "Facebook",        f"https://www.facebook.com/{u}",                    "not found"),
        ("Social",    "Twitter/X",       f"https://www.twitter.com/{u}",                     "page doesn't exist"),
        ("Social",    "VK",              f"https://vk.com/{u}",                              "HTTP/2 404"),
        ("Social",    "Pinterest",       f"https://www.pinterest.com/{u}",                   "?show_error"),
        ("Social",    "About.me",        f"https://about.me/{u}",                            "HTTP/2 404"),
        ("Social",    "Badoo",           f"https://www.badoo.com/en/{u}",                    "404 Not Found"),
        ("Social",    "Foursquare",      f"https://foursquare.com/{u}",                      "404 Not Found"),
        ("Social",    "TripAdvisor",     f"https://tripadvisor.com/members/{u}",             "HTTP/2 404"),
        ("Social",    "MeWe",            f"https://mewe.com/i/{u}",                          "404"),
        # ── Video ─────────────────────────────────────────────
        ("Video",     "YouTube",         f"https://www.youtube.com/{u}",                     "Not Found"),
        ("Video",     "Vimeo",           f"https://vimeo.com/{u}",                           "404 Not Found"),
        ("Video",     "DailyMotion",     f"https://www.dailymotion.com/{u}",                 "404 Not Found"),
        ("Video",     "Twitch",          f"https://www.twitch.tv/{u}",                       "404 Not Found"),
        # ── Blogging ──────────────────────────────────────────
        ("Blog",      "Blogger",         f"https://{u}.blogspot.com",                        "HTTP/2 404"),
        ("Blog",      "Wordpress",       f"https://{u}.wordpress.com",                       "Do you want to register"),
        ("Blog",      "Tumblr",          f"https://{u}.tumblr.com",                          "HTTP/2 404"),
        ("Blog",      "Medium",          f"https://medium.com/@{u}",                         "HTTP/2 404"),
        ("Blog",      "LiveJournal",     f"https://{u}.livejournal.com",                     "404 Not Found"),
        ("Blog",      "HubPages",        f"https://{u}.hubpages.com",                        "HTTP/2 404"),
        ("Blog",      "Contently",       f"https://{u}.contently.com",                       "404 Not Found"),
        ("Blog",      "Wattpad",         f"https://www.wattpad.com/user/{u}",                "HTTP/2 404"),
        # ── Dev / Tech ────────────────────────────────────────
        ("Dev",       "GitHub",          f"https://www.github.com/{u}",                      "404 Not Found"),
        ("Dev",       "GitLab",          f"https://gitlab.com/{u}",                          "404 Not Found"),
        ("Dev",       "BitBucket",       f"https://bitbucket.org/{u}",                       "HTTP/2 404"),
        ("Dev",       "HackerNews",      f"https://news.ycombinator.com/user?id={u}",        "No such user"),
        ("Dev",       "Keybase",         f"https://keybase.io/{u}",                          "404 Not Found"),
        ("Dev",       "Codecademy",      f"https://www.codecademy.com/{u}",                  "HTTP/2 404"),
        ("Dev",       "CodeMentor",      f"https://www.codementor.io/{u}",                   "404 Not Found"),
        ("Dev",       "Replit",          f"https://replit.com/@{u}",                         "404 Not Found"),
        ("Dev",       "Pastebin",        f"https://pastebin.com/u/{u}",                      "location: /index"),
        # ── Creative ──────────────────────────────────────────
        ("Creative",  "DeviantART",      f"https://{u}.deviantart.com",                      "HTTP/2 404"),
        ("Creative",  "Behance",         f"https://www.behance.net/{u}",                     "404 Not Found"),
        ("Creative",  "Dribbble",        f"https://dribbble.com/{u}",                        "HTTP/2 404"),
        ("Creative",  "500px",           f"https://500px.com/{u}",                           "404 Not Found"),
        ("Creative",  "Flickr",          f"https://www.flickr.com/people/{u}",               "Not Found"),
        ("Creative",  "Canva",           f"https://www.canva.com/{u}",                       "HTTP/2 404"),
        ("Creative",  "CreativeMarket",  f"https://creativemarket.com/{u}",                  "404eef72"),
        ("Creative",  "Designspiration", f"https://www.designspiration.net/{u}",             "404 Not Found"),
        ("Creative",  "ColourLovers",    f"https://www.colourlovers.com/love/{u}",           "404 Not Found"),
        ("Creative",  "Gravatar",        f"https://en.gravatar.com/{u}",                     "HTTP/2 404"),
        # ── Music / Audio ─────────────────────────────────────
        ("Music",     "SoundCloud",      f"https://soundcloud.com/{u}",                      "404 Not Found"),
        ("Music",     "MixCloud",        f"https://www.mixcloud.com/{u}",                    "error-message"),
        ("Music",     "Last.fm",         f"https://last.fm/user/{u}",                        "HTTP/2 404"),
        ("Music",     "Bandcamp",        f"https://{u}.bandcamp.com",                        "404 Not Found"),
        ("Music",     "ReverbNation",    f"https://www.reverbnation.com/{u}",                "404 Not Found"),
        ("Music",     "Spotify",         f"https://open.spotify.com/user/{u}",               "HTTP/2 404"),
        # ── Gaming ────────────────────────────────────────────
        ("Gaming",    "Steam",           f"https://steamcommunity.com/id/{u}",               "The specified profile could not be found"),
        ("Gaming",    "Roblox",          f"https://www.roblox.com/user.aspx?username={u}",   "404 Not Found"),
        ("Gaming",    "Kongregate",      f"https://kongregate.com/accounts/{u}",             "404 Not Found"),
        ("Gaming",    "Newgrounds",      f"https://{u}.newgrounds.com",                      "HTTP/2 404"),
        ("Gaming",    "Trakt",           f"https://www.trakt.tv/users/{u}",                  "HTTP/2 404"),
        # ── Commerce ──────────────────────────────────────────
        ("Commerce",  "Etsy",            f"https://www.etsy.com/shop/{u}",                   "HTTP/2 404"),
        ("Commerce",  "Gumroad",         f"https://www.gumroad.com/{u}",                     "404 Not Found"),
        ("Commerce",  "Patreon",         f"https://www.patreon.com/{u}",                     "HTTP/2 404"),
        ("Commerce",  "Ebay",            f"https://www.ebay.com/usr/{u}",                    "eBay Profile - error"),
        # ── Other ─────────────────────────────────────────────
        ("Other",     "Reddit",          f"https://www.reddit.com/user/{u}",                 "HTTP/2 404"),
        ("Other",     "Imgur",           f"https://imgur.com/user/{u}",                      "HTTP/2 404"),
        ("Other",     "Flipboard",       f"https://flipboard.com/@{u}",                      "HTTP/2 404"),
        ("Other",     "SlideShare",      f"https://slideshare.net/{u}",                      "HTTP/2 404"),
        ("Other",     "Scribd",          f"https://www.scribd.com/{u}",                      "show_404"),
        ("Other",     "Disqus",          f"https://disqus.com/{u}",                          "404 NOT FOUND"),
        ("Other",     "GoodReads",       f"https://www.goodreads.com/{u}",                   "404 Not Found"),
        ("Other",     "Instructables",   f"https://www.instructables.com/member/{u}",        "404 NOT FOUND"),
        ("Other",     "AngelList",       f"https://angel.co/{u}",                            "404 Not Found"),
        ("Other",     "Buzzfeed",        f"https://buzzfeed.com/{u}",                        "HTTP/2 404"),
        ("Other",     "Fotolog",         f"https://fotolog.com/{u}",                         "HTTP/2 404"),
        ("Other",     "Wikipedia",       f"https://en.wikipedia.org/wiki/User:{u}",          "HTTP/2 404"),
        ("Other",     "Houzz",           f"https://houzz.com/user/{u}",                      "an error has occurred"),
        ("Other",     "IFTTT",           f"https://www.ifttt.com/p/{u}",                     "404 Not Found"),
        ("Other",     "blip.fm",         f"https://blip.fm/{u}",                             "404 Not Found"),
        ("Other",     "GooglePlus",      f"https://plus.google.com/+{u}/posts",              "HTTP/2 404"),
        ("Other",     "CashMe",          f"https://cash.me/{u}",                             "404 Not Found"),
    ]
