import customtkinter as ctk
import yt_dlp
import threading
import os
import shutil
import webbrowser
from tkinter import filedialog, messagebox


class YouTubeDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Downloader")
        self.geometry("520x480")
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.is_downloading = False
        self.save_path = os.path.expanduser("~/Downloads")
        self.current_language = "en"
        
        # Language translations
        self.translations = {
            "en": {
                "title": "YouTube Downloader",
                "url_label": "YouTube URL",
                "url_placeholder": "https://youtube.com/watch?v=...",
                "save_to": "Save to:",
                "change": "Change",
                "best_quality": "Best Quality",
                "480p_mp4": "480p MP4",
                "360p_mp4": "360p MP4",
                "audio_only": "Audio Only",
                "download": "Download",
                "downloading": "Downloading...",
                "ready": "Ready",
                "starting": "Starting...",
                "processing": "Processing / Merging...",
                "complete": "✅ Download Complete!",
                "failed": "❌ Download failed",
                "warning": "Warning",
                "enter_url": "Please enter a URL",
                "ffmpeg_warning": "ffmpeg not found",
                "ffmpeg_msg": "ffmpeg wasn't found on PATH. Merging/converting will likely fail.\n\nContinue anyway?",
                "about": "About Us",
                "theme": "Theme",
                "language": "Language",
                "dark": "Dark",
                "light": "Light",
                "english": "English",
                "arabic": "العربية",
                "developer": "Developed & Designed by Medo Hamdani | BizMapper",
                "medo_link": "medohamdani.github.io",
                "bizmapper_link": "bizmapper.github.io"
            },
            "ar": {
                "title": "محمل يوتيوب",
                "url_label": "رابط يوتيوب",
                "url_placeholder": "https://youtube.com/watch?v=...",
                "save_to": "حفظ في:",
                "change": "تغيير",
                "best_quality": "أفضل جودة",
                "480p_mp4": "480p MP4",
                "360p_mp4": "360p MP4",
                "audio_only": "صوت فقط",
                "download": "تحميل",
                "downloading": "جاري التحميل...",
                "ready": "جاهز",
                "starting": "جاري البدء...",
                "processing": "جاري المعالجة / الدمج...",
                "complete": "✅ اكتمل التحميل!",
                "failed": "❌ فشل التحميل",
                "warning": "تحذير",
                "enter_url": "الرجاء إدخال رابط",
                "ffmpeg_warning": "لم يتم العثور على ffmpeg",
                "ffmpeg_msg": "لم يتم العثور على ffmpeg في المسار. من المرجح أن يفشل الدمج/التحويل.\n\nهل تريد المتابعة على أي حال؟",
                "about": "من نحن",
                "theme": "المظهر",
                "language": "اللغة",
                "dark": "داكن",
                "light": "فاتح",
                "english": "English",
                "arabic": "العربية",
                "developer": "تم التطوير والتصميم بواسطة ميدو حمداني | بيز مابر",
                "medo_link": "medohamdani.github.io",
                "bizmapper_link": "bizmapper.github.io"
            }
        }

        # --- Top Bar with Settings ---
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(pady=(10, 5), padx=10, fill="x")
        
        # Theme toggle
        ctk.CTkLabel(top_frame, text=self._t("theme") + ":", font=("Segoe UI", 12)).pack(side="left", padx=(0, 5))
        self.theme_var = ctk.StringVar(value="dark")
        theme_seg = ctk.CTkSegmentedButton(top_frame, values=["dark", "light"], variable=self.theme_var,
                                            command=self._toggle_theme, height=28)
        theme_seg.pack(side="left", padx=(0, 15))
        theme_seg.set("dark")
        
        # Language toggle
        ctk.CTkLabel(top_frame, text=self._t("language") + ":", font=("Segoe UI", 12)).pack(side="left", padx=(0, 5))
        self.lang_var = ctk.StringVar(value="en")
        lang_seg = ctk.CTkSegmentedButton(top_frame, values=["en", "ar"], variable=self.lang_var,
                                           command=self._toggle_language, height=28)
        lang_seg.pack(side="left")
        lang_seg.set("en")
        
        # About button
        ctk.CTkButton(top_frame, text=self._t("about"), width=80, height=28,
                      command=self._show_about).pack(side="right")

        # --- URL Input ---
        ctk.CTkLabel(self, text=self._t("url_label"), font=("Segoe UI", 14)).pack(pady=(10, 5))
        self.url_entry = ctk.CTkEntry(self, width=420, placeholder_text=self._t("url_placeholder"))
        self.url_entry.pack(pady=5)

        # --- Save Path ---
        path_frame = ctk.CTkFrame(self, fg_color="transparent")
        path_frame.pack(pady=5)
        self.path_label = ctk.CTkLabel(
            path_frame,
            text=f"{self._t('save_to')} {self._shorten_path(self.save_path)}",
            font=("Segoe UI", 12), text_color="gray"
        )
        self.path_label.pack(side="left")
        ctk.CTkButton(path_frame, text=self._t("change"), width=70, height=28,
                      command=self._select_folder).pack(side="right", padx=(10, 0))

        # --- Format Selection ---
        format_frame = ctk.CTkFrame(self, fg_color="transparent")
        format_frame.pack(pady=5)
        self.format_var = ctk.StringVar(value="best")
        self.format_buttons = []
        for text_key, value in [("best_quality", "best"), ("480p_mp4", "480mp4"),
                                ("360p_mp4", "360mp4"), ("audio_only", "audio")]:
            btn = ctk.CTkRadioButton(format_frame, text=self._t(text_key), variable=self.format_var,
                               value=value)
            btn.pack(side="left", padx=8)
            self.format_buttons.append(btn)

        # --- Download Button ---
        self.download_btn = ctk.CTkButton(self, text=self._t("download"), width=200, height=40,
                                           font=("Segoe UI", 16, "bold"),
                                           command=self._start_download)
        self.download_btn.pack(pady=15)

        # --- Progress ---
        self.progress_bar = ctk.CTkProgressBar(self, width=420)
        self.progress_bar.pack(pady=(0, 5))
        self.progress_bar.set(0)
        self.status_label = ctk.CTkLabel(self, text=self._t("ready"), font=("Segoe UI", 12), text_color="gray")
        self.status_label.pack()

        # --- Environment diagnostics (ffmpeg / JS runtime) ---
        self.env_label = ctk.CTkLabel(self, text="", font=("Segoe UI", 11), text_color="#FFA500",
                                       wraplength=460, justify="left")
        self.env_label.pack(pady=(8, 0))
        self._check_environment()

    # ------------------------------------------------------------------
    # Environment checks
    # ------------------------------------------------------------------
    def _check_environment(self):
        """Warn up-front about missing ffmpeg or a missing JS runtime instead
        of letting the user hit a cryptic error only after clicking Download."""
        warnings = []

        if shutil.which("ffmpeg") is None:
            warnings.append(
                "⚠ ffmpeg not found on PATH — merging video+audio and MP3 "
                "extraction will fail. Install ffmpeg and make sure it's on PATH."
            )

        # YouTube now requires an external JS runtime to solve its
        # signature/JS challenges (yt-dlp >= 2025.11.12). Deno is checked
        # first since yt-dlp enables it by default.
        self.js_runtime = None
        for runtime in ("deno", "node", "bun", "qjs"):
            path = shutil.which(runtime)
            if path:
                self.js_runtime = runtime
                break

        if self.js_runtime is None:
            warnings.append(
                "⚠ No JS runtime (deno/node/bun/quickjs) found on PATH. YouTube "
                "requires one to fetch most formats — install Deno "
                "(https://docs.deno.com) for best results."
            )

        try:
            ydlp_version = yt_dlp.version.__version__
        except Exception:
            ydlp_version = "unknown"
        self._ydlp_version = ydlp_version

        if warnings:
            self.env_label.configure(text="\n".join(warnings))
        else:
            self.env_label.configure(text=f"yt-dlp {ydlp_version} · JS runtime: {self.js_runtime} · ffmpeg OK",
                                      text_color="gray")

    def _t(self, key):
        """Get translation for a key based on current language"""
        return self.translations.get(self.current_language, {}).get(key, key)

    def _toggle_theme(self, value):
        """Toggle between dark and light theme"""
        ctk.set_appearance_mode(value)

    def _toggle_language(self, value):
        """Toggle between English and Arabic"""
        self.current_language = value
        
        # Update window title for RTL support
        if value == "ar":
            self.title(self._t("title"))
        else:
            self.title(self._t("title"))
        
        # Update all UI text
        self._update_ui_text()

    def _update_ui_text(self):
        """Update all UI text based on current language"""
        # Update top bar buttons
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkFrame):
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkLabel):
                        current_text = child.cget("text")
                        if ":" in current_text:
                            prefix = current_text.split(":")[0]
                            if prefix == self._t("theme") or prefix == self._t("language"):
                                pass  # Keep as is
                    elif isinstance(child, ctk.CTkButton):
                        if child.cget("text") == self.translations["en"]["about"] or child.cget("text") == self.translations["ar"]["about"]:
                            child.configure(text=self._t("about"))
        
        # Update URL label
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkLabel) and widget.cget("text") in [self.translations["en"]["url_label"], self.translations["ar"]["url_label"]]:
                widget.configure(text=self._t("url_label"))
                break
        
        # Update URL entry placeholder
        self.url_entry.configure(placeholder_text=self._t("url_placeholder"))
        
        # Update path label
        self.path_label.configure(text=f"{self._t('save_to')} {self._shorten_path(self.save_path)}")
        
        # Update format radio buttons
        for i, (text_key, _) in enumerate([("best_quality", "best"), ("480p_mp4", "480mp4"),
                                            ("360p_mp4", "360mp4"), ("audio_only", "audio")]):
            if i < len(self.format_buttons):
                self.format_buttons[i].configure(text=self._t(text_key))
        
        # Update download button
        if not self.is_downloading:
            self.download_btn.configure(text=self._t("download"))
        else:
            self.download_btn.configure(text=self._t("downloading"))
        
        # Update status label if ready
        if self.progress_bar.get() == 0 and not self.is_downloading:
            self.status_label.configure(text=self._t("ready"))

    def _show_about(self):
        """Show About Us dialog"""
        about_window = ctk.CTkToplevel(self)
        about_window.title(self._t("about"))
        about_window.geometry("400x250")
        about_window.resizable(False, False)
        
        # Center the window
        about_window.transient(self)
        about_window.grab_set()
        
        # Developer info
        ctk.CTkLabel(about_window, text=self._t("developer"), 
                     font=("Segoe UI", 14, "bold")).pack(pady=(20, 10))
        
        # Links frame
        links_frame = ctk.CTkFrame(about_window, fg_color="transparent")
        links_frame.pack(pady=10)
        
        # Medo Hamdani link
        ctk.CTkLabel(links_frame, text="Medo Hamdani: ", font=("Segoe UI", 12)).pack(side="left")
        medo_btn = ctk.CTkButton(links_frame, text=self._t("medo_link"), width=150, height=28,
                                  command=lambda: webbrowser.open("https://" + self._t("medo_link")))
        medo_btn.pack(side="left")
        
        links_frame2 = ctk.CTkFrame(about_window, fg_color="transparent")
        links_frame2.pack(pady=5)
        
        # BizMapper link
        ctk.CTkLabel(links_frame2, text="BizMapper: ", font=("Segoe UI", 12)).pack(side="left")
        biz_btn = ctk.CTkButton(links_frame2, text=self._t("bizmapper_link"), width=150, height=28,
                                 command=lambda: webbrowser.open("https://" + self._t("bizmapper_link")))
        biz_btn.pack(side="left")
        
        # Close button
        ctk.CTkButton(about_window, text="✕", width=40, height=30,
                      command=about_window.destroy).pack(pady=(20, 10))

    def _shorten_path(self, path):
        return path if len(path) < 48 else "..." + path[-45:]

    def _select_folder(self):
        folder = filedialog.askdirectory(initialdir=self.save_path)
        if folder:
            self.save_path = folder
            self.path_label.configure(text=f"{self._t('save_to')} {self._shorten_path(folder)}")

    def _get_ydl_opts(self):
        fmt = self.format_var.get()
        opts = {
            "outtmpl": os.path.join(self.save_path, "%(title)s.%(ext)s"),
            "quiet": True,
            "noplaylist": True,
            "progress_hooks": [self._on_progress],
            "merge_output_format": "mp4",
        }

        ffmpeg_path = shutil.which("ffmpeg")
        if ffmpeg_path:
            opts["ffmpeg_location"] = ffmpeg_path

        # Only touch js_runtimes / remote_components if a real yt-dlp build
        # supports them (older versions will ignore unknown keys, but we
        # avoid passing invalid values either way). NEVER pass None as a
        # runtime's config value -- yt-dlp expects a dict (possibly empty),
        # not None, and will choke on it internally.
        if self.js_runtime:
            opts["js_runtimes"] = {self.js_runtime: {}}
        # Let yt-dlp auto-download the EJS challenge-solver scripts from
        # GitHub if they aren't already bundled/installed locally.
        opts["remote_components"] = {"ejs:github"}

        if fmt == "best":
            opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        elif fmt == "480mp4":
            opts["format"] = "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best[height<=480]"
        elif fmt == "360mp4":
            opts["format"] = "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best[height<=360]"
        elif fmt == "audio":
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]

        return opts

    def _start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning(self._t("warning"), self._t("enter_url"))
            return
        if self.is_downloading:
            return

        if shutil.which("ffmpeg") is None:
            proceed = messagebox.askyesno(
                self._t("ffmpeg_warning"),
                self._t("ffmpeg_msg")
            )
            if not proceed:
                return

        self.is_downloading = True
        self.download_btn.configure(state="disabled", text=self._t("downloading"))
        self.progress_bar.set(0)
        self.status_label.configure(text=self._t("starting"), text_color="#1E90FF")
        threading.Thread(target=self._download_worker, args=(url,), daemon=True).start()

    def _download_worker(self, url):
        error_msg = None
        success = False
        try:
            with yt_dlp.YoutubeDL(self._get_ydl_opts()) as ydl:
                ydl.download([url])
            success = True
        except Exception as exc:
            # Capture the error string here, before leaving the except block.
            error_msg = str(exc)

        if success:
            self.after(0, self._on_success)
        else:
            # No lambda closure over the exception object itself -- pass
            # the already-captured string as a default arg.
            self.after(0, lambda msg=error_msg: self._on_failure(msg))

    def _on_progress(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            pct = downloaded / total if total > 0 else 0
            speed = d.get("_speed_str", "?")
            eta = d.get("_eta_str", "?")
            self.after(0, lambda p=pct, s=speed, e=eta: self._update_progress(p, s, e))
        elif d["status"] == "finished":
            self.after(0, lambda: self.progress_bar.set(1))
            self.after(0, lambda: self.status_label.configure(
                text=self._t("processing"), text_color="#FFA500"))

    def _update_progress(self, pct, speed, eta):
        self.progress_bar.set(pct)
        self.status_label.configure(text=f"{pct:.0%} | {speed} | ETA: {eta}", text_color="#1E90FF")

    def _on_success(self):
        self.is_downloading = False
        self.download_btn.configure(state="normal", text=self._t("download"))
        self.progress_bar.set(1)
        self.status_label.configure(text=self._t("complete"), text_color="#00C853")

    def _on_failure(self, error_msg):
        self.is_downloading = False
        self.download_btn.configure(state="normal", text=self._t("download"))
        self.progress_bar.set(0)
        # Show the full error in a dialog (truncating in the status label
        # was hiding the actually-useful part of yt-dlp's messages).
        self.status_label.configure(text=self._t("failed"), text_color="#FF4444")
        messagebox.showerror(self._t("failed"), error_msg or "Unknown error")


if __name__ == "__main__":
    app = YouTubeDownloader()
    app.mainloop()
