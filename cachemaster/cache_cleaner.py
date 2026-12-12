# -*- coding: utf-8 -*-
"""
CacheMaster Pro — Windows cache cleaner
منظف ملفات الكاش — واجهة عربية/إنجليزية بواسطة CustomTkinter.

Install:  pip install customtkinter
"""

import os
import sys
import time
import shutil
import threading
import subprocess
import ctypes
from datetime import datetime

try:
    import customtkinter as ctk
except ImportError:
    ctypes.windll.user32.MessageBoxW(
        0,
        "This app needs the CustomTkinter library.\n"
        "هذه النسخة تحتاج مكتبة CustomTkinter.\n\n"
        "pip install customtkinter\n\n"
        "Or run «تشغيل البرنامج.bat» — it installs it automatically.\n"
        "أو شغّل «تشغيل البرنامج.bat» فهو يثبّتها تلقائيًا.",
        "CacheMaster — Missing library / مكتبة ناقصة",
        0x40,
    )
    sys.exit(1)

APP_NAME = "CacheMaster Pro"
VERSION = "2.1"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

C = {
    "bg": "#0b0d12",
    "card": "#161a23",
    "card_hover": "#1c2130",
    "sidebar": "#0e1118",
    "accent": "#4f8cff",
    "accent_hover": "#6da0ff",
    "danger": "#e5484d",
    "danger_hover": "#ff6369",
    "success": "#34d17b",
    "warn": "#f5a623",
    "text": "#eceff5",
    "muted": "#7d8699",
    "border": "#252b3b",
}

IS_ADMIN = False
try:
    IS_ADMIN = bool(ctypes.windll.shell32.IsUserAnAdmin())
except Exception:
    IS_ADMIN = False

T = {
    "ar": {
        "window": "منظف الكاش",
        "subtitle": "الإصدار {v}",
        "admin_on": "🛡️ صلاحيات المسؤول مفعّلة",
        "admin_off": "⚠️ بدون صلاحيات المسؤول",
        "elevate": "ترقية الصلاحيات",
        "stat_total": "إجمالي القابل للتنظيف",
        "stat_freed": "تم تحريره",
        "btn_clean": "تنظيف الآن",
        "btn_scan": "فحص الكاش",
        "btn_toggle": "تحديد الكل / إلغاء التحديد",
        "btn_lang": "🌐  English",
        "header": "فئات التنظيف",
        "status_ready": "جاهز — اضغط «فحص الكاش» لعرض حجم كل فئة",
        "status_scanning": "جارٍ فحص ملفات الكاش...",
        "status_scan_done": "اكتمل الفحص — اختر الفئات ثم اضغط «تنظيف الآن»",
        "status_cleaning": "جارٍ التنظيف...",
        "status_clean_done": "اكتمل التنظيف بنجاح ✔",
        "card_wait": "بانتظار الفحص",
        "card_scanning": "جارٍ القياس...",
        "card_ready": "جاهز للتنظيف ✔",
        "card_none": "لا يوجد ما يُنظف",
        "card_recycle": "سلة قابلة للتفريغ",
        "card_dns": "سيُمسح عند التنظيف",
        "cleaned_size": "تم تنظيف {s} ✔",
        "recycle_done": "تم تفريغ السلة ✔",
        "recycle_fail": "تعذّر تفريغ السلة ✖",
        "dns_done": "تم مسح كاش DNS ✔",
        "dns_fail": "تعذّر مسح DNS ✖",
        "need_scan": "اضغط «فحص الكاش» أولًا ثم اختر الفئات المطلوبة.",
        "need_admin": "تنبيه: شغّل البرنامج بصلاحيات المسؤول لتنظيف Prefetch و Windows Update وكامل السلة.",
        "elevate_cancel": "تم إلغاء طلب صلاحيات المسؤول.",
        "elevate_fail": "تعذّر الرفع لصلاحيات المسؤول: {e}",
        "log_scan_start": "بدأ الفحص...",
        "log_scan_done": "اكتمل الفحص: {s} من ملفات الكاش القابلة للتنظيف.",
        "log_clean_start": "بدأ التنظيف...",
        "log_clean_done": "اكتمل التنظيف — إجمالي المحرر: {s}",
        "log_freed": "{name}: تحرير {s}",
        "lang_switched": "تم التبديل إلى العربية",
        "u_bytes": "بايت", "u_kb": "كيلوبايت", "u_mb": "ميجابايت", "u_gb": "جيجابايت",
        "danger_tag": "   ⚠️ يحتاج صلاحيات المسؤول",
    },
    "en": {
        "window": "Cache Cleaner",
        "subtitle": "Version {v}",
        "admin_on": "🛡️ Running as Administrator",
        "admin_off": "⚠️ Not running as Administrator",
        "elevate": "Elevate to Admin",
        "stat_total": "Total Cleanable",
        "stat_freed": "Freed",
        "btn_clean": "Clean Now",
        "btn_scan": "Scan Cache",
        "btn_toggle": "Select All / Deselect All",
        "btn_lang": "🌐  العربية",
        "header": "Cleaning Categories",
        "status_ready": "Ready — press “Scan Cache” to measure each category",
        "status_scanning": "Scanning cache files...",
        "status_scan_done": "Scan complete — select categories, then press “Clean Now”",
        "status_cleaning": "Cleaning in progress...",
        "status_clean_done": "Cleaning completed successfully ✔",
        "card_wait": "Waiting for scan",
        "card_scanning": "Measuring...",
        "card_ready": "Ready to clean ✔",
        "card_none": "Nothing to clean",
        "card_recycle": "Bin ready to empty",
        "card_dns": "Flushed on clean",
        "cleaned_size": "Cleaned {s} ✔",
        "recycle_done": "Recycle bin emptied ✔",
        "recycle_fail": "Failed to empty Recycle Bin ✖",
        "dns_done": "DNS cache flushed ✔",
        "dns_fail": "Failed to flush DNS ✖",
        "need_scan": "Run “Scan Cache” first, then select the categories to clean.",
        "need_admin": "Note: run as Administrator to clean Prefetch, Windows Update and the full Recycle Bin.",
        "elevate_cancel": "Administrator elevation request cancelled.",
        "elevate_fail": "Could not elevate to Administrator: {e}",
        "log_scan_start": "Scan started...",
        "log_scan_done": "Scan complete: {s} of cleanable cache files.",
        "log_clean_start": "Cleaning started...",
        "log_clean_done": "Cleaning complete — total freed: {s}",
        "log_freed": "{name}: freed {s}",
        "lang_switched": "Switched to English",
        "u_bytes": "B", "u_kb": "KB", "u_mb": "MB", "u_gb": "GB",
        "danger_tag": "   ⚠️ needs Administrator",
    },
}


def shell_folder(csidl):
    buf = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, csidl, None, 0, buf) == 0:
        return buf.value
    return None


CSIDL_WINDOWS = 0x24
CSIDL_LOCAL_APPDATA = 0x1C
CSIDL_APPDATA = 0x1A
CSIDL_PROFILE = 0x28


def iter_dir_size(path, chunk=2000):
    """يحسب حجم المجلد بـ scandir السريع، ويتخطى الاختصارات والملفات الملوحية،
    ويُرجع المجموع التراكمي كل chunk ملفًا لتحديث الواجهة بشكل حي."""
    total = 0
    count = 0
    stack = [path]
    while stack:
        p = stack.pop()
        try:
            with os.scandir(p) as it:
                for entry in it:
                    try:
                        if entry.is_symlink():
                            continue
                        if hasattr(entry, "is_junction") and entry.is_junction():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            stack.append(entry.path)
                        else:
                            total += entry.stat(follow_symlinks=False).st_size
                            count += 1
                            if count % chunk == 0:
                                yield total
                    except OSError:
                        pass
        except OSError:
            pass
    yield total


def dir_size(path):
    total = 0
    for t in iter_dir_size(path):
        total = t
    return total


class Category:
    def __init__(self, icon, name_ar, name_en, paths, danger=False, special=None):
        self.icon = icon
        self.name_ar = name_ar
        self.name_en = name_en
        self.paths = paths
        self.danger = danger
        self.special = special
        self.size = 0
        self.scanned = False
        self.enabled = True


def build_categories():
    local = shell_folder(CSIDL_LOCAL_APPDATA) or os.path.expandvars(r"%LOCALAPPDATA%")
    windir = shell_folder(CSIDL_WINDOWS) or r"C:\Windows"

    return [
        Category("🗂️", "ملفات النظام المؤقتة", "System Temp Files",
                 [os.path.join(windir, "Temp"),
                  os.environ.get("TEMP", os.path.join(local, "Temp"))]),
        Category("⚡", "Prefetch (تسريع الإقلاع)", "Prefetch (Boot Speed-up)",
                 [os.path.join(windir, "Prefetch")], danger=True),
        Category("🛠️", "كاش Windows Update", "Windows Update Cache",
                 [os.path.join(windir, "SoftwareDistribution", "Download")], danger=True),
        Category("🧾", "تقارير أخطاء Windows", "Windows Error Reports",
                 [os.path.join(local, "Microsoft", "Windows", "WER"),
                  os.path.join(local, "CrashDumps")]),
        Category("🖼️", "كاش الصور المصغرة", "Thumbnail Cache",
                 [os.path.join(local, "Microsoft", "Windows", "Explorer")]),
        Category("🎮", "كاش DirectX / Shader", "DirectX / Shader Cache",
                 [os.path.join(local, "D3DSCache"),
                  os.path.join(local, "NVIDIA", "DXCache"),
                  os.path.join(local, "NVIDIA", "GLCache"),
                  os.path.join(local, "AMD", "DxCache")]),
        Category("🌐", "كاش متصفح Edge", "Edge Browser Cache",
                 [os.path.join(local, "Microsoft", "Edge", "User Data", "Default", "Cache"),
                  os.path.join(local, "Microsoft", "Edge", "User Data", "Default", "Code Cache")]),
        Category("🌍", "كاش متصفح Chrome", "Chrome Browser Cache",
                 [os.path.join(local, "Google", "Chrome", "User Data", "Default", "Cache"),
                  os.path.join(local, "Google", "Chrome", "User Data", "Default", "Code Cache")]),
        Category("🦊", "كاش متصفح Firefox", "Firefox Browser Cache",
                 [os.path.join(local, "Mozilla", "Firefox", "Profiles")]),
        Category("🗑️", "سلة المحذوفات", "Recycle Bin", [], special="recyclebin"),
        Category("📡", "كاش DNS", "DNS Cache", [], special="dns"),
    ]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.lang = "ar"
        self.categories = build_categories()
        self.busy = False
        self.freed_total = 0

        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("cachemaster.pro")
        except Exception:
            pass

        self.f_logo = ctk.CTkFont(family="Segoe UI", size=22, weight="bold")
        self.f_h1 = ctk.CTkFont(family="Segoe UI", size=26, weight="bold")
        self.f_h2 = ctk.CTkFont(family="Segoe UI", size=15, weight="bold")
        self.f_h3 = ctk.CTkFont(family="Segoe UI", size=17, weight="bold")
        self.f_body = ctk.CTkFont(family="Segoe UI", size=13)
        self.f_small = ctk.CTkFont(family="Segoe UI", size=11)
        self.f_stat = ctk.CTkFont(family="Segoe UI", size=24, weight="bold")
        self.f_icon = ctk.CTkFont(size=22)

        self.rebuild_ui()
        self._apply_icon()
        if not IS_ADMIN:
            self.after(500, lambda: self.log(self.tr("need_admin")))

    def _apply_icon(self):
        try:
            if getattr(sys, "frozen", False):
                icon = os.path.join(getattr(sys, "_MEIPASS", ""), "icon.ico")
            else:
                icon = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
            if os.path.exists(icon):
                self.iconbitmap(icon)
        except Exception:
            pass

    def tr(self, key, **kw):
        s = T[self.lang][key]
        return s.format(**kw) if kw else s

    def cat_name(self, cat):
        return cat.name_ar if self.lang == "ar" else cat.name_en

    def human_size(self, n):
        if n < 1024:
            return f"{n} {self.tr('u_bytes')}"
        for key, unit in (("u_kb", 1024.0), ("u_mb", 1024.0), ("u_gb", 1024.0)):
            n /= 1024.0
            if n < 1024 or key == "u_gb":
                return f"{n:.2f} {self.tr(key)}"

    # ---------- بناء الواجهة (يُعاد عند تغيير اللغة) ----------

    def rebuild_ui(self):
        for w in self.winfo_children():
            w.destroy()
        self.cards = []
        self.title(f"{APP_NAME} — {self.tr('window')} v{VERSION}")
        self.geometry("1020x700")
        self.minsize(900, 620)
        self.configure(fg_color=C["bg"])
        self._build_sidebar()
        self._build_main()

    def _build_sidebar(self):
        side_r = "right" if self.lang == "ar" else "left"
        anchor = "e" if self.lang == "ar" else "w"

        side = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=C["sidebar"])
        side.pack(side=side_r, fill="y")
        side.pack_propagate(False)
        self.side = side

        logo = ctk.CTkFrame(side, fg_color="transparent")
        logo.pack(fill="x", padx=22, pady=(26, 4))
        ctk.CTkLabel(logo, text="🧹", font=ctk.CTkFont(size=34)).pack()
        ctk.CTkLabel(logo, text=APP_NAME, font=self.f_logo, text_color=C["text"]).pack(pady=(2, 0))
        ctk.CTkLabel(logo, text=self.tr("subtitle", v=VERSION), font=self.f_small,
                     text_color=C["muted"]).pack()

        self.admin_card = ctk.CTkFrame(side, fg_color=C["card"], corner_radius=12,
                                       border_width=1, border_color=C["border"])
        self.admin_card.pack(fill="x", padx=18, pady=18)
        if IS_ADMIN:
            ctk.CTkLabel(self.admin_card, text=self.tr("admin_on"), font=self.f_small,
                         text_color=C["success"]).pack(padx=14, pady=10)
        else:
            ctk.CTkLabel(self.admin_card, text=self.tr("admin_off"), font=self.f_small,
                         text_color=C["warn"]).pack(padx=14, pady=(10, 4))
            ctk.CTkButton(self.admin_card, text=self.tr("elevate"), font=self.f_small, height=30,
                          corner_radius=8, fg_color=C["card_hover"], hover_color=C["border"],
                          border_width=1, border_color=C["border"],
                          command=self._elevate).pack(padx=14, pady=(0, 10))

        stats = ctk.CTkFrame(side, fg_color="transparent")
        stats.pack(fill="x", padx=18)
        self.lbl_scan_total, self.lbl_freed = None, None
        for title_key, color, lbl_key in (("stat_total", C["accent"], "scan"),
                                          ("stat_freed", C["success"], "freed")):
            card = ctk.CTkFrame(stats, fg_color=C["card"], corner_radius=12,
                                border_width=1, border_color=C["border"])
            card.pack(fill="x", pady=5)
            ctk.CTkLabel(card, text=self.tr(title_key), font=self.f_small,
                         text_color=C["muted"]).pack(pady=(10, 0))
            lbl = ctk.CTkLabel(card, text="—" if lbl_key == "scan" else self.human_size(0),
                               font=self.f_stat, text_color=color)
            lbl.pack(pady=(0, 10))
            if lbl_key == "scan":
                self.lbl_scan_total = lbl
            else:
                self.lbl_freed = lbl
        self.lbl_freed.configure(text=self.human_size(self.freed_total))

        spacer = ctk.CTkFrame(side, fg_color="transparent")
        spacer.pack(expand=True, fill="both")

        ctk.CTkButton(side, text=f"🧹  {self.tr('btn_clean')}", font=self.f_h2, height=48,
                      corner_radius=12, fg_color=C["danger"], hover_color=C["danger_hover"],
                      command=self.start_clean).pack(fill="x", padx=18, pady=4)
        ctk.CTkButton(side, text=f"🔍  {self.tr('btn_scan')}", font=self.f_h2, height=48,
                      corner_radius=12, fg_color=C["accent"], hover_color=C["accent_hover"],
                      command=self.start_scan).pack(fill="x", padx=18, pady=4)
        ctk.CTkButton(side, text=self.tr("btn_toggle"), font=self.f_small, height=32,
                      corner_radius=10, fg_color=C["card"], hover_color=C["card_hover"],
                      border_width=1, border_color=C["border"],
                      command=self.toggle_all).pack(fill="x", padx=18, pady=(4, 4))
        ctk.CTkButton(side, text=self.tr("btn_lang"), font=self.f_small, height=32,
                      corner_radius=10, fg_color=C["card"], hover_color=C["card_hover"],
                      border_width=1, border_color=C["border"],
                      command=self._switch_lang).pack(fill="x", padx=18, pady=(4, 18))

        self._anchor = anchor

    def _build_main(self):
        main_r = "left" if self.lang == "ar" else "right"
        anchor = "e" if self.lang == "ar" else "w"
        self._anchor = anchor
        self._main_side = main_r

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(side=main_r, fill="both", expand=True)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(24, 8))
        ctk.CTkLabel(header, text=self.tr("header"), font=self.f_h1,
                     text_color=C["text"]).pack(side=main_r)
        self.lbl_status = ctk.CTkLabel(header, text=self.tr("status_ready"),
                                       font=self.f_body, text_color=C["muted"])
        self.lbl_status.pack(side="left" if self.lang == "ar" else "right")

        self.progress = ctk.CTkProgressBar(main, height=6, corner_radius=3,
                                           progress_color=C["accent"], fg_color=C["card"])
        self.progress.grid(row=2, column=0, sticky="ew", padx=28, pady=(4, 0))
        self.progress.set(0)

        self.log_box = ctk.CTkTextbox(main, height=96, corner_radius=12, fg_color=C["card"],
                                      border_width=1, border_color=C["border"],
                                      font=ctk.CTkFont(family="Consolas", size=11),
                                      text_color=C["muted"], wrap="word", activate_scrollbars=True)
        self.log_box.grid(row=3, column=0, sticky="ew", padx=28, pady=(8, 20))
        self.log_box.configure(state="disabled")

        self.scroll = ctk.CTkScrollableFrame(main, fg_color="transparent",
                                             scrollbar_button_color=C["border"])
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=(4, 4))

        for cat in self.categories:
            self.cards.append(self._build_card(cat))

    def _build_card(self, cat):
        ar = self.lang == "ar"
        icon_side = "right" if ar else "left"
        size_side = "left" if ar else "right"
        anchor = self._anchor

        card = ctk.CTkFrame(self.scroll, fg_color=C["card"], corner_radius=14,
                            border_width=1, border_color=C["border"])
        card.pack(fill="x", padx=8, pady=5)

        ctk.CTkLabel(card, text=cat.icon, font=self.f_icon, width=40).pack(
            side=icon_side, padx=(6, 14) if ar else (14, 6), pady=14)

        mid = ctk.CTkFrame(card, fg_color="transparent")
        mid.pack(side="right" if ar else "left", fill="x", expand=True, pady=12)
        title = self.cat_name(cat) + (self.tr("danger_tag") if cat.danger else "")
        ctk.CTkLabel(mid, text=title, font=self.f_h2, text_color=C["text"], anchor=anchor).pack(
            anchor=anchor)
        status = ctk.CTkLabel(mid, text=self.tr("card_wait"), font=self.f_small,
                              text_color=C["muted"], anchor=anchor)
        status.pack(anchor=anchor, pady=(2, 0))

        size = ctk.CTkLabel(card, text="—", font=self.f_h3, text_color=C["muted"], width=130)
        size.pack(side=size_side, padx=(0, 16) if ar else (16, 0))

        switch = ctk.CTkSwitch(card, text="", width=52, progress_color=C["accent"],
                               button_color=C["muted"], button_hover_color=C["text"])
        (switch.select if cat.enabled else switch.deselect)()
        switch.pack(side="left" if ar else "right", padx=(16, 14) if ar else (14, 16))
        switch.configure(command=lambda c=cat, s=switch: setattr(c, "enabled", bool(s.get())))

        return {"cat": cat, "size": size, "status": status, "switch": switch}

    # ---------- السجل والتقدم ----------

    def log(self, msg):
        stamp = datetime.now().strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{stamp}]  {msg}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _set_busy(self, busy):
        self.busy = busy
        self.configure(cursor="watch" if busy else "arrow")

    # ---------- تغيير اللغة ----------

    def _switch_lang(self):
        if self.busy:
            return
        self.lang = "en" if self.lang == "ar" else "ar"
        was_log = self.log_box.get("1.0", "end").strip()
        self.rebuild_ui()
        self.log(self.tr("lang_switched"))
        if was_log and "◆" not in was_log:
            self.log("◆" + ("─" * 40))
        total = sum(c.size for c in self.categories)
        if total:
            self.lbl_scan_total.configure(text=self.human_size(total))
        self.lbl_freed.configure(text=self.human_size(self.freed_total))
        for i, cat in enumerate(self.categories):
            if cat.special == "recyclebin":
                self._update_card(i, "—", self.tr("card_recycle"), C["muted"])
            elif cat.special == "dns":
                self._update_card(i, "—", self.tr("card_dns"), C["muted"])
            elif cat.scanned:
                if cat.size:
                    self._update_card(i, self.human_size(cat.size), self.tr("card_ready"), C["text"])
                else:
                    self._update_card(i, self.human_size(0), self.tr("card_none"), C["muted"])

    # ---------- الفحص ----------

    def start_scan(self):
        if self.busy:
            return
        self._set_busy(True)
        self.lbl_status.configure(text=self.tr("status_scanning"), text_color=C["accent"])
        self.freed_total = 0
        self.lbl_freed.configure(text=self.human_size(0))
        self.log(self.tr("log_scan_start"))
        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self):
        n = len(self.categories)
        last_ui = 0.0
        for i, cat in enumerate(self.categories):
            if cat.special == "recyclebin":
                cat.size, cat.scanned = 0, True
                self.after(0, self._update_card, i, "—", self.tr("card_recycle"), C["muted"])
            elif cat.special == "dns":
                cat.size, cat.scanned = 0, True
                self.after(0, self._update_card, i, "—", self.tr("card_dns"), C["muted"])
            else:
                total = 0
                self.after(0, self._card_scanning, i)
                for p in cat.paths:
                    if os.path.isdir(p):
                        for running in iter_dir_size(p):
                            total = running
                            now = time.monotonic()
                            if now - last_ui >= 0.2:
                                last_ui = now
                                self.after(0, self._live_size, i, self.human_size(total))
                    elif os.path.isfile(p):
                        try:
                            total += os.path.getsize(p)
                        except OSError:
                            pass
                cat.size = total
                cat.scanned = True
                if total:
                    self.after(0, self._update_card, i, self.human_size(total),
                               self.tr("card_ready"), C["text"])
                else:
                    self.after(0, self._update_card, i, self.human_size(0),
                               self.tr("card_none"), C["muted"])
            self.after(0, lambda i=i: self.progress.set((i + 1) / n))
        self.after(0, self._scan_done)

    def _card_scanning(self, index):
        if index < len(self.cards):
            self.cards[index]["status"].configure(text=self.tr("card_scanning"),
                                                  text_color=C["accent"])

    def _live_size(self, index, size_txt):
        if index < len(self.cards):
            self.cards[index]["size"].configure(text=size_txt, text_color=C["accent"])

    def _update_card(self, index, size_txt, status_txt, color):
        if index >= len(self.cards):
            return
        card = self.cards[index]
        card["size"].configure(text=size_txt, text_color=color)
        card["status"].configure(text=status_txt, text_color=color)

    def _scan_done(self):
        total = sum(c.size for c in self.categories)
        self.lbl_scan_total.configure(text=self.human_size(total))
        self.lbl_status.configure(text=self.tr("status_scan_done"), text_color=C["success"])
        self.log(self.tr("log_scan_done", s=self.human_size(total)))
        self._set_busy(False)

    # ---------- التنظيف ----------

    def start_clean(self):
        if self.busy:
            return
        if not any(c.enabled and c.scanned for c in self.categories):
            self.log(self.tr("need_scan"))
            return
        self._set_busy(True)
        self.lbl_status.configure(text=self.tr("status_cleaning"), text_color=C["danger"])
        self.log(self.tr("log_clean_start"))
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
            if not cat.enabled:
                continue
            freed = 0
            if cat.special == "recyclebin":
                try:
                    subprocess.run(
                        ["powershell", "-NoProfile", "-Command",
                         "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"],
                        creationflags=subprocess.CREATE_NO_WINDOW, timeout=120)
                    status, color = self.tr("recycle_done"), C["success"]
                except Exception:
                    status, color = self.tr("recycle_fail"), C["danger"]
            elif cat.special == "dns":
                try:
                    subprocess.run(["ipconfig", "/flushdns"],
                                   creationflags=subprocess.CREATE_NO_WINDOW, timeout=60)
                    status, color = self.tr("dns_done"), C["success"]
                except Exception:
                    status, color = self.tr("dns_fail"), C["danger"]
            else:
                for p in cat.paths:
                    if os.path.isdir(p) or os.path.isfile(p):
                        freed += self._delete_contents(p)
                if freed:
                    status, color = self.tr("cleaned_size", s=self.human_size(freed)), C["success"]
                else:
                    status, color = self.tr("card_none"), C["muted"]

            cat.size = max(0, cat.size - freed)
            self.freed_total += freed
            size_txt = "—" if cat.special else self.human_size(cat.size)
            self.after(0, self._update_card, i, size_txt, status, color)
            if freed:
                self.after(0, self.log, self.tr("log_freed", name=self.cat_name(cat),
                                                s=self.human_size(freed)))
            self.after(0, lambda i=i: self.progress.set((i + 1) / n))
        self.after(0, self._clean_done)

    def _clean_done(self):
        self.lbl_freed.configure(text=self.human_size(self.freed_total))
        self.lbl_status.configure(text=self.tr("status_clean_done"), text_color=C["success"])
        self.log(self.tr("log_clean_done", s=self.human_size(self.freed_total)))
        self._set_busy(False)

    # ---------- أدوات ----------

    def toggle_all(self):
        any_on = any(c.enabled for c in self.categories)
        for card in self.cards:
            target = not any_on
            card["cat"].enabled = target
            (card["switch"].select if target else card["switch"].deselect)()

    def _elevate(self):
        params = " ".join(f'"{a}"' for a in sys.argv)
        try:
            ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
            if ret > 32:
                self.destroy()
            else:
                self.log(self.tr("elevate_cancel"))
        except Exception as ex:
            self.log(self.tr("elevate_fail", e=ex))


def main():
    if sys.platform != "win32":
        print("Windows only / هذا البرنامج لنظام Windows فقط.")
        sys.exit(1)
    try:
        app = App()
        app.mainloop()
    except Exception:
        import traceback

        err = traceback.format_exc()
        try:
            base = (os.path.dirname(sys.executable)
                    if getattr(sys, "frozen", False)
                    else os.path.dirname(os.path.abspath(__file__)))
            with open(os.path.join(base, "CacheMaster_error.log"), "w", encoding="utf-8") as f:
                f.write(err)
        except Exception:
            pass
        try:
            ctypes.windll.user32.MessageBoxW(
                0,
                "حدث خطأ وتم إغلاق البرنامج.\n"
                "An error occurred and the app had to close.\n\n"
                "تم حفظ التفاصيل في ملف: CacheMaster_error.log\n"
                "Details were saved to: CacheMaster_error.log\n\n"
                + err[-1000:],
                "CacheMaster Pro — Error / خطأ",
                0x10,
            )
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
