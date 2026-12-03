"""Posts an addon release to the Discord #changelog channel as a card (same look as the earlier cards).

Usage (from the shared packager workflow, after a published release):
  DISCORD_WEBHOOK=... python3 discord-card.py <owner/repo> <tag> <wago id> <release notes file>
The changelog (release notes already without installation and author footer, see release-notes.py) becomes the
card text, without the 💬 line. No arguments: self-test.
"""
import datetime, json, os, re, sys, urllib.request

RAW = "https://raw.githubusercontent.com/Pirson-s-Addons/.github/main/profile/assets/catalog.json"
ROLES = "https://raw.githubusercontent.com/Pirson-s-Addons/.github/main/scripts/discord-roles.json"  # Discord role ids: one per addon + Update Alerts
SEPARATOR = "✧ ────────── ✧ ❂ ✧ ────────── ✧"
COLOR = 12877811  # arcane purple, as the earlier cards


def addon(repo, catalog):
    name = repo.split("/")[-1]
    return next(a for a in catalog if a["repo"] == name or a["name"].replace(" ", "") == name)


def notes(body, url):
    # the English and Spanish blocks of RELEASE_NOTES.md: flag per language, sections in bold, bullets as •,
    # without the 💬 line (the card has its own links); older notes go through the same lines
    out = []
    for n, part in enumerate(re.split(r"^---\s*$", body.replace("\r\n", "\n"), flags=re.M)[:2]):
        for l in (l.strip() for l in part.splitlines()):
            if not l or l.startswith("💬"):
                continue
            if l.startswith("## "):
                out += ["", ("🇬🇧 **What's new**", "🇪🇸 **Novedades**")[n]]
            elif l.startswith("#"):
                out += ["", "**" + l.lstrip("#").strip() + "**"]
            else:
                out.append(re.sub(r"^[-*]\s+", "• ", l))
    text = "\n".join(out).strip()
    # Discord's description limit is 4096: cut at a whole line and link the full notes
    more = f"\n… [Full changelog / Changelog completo]({url})"
    return text if len(text) <= 4096 else text[:4096 - len(more)].rsplit("\n", 1)[0] + more


def card(a, repo, tag, wago_id, description, timestamp=None, roles=None):
    release = f"https://github.com/{repo}/releases/tag/{tag}"
    embed = {
        "title": f"{a['name']} {tag}",
        "url": release,
        "color": COLOR,
        "description": description,
        "thumbnail": {"url": f"https://wow.pirson.dev/logos/{a['abbr']}.webp"},
        "fields": [
            {"name": "📥 GitHub", "value": f"[{tag}]({release})", "inline": True},
            {"name": "📥 CurseForge", "value": f"[{a['name']}]({a['url']})", "inline": True},
            {"name": "📥 Wago", "value": f"[{a['name']}](https://addons.wago.io/addons/{wago_id})", "inline": True},
        ],
        "footer": {"text": "Pirson's Addons"},
    }
    if timestamp:
        embed["timestamp"] = timestamp
    # Discord draws the message text above the card, so the separator sits between this card and the one before
    # ping who picked this addon in onboarding, plus Update Alerts (every release); no other mention can fire
    ping = [r for r in ((roles or {}).get("addons", {}).get(a["abbr"]), (roles or {}).get("update_alerts")) if r]
    content = f"{SEPARATOR}\n📢 **{a['name']} {tag}** — ya disponible / now available" + ("\n" + " ".join(f"<@&{r}>" for r in ping) if ping else "")
    return {"content": content, "embeds": [embed], "attachments": [], "allowed_mentions": {"parse": [], "roles": ping}}


def send(url, payload, method="POST"):
    req = urllib.request.Request(url, json.dumps(payload).encode(), method=method,
                                 headers={"Content-Type": "application/json", "User-Agent": "pirson-addons-release"})
    with urllib.request.urlopen(req) as res:
        return res.status


if __name__ == "__main__":
    if len(sys.argv) == 1:  # self-test: the example in RELEASE_NOTES.md as the workflow hands it over (CHANGELOG.md)
        import importlib.util
        spec = importlib.util.spec_from_file_location("rn", os.path.join(os.path.dirname(os.path.abspath(__file__)), "release-notes.py"))
        rn = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rn)
        text = notes(rn.changelog(rn.example()), "URL")
        assert text.startswith("🇬🇧 **What's new**\n\n**✨ New**\n• **Font size:**") and "🇪🇸 **Novedades**" in text, text
        assert "💬" not in text and "## " not in text and "---" not in text and "Install" not in text and "Autor" not in text
        long = notes("## v1\n### ✨ New" + ("\n- **B:** " + "y" * 100) * 60, "URL")
        assert len(long) <= 4096 and long.endswith("y\n… [Full changelog / Changelog completo](URL)"), long[-200:]
        print(text, "\nself-test ok")
        sys.exit()
    repo, tag, wago_id, notes_file = sys.argv[1:5]
    catalog = json.load(urllib.request.urlopen(urllib.request.Request(RAW, headers={"User-Agent": "pirson-addons-release"})))
    a = addon(repo, catalog)
    roles = json.load(urllib.request.urlopen(urllib.request.Request(ROLES, headers={"User-Agent": "pirson-addons-release"})))
    payload = card(a, repo, tag, wago_id, notes(open(notes_file, encoding="utf-8").read(), f"https://github.com/{repo}/releases/tag/{tag}"), roles=roles)
    payload["embeds"][0]["timestamp"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    print(send(os.environ["DISCORD_WEBHOOK"], payload))
