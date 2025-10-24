from datetime import datetime
from pathlib import Path
import subprocess as sp
import typer  # type: ignore


app = typer.Typer(
    add_completion=False,
    context_settings={'help_option_names': ('-h', '--help')},
)


# 截图保存目录
SAVE_DIR = Path.home() / 'Documents' / 'Screenshots'
SAVE_DIR.mkdir(parents=True, exist_ok=True)

paused = False   # False → 播放中；True → 暂停中


def take_screenshot(display_id: int = None):
    """调用 macOS screencapture 截屏。"""
    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    filepath = SAVE_DIR / f'{timestamp}.png'

    cmd = ['screencapture']
    if display_id is not None:
        cmd += ['-D', str(display_id)]
    cmd.append(str(filepath))

    sp.run(cmd, check=True)
    print(f'[截图] 已保存：{filepath}')


def on_press(key, display_id=None):
    """键盘按下事件回调。"""
    from pynput import keyboard  # type: ignore

    global paused

    # Esc → 退出
    if key == keyboard.Key.esc:
        print('检测到 Esc，退出程序。')
        return False  # 返回 False 会终止 listener

    # 空格 / 回车 → 暂停/播放 + 截图
    if key in (keyboard.Key.space, keyboard.Key.enter):
        if not paused:
            paused = True
            print('暂停中...')
            take_screenshot(display_id)
        else:
            paused = False
            print('播放中...')


def handler(event):
    from AppKit import NSApp  # type: ignore

    global paused
    keycode = event.keyCode()
    flags = event.modifierFlags()

    # Control-D 退出
    if keycode == 2 and (flags & 0x40000):  # 2 = D，0x40000 = Control 键
        print('检测到 Control-D，退出程序。')
        NSApp.terminate_(None)
        return

    if keycode in [49, 36]:  # 空格键 / 回车键
        if not paused:
            paused = True
            print('暂停中...')
            take_screenshot()
        else:
            paused = False
            print('播放中...')


@app.callback(help=' 暂停视频时自动截屏')
def main(
    display_id: int = typer.Option(
        None,
        '-d',
        '--display-id',
        help='屏幕编号（从 1 开始；不指定则为主屏幕）',
    ),
):
    """
    在 macOS 上监听空格或回车键：进入“暂停”时自动截屏；Esc 退出。
    """
    try:
        from AppKit import NSApplication, NSApp  # type: ignore
        from Cocoa import NSEvent  # type: ignore
    except Exception:
        from pynput import keyboard  # type: ignore

        disp = f'（目标屏幕：{display_id}）' if display_id else '(默认主屏幕)'
        print(f'监听空格或回车键，进入“暂停”时截图一次 {disp}')
        print('按 Esc 退出程序。')

        # 启动键盘监听器（阻塞至退出）
        with keyboard.Listener(on_press=on_press, display_id=display_id) as listener:
            listener.join()
    else:
        display_info = f'（目标屏幕：{display_id}）' if display_id else '(默认主屏幕)'
        print(f'监听空格键或回车键，按下暂停时截图一次 {display_info}')
        mask = 1 << 10  # NSKeyDownMask

        NSEvent.addGlobalMonitorForEventsMatchingMask_handler_(mask, handler)
        NSApplication.sharedApplication()
        NSApp.run()


if __name__ == '__main__':
    app()
