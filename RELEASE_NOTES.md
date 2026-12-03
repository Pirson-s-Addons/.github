# Release notes template

Every addon release uses this body on GitHub. The shared workflow (`.github/workflows/package.yml`) checks it with
`scripts/release-notes.py`, then sends it to CurseForge and Wago as the changelog **without the Installation
sections and the author footer**, and `scripts/discord-card.py` turns that changelog into the #changelog card
(also without the 💬 line).

```markdown
## v1.14

### ✨ New
- **Font size:** each bar of each frame has a "Font size" slider under its font, from -4 to +10 over the default size. Open it with /htf.

### 🐛 Fixes
- **BetterBlizzFrames:** the health text no longer hides on the target and focus frames when BetterBlizzFrames draws its own health bars. It now shows on top of them.

### Installation
1. Download `HealthBarTextForever-v1.14.zip`.
2. Extract it into `World of Warcraft/<game version>/Interface/AddOns/`.
3. Restart the game and enable the addon.

💬 **Found a bug or have an idea?** Report it on [GitHub Issues](https://github.com/Pirson-s-Addons/HealthBarTextForever/issues) or join the [Discord](https://discord.gg/BM3hXNZXTh).

---
## v1.14 (Español)

### ✨ Nuevo
- **Tamaño de fuente:** cada barra de cada marco tiene un control «Tamaño de fuente» bajo su fuente, de -4 a +10 sobre el tamaño por defecto. Se abre con /htf.

### 🐛 Arreglos
- **BetterBlizzFrames:** el texto de vida ya no se oculta en los marcos de objetivo y foco cuando BetterBlizzFrames dibuja sus propias barras de vida. Ahora se ve encima de ellas.

### Instalación
1. Descarga `HealthBarTextForever-v1.14.zip`.
2. Extráelo en `World of Warcraft/<versión del juego>/Interface/AddOns/`.
3. Reinicia el juego y activa el addon.

💬 **¿Encontraste un error o tienes una idea?** Repórtalo en [GitHub Issues](https://github.com/Pirson-s-Addons/HealthBarTextForever/issues) o únete al [Discord](https://discord.gg/BM3hXNZXTh).

---
**Autor**: Pirson
GitHub: https://github.com/Pirson-s-Addons
Discord: https://discord.gg/BM3hXNZXTh
```

## Rules

- English block, a `---` line, the Spanish block with the same sections and the same bullets in the same order,
  a `---` line, and the author footer exactly as above.
- Each block: `## <tag>` (`## <tag> (Español)`), an optional heads-up, the change sections that have something,
  the Installation section, and the 💬 line last.
- Change sections, in this order, only the ones that apply:

| English | Español | What goes in |
|---|---|---|
| ✨ New | ✨ Nuevo | features that did not exist, a newly supported client |
| 🔄 Changes and improvements | 🔄 Cambios y mejoras | an existing feature works differently or better; packaging-only releases (`- **Packaging:** update.`) |
| 🐛 Fixes | 🐛 Arreglos | something that was broken now works |
| 🗑️ Removed | 🗑️ Eliminado | what was taken out, why, and what replaces it |
| 🌐 Translations and credits | 🌐 Traducciones y créditos | new or updated languages, thanks to who reported or helped |
| 🛠️ For developers | 🛠️ Para desarrolladores | API, events, function signatures (addons with an API only) |

- Bullets: `- **Title:** what changes for the player.` One line each. In 🛠️ the bold title is optional.
- Installation: three numbered steps; step 1 names the ZIP the release attaches, `<addon folder>-<tag>.zip`.
  In step 2 put the client folder (`_retail_`, `_classic_era_`, `_forever_`…) when the addon runs on one client only.
- Heads-up, only when the version resets saved settings, changes a /command or needs a /reload, right under the `##` line:
  `> ⚠️ **Heads-up:** ...` / `> ⚠️ **Aviso:** ...`
- No date or client list: GitHub, CurseForge and Wago show both. No images.
- Write for players: what they see in game and how to reach it (/command, option name), not the code.

If the check fails, nothing is uploaded: edit the release notes on GitHub, then run the addon's Release
workflow by hand with the tag and "all".
