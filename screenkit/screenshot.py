#! /Users/fengzi/miniconda3/bin/python

import os
import time
from enum import Enum
from pathlib import Path

import typer  # type: ignore
from loguru import logger as log  # type: ignore
from rich.logging import RichHandler  # type: ignore


app = typer.Typer(
    add_completion=False,
    context_settings={'help_option_names': ('-h', '--help')},
)


HOME = Path(os.getenv('HOME'))
SAVEDIR = HOME / 'Documents/Screenshots'


class Displays(str, Enum):
    Builtin = 'Builtin'
    Mi = 'Mi'
    Arzopa = 'Arzopa'


display_name_id = {'Builtin': 1, 'Mi': 2, 'Arzopa': 3}
display_id_name = {v: k for k, v in display_name_id.items()}


@app.command('list')
def list_display(
    verbose: int = typer.Option(0, '--verbose', '-v', count=True, help='Increase verbosity.'),
):
    """List displays ID and more infos.

    Run `system_profiler SPDisplaysDataType` to check displayer ID.
    Run `displayplacer list` to see more information about displayers.
    """
    os.system('system_profiler SPDisplaysDataType')
    if verbose:
        os.system('displayplacer list')


@app.callback()
def main(
    # fmt: off
    ctx: typer.Context,
    display: Displays = typer.Option(
        Displays.Arzopa, '-d', '--display',
        help='Specify the display name to capture.'
    ),
    display_id: int = typer.Option(
        0, '-D', '--display-id', min=0, max=3,
        help='Specify the display ID directly (overrides --display if it is not 0).'
    ),
    output_dir: Path = typer.Option(
        SAVEDIR, '-o', '--output-dir',
        help='Specify the output directory.',
    ),
    filename: str = typer.Option(
        None, '-f', '--filename',
        help='Specify the filename, use the timestamp if not given.',
    ),
    verbose: int = typer.Option(
        0, '--verbose', '-v', count=True,
        help='Increase verbosity (e.g., -v for debug info)',
    ),
    # fmt: on
):
    """
    Take a screenshot of the specified display.
    """
    # 如果指定了子命令，什么也不做（避免重复执行）
    if ctx.invoked_subcommand is not None:
        return

    # setup logging
    lvl = 'INFO' if verbose == 0 else 'DEBUG'
    log.remove()
    log.add(
        sink=RichHandler(markup=True, show_time=False, show_path=False),
        format='{message}',
        level=lvl,
    )

    # make sure the saving directory exists
    assert output_dir.is_dir(), f'{output_dir} may be not exist.'

    if filename is None:
        # 生成时间戳作为文件名
        timestamp = time.strftime('%Y-%m-%d at %H.%M.%S')
        filename = f'Screenshot {timestamp}.png'
    output_file = output_dir / filename

    # update display id and get its name
    display_id = display_id or display_name_id.get(display)
    display = display_id_name.get(display_id)

    # 使用screencapture命令截取屏幕
    cmd = f"screencapture -D {display_id} '{output_file}'"
    log.debug(f'Runing: {cmd}')
    os.system(cmd)

    log.info(f"Capture {display} to '{output_file}'")


if __name__ == '__main__':
    app()
