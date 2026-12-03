"""Release notes (RELEASE_NOTES.md): checks them and makes the CurseForge, Wago and Discord changelog from them.

Usage: python3 release-notes.py check <tag> <notes file>   (exits 1 with the reasons when they do not match)
       python3 release-notes.py changelog <notes file>     (prints them without installation and author footer)
       python3 release-notes.py                            (self-test against the example in RELEASE_NOTES.md)
"""
import os, re, sys

SECTIONS = [("✨ New", "✨ Nuevo"), ("🔄 Changes and improvements", "🔄 Cambios y mejoras"), ("🐛 Fixes", "🐛 Arreglos"),
            ("🗑️ Removed", "🗑️ Eliminado"), ("🌐 Translations and credits", "🌐 Traducciones y créditos"),
            ("🛠️ For developers", "🛠️ Para desarrolladores")]
DEV = 5  # bold title optional in this section
INSTALL = ("### Installation", "### Instalación")
FOOTER = ("💬 **Found a bug or have an idea?**", "💬 **¿Encontraste un error o tienes una idea?**")
AUTHOR = ["**Autor**: Pirson", "GitHub: https://github.com/Pirson-s-Addons", "Discord: https://discord.gg/BM3hXNZXTh"]


def parts(body):
    # GitHub's release editor saves CRLF; the --- lines split English, Spanish and the author footer
    return re.split(r"^---[ \t]*$", body.replace("\r\n", "\n"), flags=re.M)


def changelog(body):
    """What CurseForge, Wago and Discord show: both languages without their installation section, no author footer.
    Older notes (### Installation up to the --- line) go through the same way."""
    out = []
    for part in parts(body)[:2]:
        keep, lines = True, []
        for l in part.split("\n"):
            if l.startswith("#") or l.startswith("💬"):
                keep = not re.match(r"#+\s*(Installation|Instalación)\b", l)
            if keep:
                lines.append(l)
        out.append("\n".join(lines).strip())
    return "\n\n---\n".join(out) + "\n"


def block(lines, head, lang, tag):
    """One language: (problems, heads-up?, [(section index, bullet count)])."""
    out, secs, note, install, footer = [], [], False, None, False
    if not lines or lines[0] != head:
        out.append(f"the block must start with: {head}")
    names = [s[lang].replace("️", "") for s in SECTIONS]  # 🗑 and 🛠 are typed with or without the emoji selector
    for l in lines[1:]:
        if footer:
            out.append(f"nothing goes after the 💬 line: {l}")
        elif l == INSTALL[lang] and install is None:
            install = []
        elif install is not None and not l.startswith("💬"):
            install.append(l)
        elif l.startswith("> ") and not secs:
            note = True
        elif l.startswith("### "):
            name = l[4:].strip().replace("️", "")
            if name not in names:
                out.append(f"unknown section '{l}', use: {' | '.join(s[lang] for s in SECTIONS)}")
            secs.append([names.index(name) if name in names else -1, 0])
        elif l.startswith("- ") and secs:
            secs[-1][1] += 1
            if not re.match(r"- \*\*[^*]+:\*\* \S" if secs[-1][0] != DEV else r"- \S", l):
                out.append(f"bullet must be '- **Title:** text': {l}")
        elif l.startswith(FOOTER[lang]):
            footer = True
        else:
            out.append(f"unexpected line: {l}")
    order = [i for i, _ in secs]
    if not secs:
        out.append(f"no change sections under: {head}")
    if order != sorted(set(order)):
        out.append(f"sections repeated or out of order under: {head}")
    out += [f"empty section under {head}: {SECTIONS[i][lang]}" for i, n in secs if n == 0 and i >= 0]
    if install is None:
        out.append(f"missing after the changes: {INSTALL[lang]}")
    elif [l[:3] for l in install] != ["1. ", "2. ", "3. "] or f"-{tag}.zip`" not in install[0]:
        out.append(f"{INSTALL[lang]} must be three numbered steps, the first naming `<addon>-{tag}.zip`")
    if not footer:
        out.append(f"the block must end with: {FOOTER[lang]} ...")
    return out, note, [tuple(s) for s in secs]


def problems(tag, body):
    p = [[l.rstrip() for l in part.split("\n") if l.strip()] for part in parts(body)]
    if len(p) != 3:
        return ["expected two '---' lines: English, Spanish, then the author footer"]
    en, es = block(p[0], f"## {tag}", 0, tag), block(p[1], f"## {tag} (Español)", 1, tag)
    out = en[0] + es[0]
    if p[2] != AUTHOR:
        out.append("the author footer must be exactly: " + " / ".join(AUTHOR))
    if en[1] != es[1]:
        out.append("the heads-up must be in both languages or in neither")
    if not out and en[2] != es[2]:
        out.append("English and Spanish must have the same sections with the same number of bullets")
    return out


def example():
    doc = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "RELEASE_NOTES.md"), encoding="utf-8").read()
    return re.search(r"```markdown\n(.*?)```", doc, re.S).group(1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        ok = example()
        assert problems("v1.14", ok) == [], problems("v1.14", ok)
        assert problems("v1.14", ok.replace("\n", "\r\n").replace("🗑️", "🗑")) == []  # CRLF from GitHub's editor
        assert problems("v1.15", ok)  # wrong version
        assert problems("v1.14", ok.replace("### 🐛 Arreglos", "### 🐛 Bugfixes"))  # unknown section
        assert problems("v1.14", ok.replace("### 🐛 Arreglos\n", ""))  # sections differ between languages
        assert problems("v1.14", ok.replace("## v1.14\n", "## v1.14\n> ⚠️ **Heads-up:** reload.\n"))  # heads-up in one language
        assert problems("v1.14", ok.replace("## v1.14\n", "## v1.14\n> ⚠️ **Heads-up:** reload.\n").replace("(Español)\n", "(Español)\n> ⚠️ **Aviso:** recarga.\n")) == []
        assert problems("v1.14", ok.replace("- **Font size:**", "- **Font size**:"))  # colon outside the bold
        assert problems("v1.14", ok.replace("3. Reinicia", "Reinicia"))  # install steps
        assert problems("v1.14", ok.replace("Discord: https://discord.gg/BM3hXNZXTh\n", ""))  # footer
        cl = changelog(ok)
        assert "### ✨ New" in cl and "### 🐛 Arreglos" in cl and cl.count("💬") == 2 and cl.count("---") == 1
        assert "Install" not in cl and "Instalación" not in cl and "Descarga" not in cl and "Autor" not in cl, cl
        old = "### What's new in v1.15\n- **A**: a.\n\n### Installation\n1. Download\n\n---\n### Novedades v1.15 (Español)\n- **A**: a.\n\n### Instalación\n1. Descarga\n\n---\n**Autor**: Pirson\n"
        assert changelog(old) == "### What's new in v1.15\n- **A**: a.\n\n---\n### Novedades v1.15 (Español)\n- **A**: a.\n", changelog(old)
        print("self-test ok")
        sys.exit()
    if sys.argv[1] == "changelog":
        sys.stdout.write(changelog(open(sys.argv[2], encoding="utf-8").read()))
        sys.exit()
    tag, path = sys.argv[2:4]
    found = problems(tag, open(path, encoding="utf-8").read())
    for p in found:
        print(f"::error::Release notes: {p} (see RELEASE_NOTES.md in Pirson-s-Addons/.github)")
    sys.exit(1 if found else 0)
