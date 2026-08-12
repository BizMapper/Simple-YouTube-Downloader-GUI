import customtkinter as ctk
import yt_dlp
import threading
import os
import shutil
from tkinter import filedialog, messagebox


class YouTubeDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Downloader")
        self.geometry("520x400")
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.is_downloading = False
        self.save_path = os.path.expanduser("~/Downloads")

        # --- URL Input ---
        ctk.CTkLabel(self, text="YouTube URL", font=("Segoe UI", 14)).pack(pady=(20, 5))
        self.url_entry = ctk.CTkEntry(self, width=420, placeholder_text="https://youtube.com/watch?v=...")
        self.url_entry.pack(pady=5)

        # --- Save Path ---
        path_frame = ctk.CTkFrame(self, fg_color="transparent")
        path_frame.pack(pady=5)
        self.path_label = ctk.CTkLabel(
            path_frame,
            text=f"Save to: {self._shorten_path(self.save_path)}",
            font=("Segoe UI", 12), text_color="gray"
        )
        self.path_label.pack(side="left")
        ctk.CTkButton(path_frame, text="Change", width=70, height=28,
                      command=self._select_folder).pack(side="right", padx=(10, 0))

        # --- Format Selection ---
        format_frame = ctk.CTkFrame(self, fg_color="transparent")
        format_frame.pack(pady=5)
        self.format_var = ctk.StringVar(value="best")
        for text, value in [("Best Quality", "best"), ("480p MP4", "480mp4"),
                            ("360p MP4", "360mp4"), ("Audio Only", "audio")]:
            ctk.CTkRadioButton(format_frame, text=text, variable=self.format_var,
                               value=value).pack(side="left", padx=8)

        # --- Download Button ---
        self.download_btn = ctk.CTkButton(self, text="Download", width=200, height=40,
                                           font=("Segoe UI", 16, "bold"),
                                           command=self._start_download)
        self.download_btn.pack(pady=15)

        # --- Progress ---
        self.progress_bar = ctk.CTkProgressBar(self, width=420)
        self.progress_bar.pack(pady=(0, 5))
        self.progress_bar.set(0)
        self.status_label = ctk.CTkLabel(self, text="Ready", font=("Segoe UI", 12), text_color="gray")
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

    def _shorten_path(self, path):
        return path if len(path) < 48 else "..." + path[-45:]

    def _select_folder(self):
        folder = filedialog.askdirectory(initialdir=self.save_path)
        if folder:
            self.save_path = folder
            self.path_label.configure(text=f"Save to: {self._shorten_path(folder)}")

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
            messagebox.showwarning("Warning", "Please enter a URL")
            return
        if self.is_downloading:
            return

        if shutil.which("ffmpeg") is None:
            proceed = messagebox.askyesno(
                "ffmpeg not found",
                "ffmpeg wasn't found on PATH. Merging/converting will likely fail.\n\n"
                "Continue anyway?"
            )
            if not proceed:
                return

        self.is_downloading = True
        self.download_btn.configure(state="disabled", text="Downloading...")
        self.progress_bar.set(0)
        self.status_label.configure(text="Starting...", text_color="#1E90FF")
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
                text="Processing / Merging...", text_color="#FFA500"))

    def _update_progress(self, pct, speed, eta):
        self.progress_bar.set(pct)
        self.status_label.configure(text=f"{pct:.0%} | {speed} | ETA: {eta}", text_color="#1E90FF")

    def _on_success(self):
        self.is_downloading = False
        self.download_btn.configure(state="normal", text="Download")
        self.progress_bar.set(1)
        self.status_label.configure(text="✅ Download Complete!", text_color="#00C853")

    def _on_failure(self, error_msg):
        self.is_downloading = False
        self.download_btn.configure(state="normal", text="Download")
        self.progress_bar.set(0)
        # Show the full error in a dialog (truncating in the status label
        # was hiding the actually-useful part of yt-dlp's messages).
        self.status_label.configure(text="❌ Download failed", text_color="#FF4444")
        messagebox.showerror("Download failed", error_msg or "Unknown error")


if __name__ == "__main__":
    app = YouTubeDownloader()
    app.mainloop()
