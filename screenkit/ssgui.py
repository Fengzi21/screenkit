import os
import time
import threading
import tkinter as tk
import typer  # type: ignore
from datetime import datetime
from pathlib import Path
from tkinter import messagebox
from rich import print  # type: ignore


HOME = Path(os.getenv('HOME'))
SAVEDIR = HOME / 'Documents/Screenshots'

app = typer.Typer(
    add_completion=False,
    context_settings=dict(help_option_names=['-h', '--help']),
)


class ScreenshotApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Screen Capture')
        self.root.geometry('300x200')  # 设置窗口大小为300x200

        self.running = False
        self.pause_time = 1  # 默认暂停1秒
        self.screen_id = '3'  # 默认屏幕ID

        self.label1 = tk.Label(root, text='输入暂停秒数:')
        self.label1.pack()

        self.entry1 = tk.Entry(root, state='normal')
        self.entry1.pack()
        self.entry1.insert(0, str(self.pause_time))  # 默认值

        self.label2 = tk.Label(root, text='输入屏幕ID:')
        self.label2.pack()

        self.entry2 = tk.Entry(root, state='normal')
        self.entry2.pack()
        self.entry2.insert(0, str(self.screen_id))  # 默认值

        self.start_pause_button = tk.Button(root, text='开始', command=self.toggle_start_pause)
        self.start_pause_button.pack()

        self.stop_button = tk.Button(root, text='结束', command=self.stop)
        self.stop_button.pack()

    def toggle_start_pause(self):
        if not self.running:
            try:
                new_pause_time = int(self.entry1.get())
                if new_pause_time > 0:
                    self.pause_time = new_pause_time
                else:
                    messagebox.showwarning('警告', '请输入正整数')
                    return
            except ValueError:
                messagebox.showwarning('警告', '请输入有效的整数')
                return

            self.screen_id = self.entry2.get()

            self.running = True
            self.entry1.config(state='disabled')
            self.entry2.config(state='disabled')
            self.start_pause_button.config(text='暂停')
            threading.Thread(target=self.run, daemon=True).start()
        else:
            self.running = False
            self.entry1.config(state='normal')
            self.entry2.config(state='normal')
            self.start_pause_button.config(text='开始')

    def run(self):
        while self.running:
            timestamp = datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
            filename = SAVEDIR / f'screenshot_{timestamp}.png'
            os.system(f'screencapture -D {self.screen_id} {filename}')
            print(f'Saved {filename}')
            time.sleep(self.pause_time)

    def stop(self):
        self.running = False
        self.root.quit()


@app.callback(help='每隔特定时间间隔截取特定屏幕。')
def main():
    root = tk.Tk()
    _ = ScreenshotApp(root)
    root.mainloop()


if __name__ == '__main__':
    app()
