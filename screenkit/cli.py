import typer  # type: ignore
from screenkit import screenshot, ssgui, capture_on_paused


app = typer.Typer(
    add_completion=False,
    context_settings=dict(help_option_names=['-h', '--help']),
    help='ScreenKit CLI — manage and explore screen utilities.',
)
app.add_typer(screenshot.app, name='screenshot')
app.add_typer(capture_on_paused.app, name='capture-on-paused')
app.add_typer(ssgui.app, name='gui-screenshot')


if __name__ == '__main__':
    app()
