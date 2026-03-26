import tkinter as tk
from tkinter import filedialog, messagebox
from pynput import keyboard
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading
import os
import re

# --- Globals ---
left_shift_pressed = False
right_shift_pressed = False
show_request = False
watcher_running = False

css_file = None
html_file = None
observer = None
window = None
css_label = None
html_label = None

# --- Keyboard handling ---
def on_press(key):
    global left_shift_pressed, right_shift_pressed, show_request, watcher_running
    if key == keyboard.Key.shift_l:
        left_shift_pressed = True
    elif key == keyboard.Key.shift_r:
        right_shift_pressed = True

    if left_shift_pressed and right_shift_pressed:
        show_request = True

def on_release(key):
    global left_shift_pressed, right_shift_pressed
    if key == keyboard.Key.shift_l:
        left_shift_pressed = False
    elif key == keyboard.Key.shift_r:
        right_shift_pressed = False

listener = keyboard.Listener(on_press=on_press, on_release=on_release)
listener.start()

# --- File watching ---
class CSSFileHandler(FileSystemEventHandler):
    def __init__(self, css_path, html_path):
        self.css_path = os.path.normpath(os.path.abspath(css_path))
        self.html_path = os.path.normpath(os.path.abspath(html_path))

    def on_modified(self, event):
        if os.path.normpath(os.path.abspath(event.src_path)) == self.css_path:
            try:
                with open(self.css_path, "r", encoding="utf-8") as f:
                    css_content = f.read()
                with open(self.html_path, "r", encoding="utf-8") as f:
                    html_content = f.read()
                print(css_content)
                # Replace content inside <style> ... </style>
                if "<style" not in html_content:
                    # Add <style> if not exists
                    html_content = "<style></style>\n" + html_content

                new_html = re.sub(
                    r"(<style.*?>)(.*?)(</style>)",
                    lambda m: m.group(1) + css_content + m.group(3),
                    html_content,
                    flags=re.DOTALL
                )
                with open(self.html_path, "w", encoding="utf-8") as f:
                    f.write(new_html)
                print(f"[INFO] Updated HTML with CSS changes.")
            except Exception as e:
                print(f"[ERROR] {e}")

# --- Tkinter GUI ---
root = tk.Tk()
root.withdraw()  # hide main initially

def pick_css():
    global css_file, css_label
    css_file = filedialog.askopenfilename(title="Pick CSS file", filetypes=[("CSS files", "*.css")])
    if css_file:
        css_label.config(text=f"CSS: {css_file}")

def pick_html():
    global html_file, html_label
    html_file = filedialog.askopenfilename(title="Pick HTML file", filetypes=[("HTML files", "*.html")])
    if html_file:
        html_label.config(text=f"HTML: {html_file}")

def start_watching():
    global observer, watcher_running, css_file, html_file, window
    if not css_file or not html_file:
        messagebox.showwarning("Warning", "Please select both CSS and HTML files first!")
        return
    event_handler = CSSFileHandler(css_file, html_file)
    observer = Observer()
    observer.schedule(event_handler, path=os.path.normpath(os.path.dirname(css_file)), recursive=False)
    observer_thread = threading.Thread(target=observer.start)
    observer_thread.daemon = True
    observer_thread.start()
    watcher_running = True
    print("[INFO] Started watching CSS file for changes!")
    
    # Close main window
    if window:
        window.destroy()
    
    # Show popup notification
    popup = tk.Toplevel(root)
    popup.title("Watcher Started")
    popup.geometry("300x100")
    
    # Center popup
    popup.update_idletasks()
    screen_width = popup.winfo_screenwidth()
    screen_height = popup.winfo_screenheight()
    size = tuple(int(_) for _ in popup.geometry().split('+')[0].split('x'))
    x = (screen_width - size[0]) // 2
    y = (screen_height - size[1]) // 2
    popup.geometry(f"{size[0]}x{size[1]}+{x}+{y}")
    
    tk.Label(popup, text="Watcher has been started", font=("Arial", 12)).pack(pady=20)
    
    # Auto-close after 3 seconds if still open
    def auto_close():
        try:
            popup.destroy()
        except:
            pass
    
    popup.after(3000, auto_close)

def stop_watching():
    global observer, watcher_running
    if observer:
        observer.stop()
        observer.join()
    watcher_running = False
    print("[INFO] Watcher stopped.")

def confirm_stop_watcher():
    global window
    
    def yes():
        stop_watching()
        if window:
            window.destroy()
        confirm_window.destroy()

    def no():
        confirm_window.destroy()

    confirm_window = tk.Toplevel(root)
    confirm_window.title("Stop Watcher?")
    confirm_window.geometry("300x100")
    # Center window
    confirm_window.update_idletasks()
    screen_width = confirm_window.winfo_screenwidth()
    screen_height = confirm_window.winfo_screenheight()
    size = tuple(int(_) for _ in confirm_window.geometry().split('+')[0].split('x'))
    x = (screen_width - size[0]) // 2
    y = (screen_height - size[1]) // 2
    confirm_window.geometry(f"{size[0]}x{size[1]}+{x}+{y}")

    tk.Label(confirm_window, text="Do you want to stop current watcher?").pack(pady=10)
    tk.Button(confirm_window, text="Yes", command=yes, width=10).pack(side=tk.LEFT, padx=20, pady=10)
    tk.Button(confirm_window, text="No", command=no, width=10).pack(side=tk.RIGHT, padx=20, pady=10)
    confirm_window.lift()

def show_window():
    global window, css_label, html_label, watcher_running
    if watcher_running:
        # If watcher running, show confirm window and close current window
        if window:
            window.destroy()
        confirm_stop_watcher()
        return

    if window:
        window.destroy()
    
    window = tk.Toplevel(root)
    window.title("CSS-HTML Watcher")
    window.geometry("400x250")

    # Center the window
    window.update_idletasks()
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    size = tuple(int(_) for _ in window.geometry().split('+')[0].split('x'))
    x = (screen_width - size[0]) // 2
    y = (screen_height - size[1]) // 2
    window.geometry(f"{size[0]}x{size[1]}+{x}+{y}")

    tk.Label(window, text="Pick CSS and HTML files, then start watching").pack(pady=10)
    tk.Button(window, text="Pick CSS", command=pick_css, width=20).pack(pady=5)
    tk.Button(window, text="Pick HTML", command=pick_html, width=20).pack(pady=5)
    tk.Button(window, text="Start Watching", command=start_watching, width=20).pack(pady=20)

    # Labels to show selected paths
    css_label = tk.Label(window, text="CSS: Not selected", wraplength=350)
    css_label.pack()
    html_label = tk.Label(window, text="HTML: Not selected", wraplength=350)
    html_label.pack()
    window.lift()
    
def check_for_popup():
    global show_request
    if show_request:
        show_request = False
        show_window()
    root.after(100, check_for_popup)

print("Listening... Press LEFT SHIFT + RIGHT SHIFT to open CSS-HTML watcher. Ctrl+C to exit.")

check_for_popup()
root.mainloop()

