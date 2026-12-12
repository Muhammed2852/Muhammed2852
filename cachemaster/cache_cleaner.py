# -*- coding: utf-8 -*-
"""
CacheMaster — منظف ملفات الكاش لنظام Windows
واجهة احترافية لتنظيف جميع ملفات الكاش دفعة واحدة.
لا يحتاج أي مكتبات خارجية — يعمل مع Python 3.8+ فقط.
"""

import os
import sys
import shutil
import threading
import subprocess
import ctypes
import tkinter as tk
from tkinter import font as tkfont
from datetime import datetime

APP_NAME = "CacheMaster"
VERSION = "1.0"

COLORS = {
    "bg": "#0f1117",
    "panel": "#171a23",
    "panel2": "#1e2230",
    "accent": "#4f8cff",
    "accent_hover": "#6da0ff",
    "danger": "#e5484d",
    "danger_hover": "#ff6369",
    "success": "#46c078",
    "text": "#e8eaf0",
    "muted": "#8b93a7",
    "border": "#2a2f3f",
    "row_alt": "#1a1e2a",
}

IS_ADMIN = False
try:
    IS_ADMIN = bool(ctypes.windll.shell32.IsUserAnAdmin())
except Exception:
    IS_ADMIN = False


def shell_folder(csidl):
    """يُرجع مسار مجلد نظام عبر SHGetFolderPath."""
    buf = ctypes.create_unicode_buffer(260)
    SHGetFolderPath = ctypes.windll.shell32.SHGetFolderPathW
    if SHGetFolderPath(None, csidl, None, 0, buf) == 0:
        return buf.value
    return None


CSIDL_WINDOWS = 0x24
CSIDL_LOCAL_APPDATA = 0x1C
CSIDL_APPDATA = 0x1A
CSIDL_PROFILE = 0x28


def human_size(n):
    for unit in ("بايت", "كيلوبايت", "ميجابايت", "جيجابايت"):
        if n < 1024 or unit == "جيجابايت":
            if unit == "بايت":
                return f"{n} بايت"
            return f"{n:.2f} {unit}"
        n /= 1024.0


def dir_size(path):
    total = 0
    for root, dirs, files in os.walk(path, onerror=lambda e: None):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


class Category:
    def __init__(self, name, icon, paths, scan=True, danger=False, special=None):
        self.name = name
        self.icon = icon
        self.paths = paths
        self.danger = danger
        self.special = special
        self.size = 0
        self.scanned = False
        self.enabled = tk.BooleanVar(value=True)


def build_categories():
    local = shell_folder(CSIDL_LOCAL_APPDATA) or os.path.expandvars(r"%LOCALAPPDATA%")
    roaming = shell_folder(CSIDL_APPDATA) or os.path.expandvars(r"%APPDATA%")
    windir = shell_folder(CSIDL_WINDOWS) or r"C:\Windows"
    profile = shell_folder(CSIDL_PROFILE) or os.path.expandvars(r"%USERPROFILE%")

    cats = []

    cats.append(Category(
        "ملفات النظام المؤقتة", "🗂",
        [os.path.join(windir, "Temp"), os.environ.get("TEMP", os.path.join(local, "Temp"))],
    ))
    cats.append(Category(
        "Prefetch (تسريع الإقلاع)", "⚡",
        [os.path.join(windir, "Prefetch")],
        danger=True,
    ))
    cats.append(Category(
        "كاش Windows Update", "🛠",
        [os.path.join(windir, "SoftwareDistribution", "Download")],
        danger=True,
    ))
    cats.append(Category(
        "تقارير أخطاء Windows", "🧾",
        [
            os.path.join(local, "Microsoft", "Windows", "WER"),
            os.path.join(local, "CrashDumps"),
        ],
    ))
    cats.append(Category(
        "كاش الصور المصغرة", "🖼",
        [os.path.join(local, "Microsoft", "Windows", "Explorer")],
    ))
    cats.append(Category(
        "كاش DirectX / Shader", "🎮",
        [
            os.path.join(local, "D3DSCache"),
            os.path.join(local, "NVIDIA", "DXCache"),
            os.path.join(local, "NVIDIA", "GLCache"),
            os.path.join(local, "AMD", "DxCache"),
        ],
    ))
    cats.append(Category(
        "كاش متصفح Edge", "🌐",
        [
            os.path.join(local, "Microsoft", "Edge", "User Data", "Default", "Cache"),
            os.path.join(local, "Microsoft", "Edge", "User Data", "Default", "Code Cache"),
        ],
    ))
    cats.append(Category(
        "كاش متصفح Chrome", "🌐",
        [
            os.path.join(local, "Google", "Chrome", "User Data", "Default", "Cache"),
            os.path.join(local, "Google", "Chrome", "User Data", "Default", "Code Cache"),
        ],
    ))
    cats.append(Category(
        "كاش متصفح Firefox", "🦊",
        [os.path.join(local, "Mozilla", "Firefox", "Profiles")],
    ))
    cats.append(Category(
        "كاش متاجر التطبيقات", "📦",
        [
            os.path.join(local, "Packages"),
        ],
        danger=True,
    ))
    cats.append(Category(
        "سلة المحذوفات", "🗑",
        [],
        special="recyclebin",
    ))
    cats.append(Category(
        "كاش DNS", "📡",
        [],
        special="dns",
    ))

    for c in cats:
        c.base_paths = c.paths
    return cats


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} — منظف الكاش v{VERSION}")
        self.geometry("860x640")
        self.minsize(780, 560)
        self.configure(bg=COLORS["bg"])

        self.categories = build_categories()
        self.busy = False
        self.freed_total = 0

        self._build_fonts()
        self._build_ui()

        if not IS_ADMIN:
            self.after(400, self._suggest_admin)

    # ---------- الواجهة ----------

    def _build_fonts(self):
        self.f_title = tkfont.Font(family="Segoe UI", size=18, weight="bold")
        self.f_sub = tkfont.Font(family="Segoe UI", size=10)
        self.f_h2 = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        self.f_body = tkfont.Font(family="Segoe UI", size=10)
        self.f_btn = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.f_log = tkfont.Font(family="Consolas", size=9)

    def _panel(self, parent, **kw):
        f = tk.Frame(parent, bg=kw.get("bg", COLORS["panel"]),
                     highlightbackground=kw.get("border", COLORS["border"]),
                     highlightthickness=1)
        return f

    def _build_ui(self):
        # رأس الصفحة
        header = tk.Frame(self, bg=COLORS["panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        header.pack(fill="x")
        inner = tk.Frame(header, bg=COLORS["panel"])
        inner.pack(fill="x", padx=20, pady=14)

        tk.Label(inner, text="🧹", font=tkfont.Font(size=26), bg=COLORS["panel"]).pack(side="left", padx=(0, 12))
        tbox = tk.Frame(inner, bg=COLORS["panel"])
        tbox.pack(side="left")
        tk.Label(tbox, text=APP_NAME, font=self.f_title, bg=COLORS["panel"], fg=COLORS["text"]).pack(anchor="w")
        self.lbl_admin = tk.Label(tbox, font=self.f_sub, bg=COLORS["panel"], fg=COLORS["muted"])
        self.lbl_admin.pack(anchor="w")

        self.lbl_freed = tk.Label(inner, text="0 بايت تم تحريرها", font=self.f_h2,
                                  bg=COLORS["panel"], fg=COLORS["success"])
        self.lbl_freed.pack(side="right")

        # المحتوى
        body = tk.Frame(self, bg=COLORS["bg"])
        body.pack(fill="both", expand=True, padx=20, pady=16)

        tk.Label(body, text="فئات التنظيف", font=self.f_h2, bg=COLORS["bg"], fg=COLORS["text"]).pack(anchor="w")

        # جدول الفئات
        table_wrap = self._panel(body, bg=COLORS["panel"])
        table_wrap.pack(fill="both", expand=True, pady=(8, 12))

        cols_frame = tk.Frame(table_wrap, bg=COLORS["panel"])
        cols_frame.pack(fill="both", expand=True, padx=4, pady=4)

        self.canvas = tk.Canvas(cols_frame, bg=COLORS["panel"], highlightthickness=0)
        scroll = tk.Scrollbar(cols_frame, orient="vertical", command=self.canvas.yview,
                              troughcolor=COLORS["panel"], bg=COLORS["panel"])
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.rows_frame = tk.Frame(self.canvas, bg=COLORS["panel"])
        self.canvas.create_window((0, 0), window=self.rows_frame, anchor="nw")
        self.rows_frame.bind("<Configure>",
                             lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        hdr = tk.Frame(self.rows_frame, bg=COLORS["panel2"])
        hdr.pack(fill="x")
        for txt, w in (("تنظيف", 60), ("", 40), ("الفئة", 1), ("الحجم", 140), ("الحالة", 120)):
            tk.Label(hdr, text=txt, font=self.f_sub, bg=COLORS["panel2"],
                     fg=COLORS["muted"], width=w if w > 1 else 0, anchor="w").pack(side="left", padx=(14, 0), fill="x")

        self.row_widgets = []
        for i, cat in enumerate(self.categories):
            self._build_row(cat, i)

        # شريط التقدم
        prog = tk.Frame(body, bg=COLORS["bg"])
        prog.pack(fill="x", pady=(0, 10))
        self.lbl_status = tk.Label(prog, text="جاهز. اضغط «فحص» لحساب حجم ملفات الكاش.",
                                   font=self.f_body, bg=COLORS["bg"], fg=COLORS["muted"])
        self.lbl_status.pack(anchor="w")
        self.progress = tk.Canvas(prog, height=8, bg=COLORS["panel2"], highlightthickness=0)
        self.progress.pack(fill="x", pady=(6, 0))
        self._progress_w = 0

        # الأزرار
        btns = tk.Frame(body, bg=COLORS["bg"])
        btns.pack(fill="x")

        self.btn_scan = self._button(btns, "فحص", COLORS["accent"], COLORS["accent_hover"], self.start_scan)
        self.btn_scan.pack(side="right", padx=(8, 0), ipadx=26)

        self.btn_clean = self._button(btns, "تنظيف الآن", COLORS["danger"], COLORS["danger_hover"], self.start_clean)
        self.btn_clean.pack(side="right", ipadx=26)

        self.btn_select_all = self._button(btns, "تحديد الكل", COLORS["panel2"], COLORS["border"], self.toggle_all)
        self.btn_select_all.pack(side="left")

        # السجل
        log_wrap = self._panel(body, bg=COLORS["panel"])
        log_wrap.pack(fill="x", pady=(12, 0))
        self.log = tk.Text(log_wrap, height=6, bg=COLORS["panel"], fg=COLORS["muted"],
                           font=self.f_log, relief="flat", state="disabled", wrap="word")
        self.log.pack(fill="x", padx=8, pady=8)

        self._update_admin_label()
        self._set_progress(0)

    def _build_row(self, cat, index):
        bg = COLORS["panel"] if index % 2 == 0 else COLORS["row_alt"]
        row = tk.Frame(self.rows_frame, bg=bg, pady=8)
        row.pack(fill="x")

        cb = tk.Checkbutton(row, variable=cat.enabled, bg=bg, activebackground=bg,
                            selectcolor=COLORS["panel2"], highlightthickness=0, bd=0,
                            relief="flat")
        cb.pack(side="left", padx=(14, 0))

        tk.Label(row, text=cat.icon, font=tkfont.Font(size=13), bg=bg).pack(side="left", padx=(6, 10))

        name = cat.name + ("  ⚠️ يتطلب صلاحيات المسؤول" if cat.danger else "")
        tk.Label(row, text=name, font=self.f_body, bg=bg, fg=COLORS["text"], anchor="w").pack(
            side="left", fill="x", expand=True)

        size_lbl = tk.Label(row, text="—", font=self.f_body, bg=bg, fg=COLORS["muted"], width=14, anchor="e")
        size_lbl.pack(side="left", padx=(0, 10))

        st_lbl = tk.Label(row, text="بانتظار الفحص", font=self.f_sub, bg=bg, fg=COLORS["muted"], width=14, anchor="w")
        st_lbl.pack(side="left", padx=(0, 14))

        self.row_widgets.append({"size": size_lbl, "status": st_lbl, "bg": bg})

    def _button(self, parent, text, bg, hover, cmd):
        b = tk.Label(parent, text=text, font=self.f_btn, bg=bg, fg="white", padx=18, pady=9, cursor="hand2")
        b.bind("<Enter>", lambda e: b.configure(bg=hover))
        b.bind("<Leave>", lambda e: b.configure(bg=bg))
        b.bind("<Button-1>", lambda e: cmd())
        return b

    # ---------- منطق العمل ----------

    def _update_admin_label(self):
        if IS_ADMIN:
            self.lbl_admin.configure(text="يعمل بصلاحيات المسؤول — تنظيف كامل ✔", fg=COLORS["success"])
        else:
            self.lbl_admin.configure(text="بدون صلاحيات المسؤول — بعض الفئات ستُتخطى (انظر الزر أدناه)", fg=COLORS["muted"])
            retry = self._button(self.lbl_admin.master, "إعادة التشغيل بصلاحيات المسؤول",
                                 COLORS["panel2"], COLORS["border"], self._elevate)
            retry.pack(side="left", padx=(20, 0), pady=(4, 0))

    def _suggest_admin(self):
        self.log_write("تنبيه: شغّل البرنامج بصلاحيات المسؤول لتنظيف Prefetch و Windows Update وكامل السلة.")

    def _elevate(self):
        params = " ".join(f'"{a}"' for a in sys.argv)
        try:
            ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
            if ret > 32:
                self.destroy()
            else:
                self.log_write("تم إلغاء طلب صلاحيات المسؤول.")
        except Exception as ex:
            self.log_write(f"تعذّر الرفع لصلاحيات المسؤول: {ex}")

    def log_write(self, msg):
        self.log.configure(state="normal")
        self.log.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _set_progress(self, frac):
        self.progress.delete("all")
        w = max(0, int(self.progress.winfo_width() * frac))
        if w > 0:
            self.progress.create_rectangle(0, 0, w, 8, fill=COLORS["accent"], width=0)

    def _set_busy(self, busy):
        self.busy = busy
        cursor = "watch" if busy else "arrow"
        self.configure(cursor=cursor)

    # ---- الفحص ----

    def start_scan(self):
        if self.busy:
            return
        self._set_busy(True)
        self.lbl_status.configure(text="جارٍ الفحص...", fg=COLORS["accent"])
        self.freed_total = 0
        self.lbl_freed.configure(text="0 بايت تم تحريرها")
        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self):
        n = len(self.categories)
        for i, cat in enumerate(self.categories):
            if cat.special == "recyclebin":
                cat.size, cat.scanned = 0, True
                self.after(0, self._row_scanned, i, "سلة قابلة للتفريغ")
                continue
            if cat.special == "dns":
                cat.size, cat.scanned = 0, True
                self.after(0, self._row_scanned, i, "سيُمسح عند التنظيف")
                continue
            total = 0
            for p in cat.paths:
                if os.path.isdir(p):
                    total += dir_size(p)
                elif os.path.isfile(p):
                    try:
                        total += os.path.getsize(p)
                    except OSError:
                        pass
            cat.size = total
            cat.scanned = True
            status = "جاهز للتنظيف" if total > 0 else "لا يوجد ما يُنظف"
            self.after(0, self._row_scanned, i, status)
            self.after(0, lambda i=i: self._set_progress((i + 1) / n))
        self.after(0, self._scan_done)

    def _row_scanned(self, index, status):
        cat = self.categories[index]
        w = self.row_widgets[index]
        w["size"].configure(text=human_size(cat.size) if cat.special is None else "—",
                            fg=COLORS["text"] if cat.size else COLORS["muted"])
        w["status"].configure(text=status, fg=COLORS["success"] if cat.size else COLORS["muted"])

    def _scan_done(self):
        total = sum(c.size for c in self.categories)
        self.lbl_status.configure(text=f"اكتمل الفحص — إجمالي القابل للتنظيف: {human_size(total)}",
                                  fg=COLORS["muted"])
        self.log_write(f"اكتمل الفحص: {human_size(total)} من ملفات الكاش القابلة للتنظيف.")
        self._set_busy(False)

    # ---- التنظيف ----

    def start_clean(self):
        if self.busy:
            return
        if not any(c.enabled.get() and c.scanned for c in self.categories):
            self.log_write("اضغط «فحص» أولًا ثم اختر الفئات المطلوبة.")
            return
        self._set_busy(True)
        self.btn_clean.configure(text="جارٍ التنظيف...")
        threading.Thread(target=self._clean_worker, daemon=True).start()

    def _delete_contents(self, path):
        removed = 0
        if not os.path.exists(path):
            return 0
        if os.path.isfile(path):
            try:
                removed = os.path.getsize(path)
                os.remove(path)
            except OSError:
                return 0
            return removed
        for entry in os.listdir(path):
            full = os.path.join(path, entry)
            try:
                size = dir_size(full) if os.path.isdir(full) else os.path.getsize(full)
                if os.path.isdir(full):
                    shutil.rmtree(full, ignore_errors=True)
                else:
                    os.remove(full)
                removed += size
            except OSError:
                pass
        return removed

    def _clean_worker(self):
        n = len(self.categories)
        for i, cat in enumerate(self.categories):
            if not cat.enabled.get():
                continue
            freed = 0
            if cat.special == "recyclebin":
                try:
                    subprocess.run(
                        ["powershell", "-NoProfile", "-Command",
                         "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"],
                        creationflags=subprocess.CREATE_NO_WINDOW, timeout=120)
                    freed = 0
                    status = "تم تفريغ السلة"
                except Exception:
                    status = "تعذّر تفريغ السلة"
            elif cat.special == "dns":
                try:
                    subprocess.run(["ipconfig", "/flushdns"],
                                   creationflags=subprocess.CREATE_NO_WINDOW, timeout=60)
                    status = "تم مسح كاش DNS"
                except Exception:
                    status = "تعذّر مسح DNS"
            else:
                for p in cat.paths:
                    if os.path.isdir(p) or os.path.isfile(p):
                        freed += self._delete_contents(p)
                status = f"تم تنظيف {human_size(freed)}" if freed else "لا يوجد ما يُنظف"

            cat.size = max(0, cat.size - freed)
            self.freed_total += freed
            self.after(0, self._row_cleaned, i, status, freed)
            self.after(0, lambda i=i: self._set_progress((i + 1) / n))
        self.after(0, self._clean_done)

    def _row_cleaned(self, index, status, freed):
        cat = self.categories[index]
        w = self.row_widgets[index]
        w["size"].configure(text=human_size(cat.size), fg=COLORS["muted"])
        w["status"].configure(text=status,
                              fg=COLORS["success"] if "تم" in status else COLORS["danger"])
        if freed:
            self.log_write(f"{cat.name}: تحرير {human_size(freed)}")

    def _clean_done(self):
        self.lbl_freed.configure(text=f"{human_size(self.freed_total)} تم تحريرها")
        self.lbl_status.configure(text="اكتمل التنظيف بنجاح ✔", fg=COLORS["success"])
        self.log_write(f"اكتمل التنظيف — إجمالي المحرر: {human_size(self.freed_total)}")
        self.btn_clean.configure(text="تنظيف الآن")
        self._set_busy(False)

    def toggle_all(self):
        any_on = any(c.enabled.get() for c in self.categories)
        for c in self.categories:
            c.enabled.set(not any_on)


def main():
    if sys.platform != "win32":
        print("هذا البرنامج مصمم لنظام Windows فقط.")
        sys.exit(1)
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
