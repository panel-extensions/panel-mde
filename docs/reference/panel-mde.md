# MarkdownEditor

A rich text editor whose value **is** markdown source. Formatting comes from a
toolbar, but nothing is ever converted to HTML behind your back, so what you
store is the same markdown you would have typed by hand.

```python
import panel as pn

from panel_mde import MarkdownEditor

pn.extension()

editor = MarkdownEditor(
    value="# Hello\n\nStart typing...",
    height=400,
)
editor.servable()
```

## Value

`value` holds the markdown source and updates on every keystroke, so a watcher
fires as the user types:

```python
editor.param.watch(lambda event: print(event.new), "value")
```

Set `on_keyup=False` to defer `value` until the editor loses focus or the user
presses <kbd>Ctrl</kbd>/<kbd>Cmd</kbd>+<kbd>Enter</kbd>, matching
`pn.widgets.TextInput`. `value_input` always tracks the live text regardless.

Writing `value` from Python applies the smallest edit that produces the new
text, so the caret, the selection, the scroll position and the undo history all
survive. That makes it safe to append to the document while the user is typing
in it:

```python
def add_image(event):
    editor.value += f"\n\n![{upload.filename}]({store(upload.value)})\n"

upload.param.watch(add_image, "value")
```

## Toolbar

`toolbar=True` (the default) shows a general-purpose set of actions. Pass a
list to choose your own, using `"|"` for a separator:

```python
MarkdownEditor(
    toolbar=["bold", "italic", "heading", "|",
             "unordered-list", "ordered-list", "table", "|",
             "link", "image", "|", "undo", "redo"],
)
```

`toolbar=False` hides it entirely. The available actions are:

| Action | Effect |
| ------ | ------ |
| `bold` | Wrap in `**` |
| `italic` | Wrap in `*` |
| `strikethrough` | Wrap in `~~` |
| `heading` | Step the heading level down |
| `heading-smaller` | Step the heading level down |
| `heading-bigger` | Step the heading level up |
| `heading-1`, `heading-2`, `heading-3` | Set a fixed heading level |
| `code` | Fenced code block |
| `quote` | Blockquote |
| `unordered-list` | Bullet list |
| `ordered-list` | Numbered list |
| `check-list` | Task list |
| `clean-block` | Strip block formatting |
| `link` | Insert `[](https://)` |
| `image` | Insert `![](https://)` |
| `table` | Insert a three-column table skeleton |
| `horizontal-rule` | Insert `-----` |
| `undo`, `redo` | Walk the edit history |
| `preview` | Toggle the `preview` parameter |

`TOOLBAR_ACTIONS` and `DEFAULT_TOOLBAR` are importable if you want to build a
toolbar programmatically. An unknown action raises `ValueError` at assignment
time rather than silently disappearing.

## Preview

`preview=True` shows a live rendering beside the editor (or below it with
`preview_location="bottom"`). The rendering goes through Panel's own
`pn.pane.Markdown`, which means it uses markdown-it with the same extensions as
every other markdown surface in your app, so the preview and the final render
agree. The pane is exposed as `preview_pane` if you want to restyle it.

```python
MarkdownEditor(value="# Title", preview=True, height=400)
```

Add `"preview"` to the toolbar to let the user toggle it.

The editor and the preview each take half of the space, however long the lines
in the document are, and the divider between them is draggable: pull it either
way to give one side more room, or double-click it to go back to an even split.
Because the split is a fraction of the component, it holds when the component is
resized. Dragging it in `preview_location="bottom"` needs the editor to have a
`height` or a height-stretching `sizing_mode`, since there is nothing to
redistribute when the component sizes itself from its content.

## Pasting and dropping files

Set an `upload_handler` and a file pasted or dropped into the editor is sent to
the server, stored by your own code and referenced in the document:

```python
from pathlib import Path

import panel as pn

from panel_mde import MarkdownEditor

MEDIA = Path("media")


def store(file):
    (MEDIA / file.name).write_bytes(file.data)
    return f"/media/{file.name}"


editor = MarkdownEditor(upload_handler=store, accepted_filetypes=["image/*", "video/*"])
pn.serve(editor, static_dirs={"media": str(MEDIA)})
```

The handler is called with an [`UploadedFile`](#panel_mde.UploadedFile) holding
the name, MIME type, size and bytes of the file, and it may be a coroutine
function if storing is slow. Whatever it returns decides what is inserted:

| Returned | Inserted |
| -------- | -------- |
| A URL for an `image/*` file | `![name](url)` |
| A URL for a `video/*` file | `<video src="url" controls></video>` |
| A URL for an `audio/*` file | `<audio src="url" controls></audio>` |
| A URL for anything else | `[name](url)` |
| A markdown or HTML snippet | The snippet, untouched |
| `None` | Nothing; the file is rejected |

A result counts as a snippet, rather than a URL, when it contains whitespace or
starts with `!`, `[` or `<`, so returning something like
`'<img src="/media/photo.png" width="300">'` gives you full control of the
markup. Media is inserted as HTML because markdown has no syntax for video or
audio; Panel's Markdown pane renders it, so the preview shows the player too.

`value` does not change until the handler returns. In the meantime the editor
marks the spot the file will land in, and that marker follows the text the user
keeps typing, so the insertion happens where the file was dropped rather than
wherever the caret has since moved.

`accepted_filetypes` restricts what may be uploaded, as MIME types
(`'image/png'`), MIME type wildcards (`'image/*'`) or extensions (`'.png'`);
anything else is rejected in the browser without being sent. `max_upload_size`
caps a single file at 10MB by default. Each file crosses the websocket in one
message, so raising the cap above the server's `--websocket-max-message-size`
(20MB by default) means raising both.

Rejections and exceptions are reported in place, on the marker, and an
exception in the handler is also logged by the server.

## Themes

`theme` is `'auto'` by default, which follows the surrounding design:

- Inside panel-material-ui components (a `Page`, `Container`, `Paper`, `Card`
  and so on) the editor reads the MUI CSS variables those components define:
  `--mui-palette-text-primary`, `--mui-palette-background-paper`,
  `--mui-palette-divider`, `--mui-palette-primary-main` and
  `--mui-shape-borderRadius`, and the font panel-material-ui publishes as
  `--bokeh-base-font`. Toggling the app between light and dark restyles the
  editor with it.
- Elsewhere it falls back to Panel's design variables
  (`--panel-on-surface-color`, `--panel-surface-color`, `--panel-border-color`,
  `--panel-primary-color`).

The editor, toolbar, status bar, dropdowns, gutter, cursor, selection and the
markdown syntax colors are all derived from those few values, so a dark design
gives a dark editor without a second stylesheet. When the resolved text color is
light the editor also switches `color-scheme` to `dark`, which makes native
scrollbars dark too.

![The full, compact and lazy editors in panel-material-ui's light theme](../assets/images/editor-light.png)

![The same editors in panel-material-ui's dark theme](../assets/images/editor-dark.png)

`theme='light'` and `theme='dark'` pin a built-in palette instead. `'light'`
keeps the primary color from the design; `'dark'` takes it only from
panel-material-ui and otherwise uses its own lighter blue, since Panel's default
primary is too dark on the dark background:

```python
MarkdownEditor(value="# Always dark", theme="dark")
```

To restyle the editor, override its tokens in a stylesheet rather than
EasyMDE's rules:

```python
MarkdownEditor(stylesheets=[":host { --pnmde-radius: 12px; --pnmde-editor-font: Georgia, serif; }"])
```

| Token | Used for |
| --- | --- |
| `--pnmde-on-surface` | Text, cursor and toolbar icons |
| `--pnmde-surface` | Editor, toolbar and preview background |
| `--pnmde-border` | Borders, separators and the splitter |
| `--pnmde-primary` | Selection, focus ring and active toolbar buttons |
| `--pnmde-radius` | Corner radius |
| `--pnmde-editor-font` | The editing font (monospace, the body font in compact mode) |
| `--pnmde-font-size` | The editing font size |

## Compact mode

`compact=True` is meant for short inputs such as comments and chat messages:

```python
comment = MarkdownEditor(compact=True, placeholder="Add a comment...", min_rows=1, max_rows=6)
```

A compact editor has no toolbar unless `toolbar` is an explicit list of actions
(`toolbar=['bold', 'italic', 'link']` gives a minimal one), never shows the
preview pane, uses the body font, and grows with its content: it starts at
`min_rows` lines and scrolls once it reaches `max_rows` (`None` lets it grow
without limit). The status bar stays off unless `status_bar=True`.

## Key bindings

`shortcuts` maps keys to names. A bound key no longer does what it does by
default; instead the editor commits `value` and calls every callback registered
for that name with `on_key`:

```python
editor = MarkdownEditor(
    compact=True,
    shortcuts={"Mod-Enter": "submit", "Escape": "exit", "Shift-Enter": "run"},
)

@editor.on_key("submit")  # also usable as editor.on_key("submit", callback)
def submit(event):
    ...
```

Keys use CodeMirror's names: modifiers `Shift-`, `Ctrl-`, `Alt-` and `Cmd-`, and
keys such as `Enter`, `Esc`, `Tab`, `Up` or a single character. `Mod-` means
Cmd on macOS and Ctrl elsewhere, and the DOM names `Escape` and `ArrowUp` etc.
are accepted too. Keys you do not bind keep their default, so Enter still inserts
a newline (and continues a list) unless you bind it.

Callbacks receive a `KeyEvent` with the bound `name`, the `key` as declared, the
`value` at the time of the key press and the caret's `line` and `ch`. They may be
coroutine functions. `value` is already committed when they run, even with
`on_keyup=False`.

`shortcuts` can be changed at any time; the bindings are swapped without
recreating the editor.

### The `/` block menu

With `slash_menu=True`, typing `/` at the start of an empty line calls the
callbacks registered with `on_slash`. The `/` is inserted as usual, and the
`SlashEvent` carries the caret's `line` and `ch` (just after the `/`) and its
`left`, `top` and `bottom` in pixels relative to the editor component, so a
menu can be placed right below it:

```python
editor = MarkdownEditor(slash_menu=True)

@editor.on_slash
def open_menu(event):
    menu.styles = {"position": "absolute", "left": f"{event.left}px", "top": f"{event.bottom}px"}
    menu.visible = True
```

### Focus

`focus()` and `blur()` move keyboard focus from Python, and the read-only
`focused` parameter reports whether the editor has it, e.g. to show the
toolbar of the cell being edited:

```python
editor.focus()
editor.param.watch(lambda event: print("editing" if event.new else "done"), "focused")
```

## Many editors on one page

A report with dozens of text cells means dozens of CodeMirror instances. Each
one is cheap but measures its layout, builds a few hundred DOM nodes and
registers its event handlers on creation. With `lazy=True` the editor instead
shows its markdown source as plain text in the same box, font and spacing, and
only creates CodeMirror when it is first clicked (placing the caret where the
click landed), tabbed into or focused with `focus()`. The text does not move
when that happens; the toolbar and status bar, if any, appear at that point.
Once created the editor stays.

Measured with `scripts/bench_mount.py` on a page of 30 editors holding seven
lines of markdown each (headless Chromium on an M-series Mac, median of 7
loads; the times include loading the page itself):

| Configuration | Ready (ms) | JS heap (MB) | DOM nodes |
| --- | ---: | ---: | ---: |
| No editors | 67 | 8.1 | 132 |
| 30 editors | 231 | 11.7 | 5,668 |
| 30 compact editors | 207 | 11.6 | 4,168 |
| 30 lazy editors | 131 | 9.8 | 978 |
| 30 lazy compact editors | 136 | 9.8 | 978 |

So each eager editor costs about 5.5ms, 0.12MB of heap and 185 DOM nodes, and a
lazy one about 2ms, 0.06MB and 28 nodes, most of which is the Bokeh model and
Panel's component wrapper that every widget has. The 360KB bundle is loaded
once per page either way. Activating a lazy editor costs the same as creating an
eager one, but only for the editor being used.

## Assets

Everything the editor needs, including the toolbar icons, ships inside the
package and is served by the Panel server itself. No stylesheet, script, icon
font or spell-check dictionary is fetched from a third-party CDN at runtime.
Toolbar icons are inline SVG that inherit `currentColor`, which also means they
render correctly inside the shadow root Panel gives every component, with no
document-level `@font-face` registration.

Spell checking uses the browser's own checker and can be turned off with
`spellcheck=False`.

## Sizing

Without an explicit `height` or `sizing_mode` the editor takes an intrinsic
height of roughly 240px and grows with its content. Give it a `height` or a
height-stretching `sizing_mode` and it fills that box and scrolls instead.

The editor re-measures itself whenever the component is laid out or resized, so
it also works when it is rendered detached and attached later, as happens
inside a dialog or an initially collapsed card.

## API

::: panel_mde.MarkdownEditor
    options:
        show_root_heading: false
        members: false

::: panel_mde.UploadedFile

::: panel_mde.KeyEvent

::: panel_mde.SlashEvent
