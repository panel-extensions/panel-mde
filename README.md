# panel-mde

[![CI](https://img.shields.io/github/actions/workflow/status/panel-extensions/panel-mde/test.yml?style=flat-square&branch=main)](https://github.com/panel-extensions/panel-mde/actions/workflows/test.yml)
[![conda-forge](https://img.shields.io/conda/vn/conda-forge/panel-mde?logoColor=white&logo=conda-forge&style=flat-square)](https://prefix.dev/channels/conda-forge/packages/panel-mde)
[![pypi-version](https://img.shields.io/pypi/v/panel-mde.svg?logo=pypi&logoColor=white&style=flat-square)](https://pypi.org/project/panel-mde)
[![python-version](https://img.shields.io/pypi/pyversions/panel-mde?logoColor=white&logo=python&style=flat-square)](https://pypi.org/project/panel-mde)

A rich text editor for [Panel](https://panel.holoviz.org) whose value **is** markdown, powered by [EasyMDE](https://github.com/Ionaru/easy-markdown-editor).

`pn.widgets.TextEditor` is Quill-based and gives you HTML, with no way to write a table. `MarkdownEditor` reads and writes markdown source instead, so the editor, the rendered output and anything else that touches the text all agree on one format.

## Features

- **Markdown in, markdown out** - `value` is the markdown source, synced on every keystroke
- **A toolbar with tables** - bold, italic, headings, lists, links, images, tables, undo/redo and more
- **Caret-safe programmatic writes** - appending to `value` from Python keeps the caret, selection, scroll position and undo history intact
- **Paste and drop uploads** - hand pasted or dropped files to a Python handler, return a URL and it lands in the document as an image, a media tag or a link
- **Live preview** - optional, rendered by Panel's own markdown-it pane so it matches every other markdown surface in your app, with a draggable divider
- **Self-contained** - the script, stylesheet and icons ship with the package, so nothing is fetched from a third-party CDN at runtime
- **Works in shadow roots and dialogs** - inline SVG icons need no `@font-face`, and the editor re-measures itself when it is attached after render
- **Light and dark themes** - follows panel-material-ui's palette, font and corner radius, or Panel's design otherwise, or a forced `theme="light"`/`"dark"`
- **Compact mode** - a toolbar-free input for comments that grows with its content between `min_rows` and `max_rows`
- **Key hooks** - bind keys such as `Mod-Enter` or `Escape` to Python callbacks, catch `/` on an empty line for a block menu, and `focus()`/`blur()` from Python
- **Lazy mounting** - `lazy=True` shows the text until first use, so a page with dozens of editors loads in about half the time

## Installation

Install via pip:

```bash
pip install panel-mde
```

Or via conda:

```bash
conda install -c conda-forge panel-mde
```

## Quick Start

```python
import panel as pn
from panel_mde import MarkdownEditor

pn.extension()

editor = MarkdownEditor(
    value="# Sprint notes\n\nMarkdown **in**, markdown **out**.",
    preview=True,
    status_bar=True,
    sizing_mode="stretch_width",
    height=430,
)

editor.servable()
```

![Quick Start Example](https://raw.githubusercontent.com/panel-extensions/panel-mde/main/docs/assets/images/quick-start.png)

## Usage Examples

### Two-way value sync

`value` updates on every keystroke, so a watcher (or a reactive expression) sees the text as it is typed:

```python
import panel as pn
from panel_mde import MarkdownEditor

pn.extension()

editor = MarkdownEditor(value="# Title", height=300)
words = pn.pane.Markdown(editor.param.value.rx.pipe(lambda md: f"{len(md.split())} words"))

pn.Row(editor, words).servable()
```

Pass `on_keyup=False` to defer `value` until the editor loses focus or the user presses <kbd>Ctrl</kbd>/<kbd>Cmd</kbd>+<kbd>Enter</kbd>, the same contract as `pn.widgets.TextInput`. `value_input` always tracks the live text.

### Appending while the user types

Writing `value` from Python applies the smallest edit that produces the new text, so an append from an upload flow does not disturb the person editing:

```python
import panel as pn
from panel_mde import MarkdownEditor

pn.extension()

editor = MarkdownEditor(value="# Trip report\n\nWe left early.", height=300)
upload = pn.widgets.FileInput(accept=".png,.jpg")


def add_image(event):
    url = store(event.new)  # your own storage
    editor.value += f"\n\n![{upload.filename}]({url})\n"


upload.param.watch(add_image, "value")

pn.Row(editor, upload).servable()
```

The caret stays where it was, a selection survives, the view does not scroll and undo still walks back through what the user typed.

### Pasting and dropping files

An `upload_handler` receives every file pasted or dropped into the editor, stores it wherever you like and returns the URL it is served from:

```python
from pathlib import Path

import panel as pn

from panel_mde import MarkdownEditor

pn.extension()

MEDIA = Path("media")
MEDIA.mkdir(exist_ok=True)


def store(file):
    # file.name, file.mime_type, file.size and file.data (bytes)
    (MEDIA / file.name).write_bytes(file.data)
    return f"/media/{file.name}"


editor = MarkdownEditor(
    upload_handler=store,
    accepted_filetypes=["image/*", "video/*", "audio/*"],
    height=400,
)

pn.serve(editor, static_dirs={"media": str(MEDIA)})
```

The URL is formatted by the type of the file: `![name](url)` for an image, `<video src="url" controls></video>` or `<audio src="url" controls></audio>` for media, and `[name](url)` for anything else. Return a markdown or HTML snippet instead to control the insertion yourself, or `None` to reject the file. The handler may be a coroutine function, and `value` only changes once it returns: until then the editor marks the spot the file will land in, and the marker follows the text the user keeps typing.

`accepted_filetypes` and `max_upload_size` (10MB by default) are applied in the browser and re-applied on the server, so a rejected file never reaches the handler.

### Choosing the toolbar

```python
from panel_mde import MarkdownEditor

MarkdownEditor(
    toolbar=["bold", "italic", "heading", "|",
             "unordered-list", "ordered-list", "table", "|",
             "link", "image", "|", "undo", "redo"],
)
```

`toolbar=True` renders the set above, `toolbar=False` hides the toolbar, and `"|"` inserts a separator. `panel_mde.TOOLBAR_ACTIONS` lists every available action:

`bold`, `italic`, `strikethrough`, `heading`, `heading-smaller`, `heading-bigger`, `heading-1`, `heading-2`, `heading-3`, `code`, `quote`, `unordered-list`, `ordered-list`, `check-list`, `clean-block`, `link`, `image`, `table`, `horizontal-rule`, `undo`, `redo`, `preview`.

An unknown action raises `ValueError` rather than silently disappearing.

### Live preview

```python
from panel_mde import MarkdownEditor

MarkdownEditor(value="# Title", preview=True, preview_location="bottom", height=500)
```

The editor and the preview split the space evenly, and the divider between them can be dragged to give either side more room (double-click resets it). The preview renders through `pn.pane.Markdown`, so it uses markdown-it with your app's own extensions. EasyMDE's bundled marked.js preview is never used, because it renders subtly differently from every other markdown surface in a Panel app. Add `"preview"` to the toolbar to let the user toggle it, or restyle it by assigning your own pane to `preview_pane`.

### Theming

The default `theme="auto"` follows the surrounding design. Inside panel-material-ui components the editor uses the MUI palette (text, paper background, divider, primary color), the font and the corner radius, so it switches with the app's light/dark toggle; elsewhere it uses Panel's design variables. `theme="light"` and `theme="dark"` pin a built-in palette. `light` keeps the primary color from the design, while `dark` takes it only from panel-material-ui and otherwise uses its own lighter blue.

```python
import panel_material_ui as pmui
from panel_mde import MarkdownEditor

pmui.Page(main=[MarkdownEditor(value="# Notes")], dark_theme=True).servable()
```

Every color comes from a `--pnmde-*` CSS variable (`--pnmde-surface`, `--pnmde-on-surface`, `--pnmde-border`, `--pnmde-primary`, `--pnmde-radius`, `--pnmde-editor-font`), so a stylesheet can restyle the editor without overriding EasyMDE's rules.

### Compact inputs

`compact=True` turns the editor into a comment box: no toolbar (unless `toolbar` is an explicit list), no preview (and no status bar unless `status_bar=True`), the body font, and a height that grows with the content from `min_rows` to `max_rows` lines before it scrolls.

```python
comment = MarkdownEditor(compact=True, placeholder="Add a comment...", max_rows=6)
```

### Key bindings and the block menu

`shortcuts` binds keys to names; pressing one commits `value` and calls the callbacks registered with `on_key` instead of the key's default action. `Mod` is Cmd on macOS and Ctrl elsewhere.

```python
comment = MarkdownEditor(
    compact=True,
    shortcuts={"Mod-Enter": "submit", "Escape": "exit", "Shift-Enter": "run"},
    slash_menu=True,
)

comment.on_key("submit", lambda event: post(event.value))
comment.on_key("exit", lambda event: comment.blur())
comment.on_slash(lambda event: open_block_menu(event.left, event.bottom))
```

With `slash_menu=True`, typing `/` at the start of an empty line calls the `on_slash` callbacks with the caret's line, column and pixel position relative to the editor, so the app can open a menu right below it. `focus()` and `blur()` move keyboard focus from Python, and the read-only `focused` parameter tracks it.

### Many editors on one page

Each editor is a CodeMirror instance, which is cheap but not free. With `lazy=True` the editor shows its markdown source as plain text, in the same box and font, and only creates CodeMirror when it is clicked, tabbed into or focused from Python; the toolbar and status bar appear at that point. On a page with 30 editors this cuts the time the editors add to the page load from about 165ms to 65ms, their JS heap from 3.6MB to 1.7MB and their DOM nodes from about 5,500 to 850 (see `scripts/bench_mount.py` and the docs for the numbers).

```python
cells = [MarkdownEditor(value=text, lazy=True, compact=True) for text in report_texts]
```

### Inside a dialog

CodeMirror measures a detached element as zero-size, which is why some editors come up blank inside a dialog. `MarkdownEditor` re-measures on render, layout and resize, so it needs no help from the surrounding app:

```python
import panel as pn
from panel_mde import MarkdownEditor

pn.extension()

editor = MarkdownEditor(value="# Notes", height=300)
card = pn.Card(editor, title="Notes", collapsed=True)

card.servable()
```

## API Reference

### MarkdownEditor

| Parameter | Type | Default | Description |
| --------- | ---- | ------- | ----------- |
| `value` | str | `""` | The markdown source. Updates per keystroke unless `on_keyup` is disabled |
| `value_input` | str | `""` | The markdown source, always updated per keystroke |
| `on_keyup` | bool | `True` | Whether `value` updates per keystroke or on blur |
| `upload_handler` | callable | `None` | Called with an `UploadedFile` when a file is pasted or dropped; returns a URL, a snippet or `None` |
| `accepted_filetypes` | list | `[]` | MIME types, wildcards or extensions an upload accepts; empty accepts everything |
| `max_upload_size` | int | `10_000_000` | Largest pasted or dropped file in bytes; `None` disables the check |
| `toolbar` | bool \| list | `True` | The formatting toolbar: `True`, `False` or a list of actions |
| `preview` | bool | `False` | Show the live preview |
| `preview_location` | str | `"right"` | `"right"` or `"bottom"` |
| `preview_pane` | Markdown | `None` | The pane rendering the preview, created on demand |
| `theme` | str | `"auto"` | `"auto"` follows panel-material-ui or Panel's design; `"light"` or `"dark"` force a palette |
| `compact` | bool | `False` | Compact input: no default toolbar, no preview, grows between `min_rows` and `max_rows` |
| `min_rows` | int | `1` | Lines shown when empty in compact mode |
| `max_rows` | int | `10` | Lines a compact editor grows to before scrolling; `None` for no limit |
| `shortcuts` | dict | `{}` | Key bindings mapping keys (`"Mod-Enter"`) to names handled with `on_key` |
| `slash_menu` | bool | `False` | Report a `/` typed at the start of an empty line to `on_slash` callbacks |
| `focused` | bool | `False` | Read-only; whether the editor has keyboard focus |
| `lazy` | bool | `False` | Show plain text until first use and create the editor then |
| `autofocus` | bool | `False` | Focus the editor on initial render |
| `disabled` | bool | `False` | Make the editor read-only |
| `placeholder` | str | `""` | Text shown while the editor is empty |
| `line_numbers` | bool | `False` | Show line numbers in the gutter |
| `line_wrapping` | bool | `True` | Wrap long lines instead of scrolling horizontally |
| `indent_with_tabs` | bool | `False` | Indent with a tab character rather than spaces |
| `tab_size` | int | `2` | Spaces per indent level |
| `spellcheck` | bool | `True` | Use the browser's native spell checker |
| `status_bar` | bool | `False` | Show the line, word and cursor counts |
| `unordered_list_style` | str | `"-"` | Bullet marker: `"-"`, `"*"` or `"+"` |

Methods: `on_key(name, callback)` and `on_slash(callback)` register callbacks receiving a `KeyEvent` (`name`, `key`, `value`, `line`, `ch`) or a `SlashEvent` (`line`, `ch`, `left`, `top`, `bottom`), sync or async; `focus()` and `blur()` move keyboard focus.

## Assets

Everything the editor needs is served by the Panel server itself. The EasyMDE bundle is compiled into the package, its stylesheet is vendored, and the toolbar icons are inline SVG. EasyMDE's two runtime downloads are both disabled: the Font Awesome icon font (replaced by the inline SVG) and the spell-check dictionaries (replaced by the browser's own checker). Inline SVG inherits `currentColor`, so the icons also render correctly inside the shadow root Panel gives every component, with no document-level `@font-face` registration.

## Development

This project is managed by [pixi](https://pixi.sh).

### Setup

```bash
git clone https://github.com/panel-extensions/panel-mde
cd panel-mde

pixi run pre-commit-install
pixi run postinstall
pixi run compile
pixi run test
```

### Compiling the bundle

The ESM in `src/panel_mde/models/` imports EasyMDE, which `panel compile` bundles into `src/panel_mde/dist/`:

```bash
pixi run compile        # one-off build
pixi run compile-dev    # rebuild on change
```

The vendored EasyMDE stylesheet is generated from the pinned npm version, with its `@font-face` rules and icon-font references stripped:

```bash
pixi run vendor-css
```

### Testing

```bash
pixi run test                        # unit tests
pixi run -e test-ui test-ui          # Playwright UI tests
```

### Examples

```bash
panel serve examples/apps/notes.py examples/apps/uploads.py \
    --static-dirs media=examples/apps/media --dev
```

`uploads.py` stores what you paste or drop in `examples/apps/media`, which is why it needs the static directory.

### Documentation

The documentation is built with [Zensical](https://zensical.org):

```bash
pixi run -e docs docs-serve    # live-reloading preview
pixi run -e docs docs-build    # build into builtdocs/
```

### Pre-commit

Before committing the first time please install `pre-commit`:

```bash
pip install pre-commit
pre-commit install
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

See LICENSE file for details.
