# method-figure: a Claude skill for clean methods figures

A [Claude skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for designing and drawing methods, pipeline and study-overview figures for papers and theses. Each figure has numbered stage panels, simple drawn icons, very short captions and arrows. It's easy on the eyes and readable at journal size.

![Example figure](method-figure/assets/example.png)

The skill gives Claude two things:
- **The design rules:** 3–4 words per caption, "A vs B" for compared alternatives, drawn icons instead of text, one calm color per stage, no implementation details in the panels, and more. Each rule says why, so Claude can apply it to new cases.
- **A drawing template:** a matplotlib script that turns a short JSON spec into a figure. It exports a 300-dpi PNG, a vector PDF and an SVG whose text you can still edit.

## Install

**Claude Code**, for all your projects. Copy the `method-figure` folder into your skills folder:

```bash
git clone https://github.com/LittleRedRidingHood73/method-figure-skill.git
cp -r method-figure-skill/method-figure ~/.claude/skills/
```

On Windows (PowerShell):
```powershell
git clone https://github.com/LittleRedRidingHood73/method-figure-skill.git
Copy-Item -Recurse method-figure-skill\method-figure "$env:USERPROFILE\.claude\skills\"
```

**Claude Code**, for one project only: copy the folder into that project's `.claude/skills/` instead.

**Claude.ai or the Claude desktop app:** zip the `method-figure` folder and upload the zip under **Settings → Capabilities → Skills**.

Start a new session afterwards; skills are loaded when a session starts.

## Use

Just ask, for example:

- "Make a methods figure for my paper. Here's my Methods section: …"
- "This pipeline figure is too cluttered, can you clean it up?"
- "Draw a 4-panel study overview: recruitment, data processing, modeling, evaluation."

Claude proposes the panels and captions first, then draws the figure and shows it to you.

You can also run the template yourself. It needs Python with matplotlib:

```bash
python method-figure/scripts/method_figure.py method-figure/assets/example_spec.json figures
```

The spec format and the full icon list are in [`method-figure/references/spec.md`](method-figure/references/spec.md).

## What's inside

```
method-figure/
├── SKILL.md                 the workflow and design rules Claude follows
├── scripts/method_figure.py the JSON-driven drawing template and icon library
├── references/spec.md       the spec format and every icon
└── assets/
    ├── example_spec.json    a complete 6-panel example
    └── example.png          its output
```

All icons are drawn from basic shapes, so the figures contain no third-party images or icon fonts.

## License

MIT. See [LICENSE](LICENSE).
