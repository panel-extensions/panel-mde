"""
A report made of many markdown cells plus a comment box, showing the options
meant for applications with many editors on one page:

- every cell is `lazy`, so it is plain text until clicked,
- the comment box is `compact` and posts on Cmd/Ctrl+Enter,
- typing `/` on an empty line in a cell opens a menu of blocks to insert,
- the dark/light toggle in the header restyles every editor.

    panel serve examples/apps/report.py --dev
"""

import panel as pn
import panel_material_ui as pmui

from panel_mde import MarkdownEditor

pn.extension()

BLOCKS = {
    "Heading": "## Heading",
    "Bullet list": "- First\n- Second",
    "Task list": "- [ ] To do",
    "Table": "| Column | Value |\n| ------ | ----- |\n| a | 1 |",
    "Quote": "> Quote",
}

SECTIONS = [
    f"## Region {i}\n\nOutput grew **{3 + i}%** quarter on quarter.\n\n- Capacity factor `0.{30 + i}`\n- [ ] Review with ops"
    for i in range(1, 31)
]

menu = pmui.MenuList(items=[{"label": label} for label in BLOCKS], visible=False, width=200)
menu_target = {"editor": None, "line": 0}


def open_menu(editor, event):
    menu_target.update(editor=editor, line=event.line)
    menu.visible = True


def insert_block(event):
    editor, line = menu_target["editor"], menu_target["line"]
    if event.new is None:
        return
    menu.visible = False
    menu.value = None
    if editor is None:
        return
    lines = editor.value.split("\n")
    lines[line] = BLOCKS[event.new["label"]]
    editor.value = "\n".join(lines)
    editor.focus()


menu.param.watch(insert_block, "value")


def cell(text):
    editor = MarkdownEditor(
        value=text, lazy=True, compact=True, max_rows=None, slash_menu=True,
        shortcuts={"Escape": "exit"}, sizing_mode="stretch_width",
    )
    editor.on_key("exit", lambda event: editor.blur())
    editor.on_slash(lambda event: open_menu(editor, event))
    return editor


comments = pmui.Column(sizing_mode="stretch_width")
comment_box = MarkdownEditor(
    compact=True, placeholder="Add a comment... (Cmd/Ctrl+Enter to post)", max_rows=6,
    shortcuts={"Mod-Enter": "submit"}, sizing_mode="stretch_width",
)


@comment_box.on_key("submit")
def post(event):
    if event.value.strip():
        comments.append(pmui.Paper(pn.pane.Markdown(event.value), margin=(0, 0, 8, 0), sizing_mode="stretch_width"))
        comment_box.value = ""


pmui.Page(
    title="Quarterly report",
    main=[
        pmui.Row(
            pmui.Column(*(cell(text) for text in SECTIONS), sizing_mode="stretch_width"),
            pmui.Column(menu, pmui.Typography("Comments", variant="h6"), comments, comment_box, width=360),
            sizing_mode="stretch_width",
        )
    ],
).servable()
