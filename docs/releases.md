# Releases

## Version 0.1.0a4

This release makes `MarkdownEditor` usable as the one text editor of an
application, from short comments to long documents:

- **Themes**: the new `theme` parameter (`'auto'` by default) follows
  panel-material-ui's light and dark palettes, font and corner radius, or
  Panel's design otherwise; `'light'` and `'dark'` force a palette. Every part of
  the editor, including the vendored EasyMDE styles, now reads well in dark mode.
- **Compact mode**: `compact=True` gives a toolbar-free input that grows with its
  content between `min_rows` and `max_rows`.
- **Key hooks**: `shortcuts` binds keys such as `Mod-Enter` or `Escape` to names
  handled in Python with `on_key`; `slash_menu` and `on_slash` report a `/` typed
  at the start of an empty line with the caret position; `focus()`, `blur()` and
  the read-only `focused` parameter manage keyboard focus.
- **Lazy mounting**: `lazy=True` shows the markdown as plain text until the
  editor is first used, which halves what 30 editors add to a page load.
- Focused editors draw a focus ring in the primary color.
