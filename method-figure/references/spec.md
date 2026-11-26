# Spec format for `scripts/method_figure.py`

The script draws one figure from a JSON file. `assets/example_spec.json` is a complete example; `assets/example.png` is its output.

## Top level

| Key | Default | Meaning |
|---|---|---|
| `name` | `"fig_method"` | Output file name, without extension. |
| `columns` | `min(3, number of panels)` | Panels per row. Width: 3 columns = 7.2 in, 2 columns = 4.8 in. |
| `panels` | (required) | The stages, in reading order. |
| `palette` | – | Optional extra or replacement colors: `{"name": ["#light", "#mid", "#dark"]}`. |
| `font` | `"Arial"` | Font family. If it isn't installed, matplotlib warns and falls back to another font. |

Panels are placed in a **snake**: the first row left to right, the next row right to left, and so on. Arrows between consecutive panels are added automatically.

## Panel

| Key | Meaning |
|---|---|
| `title` | Panel title, 1–3 words. |
| `color` | One of `green`, `purple`, `orange`, `blue`, `gray`, `teal`, `rose`, or a name from `palette`. Use the same color for stages of the same kind. |
| `captions` | 1–3 lines of 3–4 words each. |
| `icons` | Up to about 4 icons, placed left to right in equal slots. |
| `connect` | `true` draws small arrows between the icons, for a sub-flow inside the panel. |

## Icon

Every icon takes these keys:

| Key | Meaning |
|---|---|
| `icon` | The icon type (see the table below). |
| `label` | A small word or two under the icon. Optional. |
| `width` | The slot's relative width (default 1). Give wide icons more, e.g. 1.4. |
| `size` | Drawing size in units (a panel is 42 units wide). The default fits the slot, up to 10.5. |
| `arrow_after` | `false` to skip the arrow after this icon when `connect` is on. |

Icon types and their own keys:

| `icon` | Shows | Own keys |
|---|---|---|
| `folders` | Data sources | `labels`: up to 3 names, written on the folders |
| `database` | A dataset or a store of records | – |
| `funnel` | Filtering, cleaning, selection | – |
| `image` | One image | `sparkle`: `true` adds a star, for an enhanced image |
| `images` | A stack of images: an image dataset | – |
| `image_pair` | Two versions of an image (plain and enhanced), with labels on the right | `labels`: two words. Give it `width` about 1.4. |
| `document` | A protocol, report or text data | – |
| `person` | Participants, annotators, clinicians | – |
| `gear` | A processing step or configuration | – |
| `model_list` | Named models in rounded boxes | `names`: up to 5. Give it `width` about 1.6. |
| `layers` | A neural network as a layer stack | `frozen`: `true` makes it gray with a snowflake (a frozen backbone, only the top layer trained) |
| `block` | A dense full-precision block | `inner`: the text on it, e.g. `"FP32"` |
| `chip` | A microchip: a compact or quantized model, or hardware | `inner`: the text on it, e.g. `"INT8"` |
| `words` | Stacked bold words, e.g. the alternatives compared | `words`: up to 4 |
| `monitor` | A computer or device | `scale`: about 0.85, 1.0, 1.15 for growing devices; `screen`: optional text on the screen |
| `target` | Accuracy: how often the model hits | – |
| `stopwatch` | Time, latency | – |
| `ram` | Memory use | Give it `width` about 1.2. |
| `barchart` | Scores or results | – |

## Adding an icon

Write a function `ic_<name>(cx, cy, s, c, **_)` in `scripts/method_figure.py`. It draws the icon centered at `(cx, cy)`, about `s` × `s` units in size. `c` is the panel's colors (light, mid, dark). Use the `rbox`, `line`, `text` and `arrow` helpers and matplotlib patches. The function is picked up automatically as `"icon": "<name>"`. Keep the same line widths (0.6–0.9) and use only the panel's colors, so the new icon matches the rest.
