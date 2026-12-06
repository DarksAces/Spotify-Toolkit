import customtkinter as ctk
import os
import sys
import subprocess
import threading
import queue
import time
import runpy
import io
import difflib # Forzamos la inclusión para PyInstaller
import locale
from PIL import Image
from dotenv import load_dotenv
import tqdm
import spotipy
from utils.auth import get_cache_path, SpotifyAuthError

from utils.progress_line import is_blank_console_line, parse_progress_line

# --- CORRECCIÓN DE CODIFICACIÓN PARA EMOJIS EN WINDOWS ---
if sys.stdout is not None and hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

def get_base_path():
    if hasattr(sys, '_MEIPASS'):
        return os.path.dirname(sys.executable)
    return os.path.abspath(os.path.dirname(__file__))

def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- INTERNATIONALIZATION (i18n) ---
def get_system_lang():
    try:
        lang = locale.getlocale()[0]
        if lang and lang.lower().startswith('es'):
            return 'es'
    except:
        pass
    return 'en'

LANG = get_system_lang()

TEXTS = {
    'es': {
        'title': "Spotify Toolkit v1.2.0",
        'sidebar_home': "Inicio",
        'sidebar_clean': "Limpieza",
        'sidebar_organize': "Organizar",
        'sidebar_utils': "Herramientas",
        'sidebar_stats': "Estadísticas",
        'ready': "✅ Sistema listo",
        'no_creds': "⚠️ Credenciales no encontradas (.env)",
        'welcome_title': "Spotify Toolkit",
        'welcome_desc': "Tus herramientas están listas. Elige una del menú lateral.",
        'clean_title': "Limpieza y Orden",
        'organize_title': "Organización",
        'utils_title': "Utilidades y Respaldo",
        'stats_title': "Estadísticas y Análisis",
        'btn_delete_duplicates': "Borrar Duplicados",
        'desc_delete_duplicates': "Busca y elimina canciones repetidas en tus playlists para mantenerlas limpias.",
        'btn_dead_tracks': "Detectar Canciones Muertas",
        'desc_dead_tracks': "Busca canciones no disponibles por licencias.",
        'btn_separate_genres': "Separar por Géneros",
        'desc_separate_genres': "Crea listas separadas por géneros.",
        'btn_separate_artists': "Separar por Artistas",
        'desc_separate_artists': "Playlists individuales por artista.",
        'btn_reorder_tracks': "Mover Artista al Final",
        'desc_reorder_tracks': "Mueve un artista específico al final.",
        'btn_trend_reports': "Informe de Tendencias",
        'desc_trend_reports': "Informe de tus géneros más escuchados.",
        'btn_artist_extractor': "Extraer Artistas",
        'desc_artist_extractor': "Lista de artistas en una playlist.",
        'btn_playlist_time': "Duración Playlist",
        'desc_playlist_time': "Calcula el tiempo total exacto.",
        'btn_top_tracks': "Top Canciones",
        'desc_top_tracks': "Tus canciones más escuchadas.",
        'btn_smart_shuffle': "Smart Shuffle",
        'desc_smart_shuffle': "Mezcla evitando artistas seguidos.",
        'btn_metadata_export': "Exportar Metadatos",
        'desc_metadata_export': "Exporta una playlist a CSV o JSON para usar en otras plataformas.",
        'btn_playlist_merger': "Fusionar Playlists",
        'desc_playlist_merger': "Une varias listas en una nueva.",
        'btn_mood_mixer': "Mood Mixer",
        'desc_mood_mixer': "Mezcla por estado de ánimo.",
        'btn_discovery_engine': "Discovery Engine",
        'desc_discovery_engine': "Busca canciones y obtén recomendaciones.",
        'btn_library_backup': "Copia de Seguridad",
        'desc_library_backup': "Respalda toda tu biblioteca.",
        'btn_logout': "Cerrar Sesión",
        'desc_logout': "¿Quieres cerrar sesión?",
        'input_placeholder': "Escribir aquí...",
        'btn_send': "Enviar",
        'btn_cancel': "Cancelar",
        'running': "\n🚀 Iniciando:",
        'finished': "\n✅ Proceso terminado",
        'cancelled': "\n🛑 Proceso cancelado.",
        'already_running': "\n⚠️ Ya hay una herramienta en ejecución.",
        'error_input': "❌ Error al enviar input: ",
        'error_fatal': "❌ Error fatal en script: "
    },
    'en': {
        'title': "Spotify Toolkit v1.2.0",
        'sidebar_home': "Home",
        'sidebar_clean': "Clean",
        'sidebar_organize': "Organize",
        'sidebar_utils': "Utilities",
        'sidebar_stats': "Statistics",
        'ready': "✅ System ready",
        'no_creds': "⚠️ Credentials not found (.env)",
        'welcome_title': "Spotify Toolkit",
        'welcome_desc': "Your tools are ready. Choose one from the sidebar.",
        'clean_title': "Cleaning & Order",
        'organize_title': "Organization",
        'utils_title': "Utilities & Backup",
        'stats_title': "Stats & Analysis",
        'btn_delete_duplicates': "Delete Duplicates",
        'desc_delete_duplicates': "Find and remove repeated songs in your playlists to keep them clean.",
        'btn_dead_tracks': "Dead Tracks Detector",
        'desc_dead_tracks': "Find tracks unavailable due to licensing.",
        'btn_separate_genres': "Separate by Genres",
        'desc_separate_genres': "Create separate lists by genre.",
        'btn_separate_artists': "Separate by Artists",
        'desc_separate_artists': "Individual playlists per artist.",
        'btn_reorder_tracks': "Move Artist to End",
        'desc_reorder_tracks': "Move specific artist to the end.",
        'btn_trend_reports': "Trend Reports",
        'desc_trend_reports': "Report of your top genres.",
        'btn_artist_extractor': "Extract Artists",
        'desc_artist_extractor': "List of artists in a playlist.",
        'btn_playlist_time': "Playlist Duration",
        'desc_playlist_time': "Calculate exact playback time.",
        'btn_top_tracks': "Top Tracks",
        'desc_top_tracks': "Your most listened tracks.",
        'btn_smart_shuffle': "Smart Shuffle",
        'desc_smart_shuffle': "Shuffle avoiding repeated artists.",
        'btn_metadata_export': "Export Metadata",
        'desc_metadata_export': "Export a playlist to CSV or JSON for use on other platforms.",
        'btn_playlist_merger': "Playlist Merger",
        'desc_playlist_merger': "Combine multiple lists into a new one.",
        'btn_mood_mixer': "Mood Mixer",
        'desc_mood_mixer': "Mix based on your mood.",
        'btn_discovery_engine': "Discovery Engine",
        'desc_discovery_engine': "Search songs and get recommendations.",
        'btn_library_backup': "Library Backup",
        'desc_library_backup': "Backup your entire library.",
        'btn_logout': "Logout",
        'desc_logout': "Do you want to logout?",
        'input_placeholder': "Type here...",
        'btn_send': "Send",
        'btn_cancel': "Cancel",
        'running': "\n🚀 Starting:",
        'finished': "\n✅ Process finished",
        'cancelled': "\n🛑 Process cancelled.",
        'already_running': "\n⚠️ Another tool is already running.",
        'error_input': "❌ Error sending input: ",
        'error_fatal': "❌ Fatal error in script: "
    }
}

T = TEXTS[LANG]

# --- SISTEMA DE CREDENCIALES PLUG & PLAY ---
load_dotenv() # [CREDENTIALS_MARKER]

def check_credentials():
    # PKCE flow only requires the client ID — no secret is needed.
    return bool(os.getenv('SPOTIFY_CLIENT_ID', '').strip())

ctk.set_appearance_mode("dark")

class SpotifyToolkitApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(T['title'])
        self.geometry("1000x850")

        # Official Spotify Hex Palette
        self.bg_color = "#121212"      # Main content background
        self.sidebar_color = "#000000" # True black sidebar
        self.accent_color = "#1DB954"  # Spotify Green
        self.hover_color = "#1ed760"    # Lighter Green
        self.text_color = "#FFFFFF"
        self.subtext_color = "#B3B3B3"
        self.card_color = "#181818"    # Subtle card background

        self.configure(fg_color=self.bg_color)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.font_title = ctk.CTkFont(family="Inter", size=32, weight="bold")
        self.font_sidebar = ctk.CTkFont(family="Inter", size=14, weight="bold")
        self.font_subtitle = ctk.CTkFont(family="Inter", size=16, weight="bold")
        self.font_desc = ctk.CTkFont(family="Inter", size=13)
        
        self.is_running = False
        self.input_queue = queue.Queue()
        self.stop_event = threading.Event()

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=self.sidebar_color)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Toolkit", font=ctk.CTkFont(size=26, weight="bold"), text_color=self.text_color)
        self.logo_label.grid(row=0, column=0, padx=25, pady=(40, 30), sticky="w")

        # Utility to create buttons with consistent spacing
        self.nav_buttons = {}
        self.nav_indicators = {}
        def make_nav_btn(text, cmd, row, key):
            # Container for button + indicator
            container = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
            container.grid(row=row, column=0, padx=0, pady=2, sticky="ew")
            container.grid_columnconfigure(1, weight=1)

            # Indicator (the green vertical bar)
            indicator = ctk.CTkFrame(container, width=4, height=28, fg_color="transparent", corner_radius=2)
            indicator.grid(row=0, column=0, padx=(0, 5), sticky="w")
            self.nav_indicators[key] = indicator

            btn = ctk.CTkButton(container, text=text, command=cmd, 
                                fg_color="transparent", text_color=self.subtext_color, 
                                hover_color="#282828", anchor="w", 
                                font=self.font_sidebar, height=45, corner_radius=8)
            btn.grid(row=0, column=1, padx=(0, 10), sticky="ew")
            self.nav_buttons[key] = btn
            return btn

        self.home_button = make_nav_btn("  🏠  " + T['sidebar_home'], self.show_home, 1, "home")
        self.clean_button = make_nav_btn("  ✨  " + T['sidebar_clean'], self.show_clean, 2, "clean")
        self.organize_button = make_nav_btn("  📁  " + T['sidebar_organize'], self.show_organize, 3, "organize")
        self.utils_button = make_nav_btn("  🔧  " + T['sidebar_utils'], self.show_utils, 4, "utils")
        self.stats_button = make_nav_btn("  📊  " + T['sidebar_stats'], self.show_stats, 5, "stats")

        # Language Toggle at the bottom
        self.lang_btn = ctk.CTkButton(self.sidebar_frame, text="🌐 EN / ES", command=self.toggle_language,
                                      fg_color="transparent", text_color=self.subtext_color,
                                      hover_color="#282828", font=ctk.CTkFont(size=11), height=30)
        self.lang_btn.grid(row=6, column=0, padx=10, pady=20, sticky="s")

        # Language Toggle Button
        self.lang_btn = ctk.CTkButton(self.sidebar_frame, text="🌐 EN / ES", command=self.toggle_language,
                                      fg_color="transparent", text_color=self.subtext_color,
                                      hover_color="#282828", font=ctk.CTkFont(size=11), height=30)
        self.lang_btn.grid(row=6, column=0, padx=10, pady=(0, 5), sticky="s")

        # Logout Button at the bottom
        self.logout_btn = ctk.CTkButton(self.sidebar_frame, text="  🚪  " + T['btn_logout'], command=self.logout,
                                      fg_color="transparent", text_color="#FF4B4B",
                                      hover_color="#282828", font=self.font_sidebar, height=45, corner_radius=8)
        self.logout_btn.grid(row=7, column=0, padx=10, pady=(0, 20), sticky="s")
        self.sidebar_frame.grid_rowconfigure(7, weight=0)
        self.sidebar_frame.grid_rowconfigure(6, weight=0)
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        # Main Container
        self.main_frame = ctk.CTkFrame(self, fg_color=self.bg_color)
        self.main_frame.grid(row=0, column=1, padx=30, pady=30, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1) 
        self.main_frame.grid_rowconfigure(1, weight=0) 

        self.content_frame = ctk.CTkScrollableFrame(self.main_frame, fg_color="transparent")
        self.content_frame.grid(row=0, column=0, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)

        # Log Area
        self.log_container = ctk.CTkFrame(self.main_frame, fg_color="#181818", corner_radius=10)
        self.log_container.grid(row=1, column=0, sticky="ew", pady=(20, 0))
        self.log_container.grid_columnconfigure(0, weight=1)

        self.log_textbox = ctk.CTkTextbox(self.log_container, height=280, font=("Consolas", 12), state="disabled", fg_color="transparent", text_color="#E0E0E0")
        self.log_textbox.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="ew")
        
        # Configure color tags
        self.log_textbox.tag_config("success", foreground="#1DB954") # Spotify Green
        self.log_textbox.tag_config("error", foreground="#FF4B4B")   # Soft Red
        self.log_textbox.tag_config("warning", foreground="#FFD700") # Gold
        self.log_textbox.tag_config("info", foreground="#53B2FF")    # Bright Blue
        
        self.input_frame = ctk.CTkFrame(self.log_container, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.command_entry = ctk.CTkEntry(self.input_frame, placeholder_text=T['input_placeholder'], height=40, corner_radius=20, border_color="#333333", fg_color="#2A2A2A")
        self.command_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.command_entry.bind("<Return>", lambda e: self.send_input_to_script())

        # Progress Bar (Now inside a hidden/visible container if needed, but we'll keep it always visible for now)
        self.progress_bar = ctk.CTkProgressBar(self.log_container, height=6, corner_radius=3, progress_color=self.accent_color, fg_color="#333333")
        self.progress_bar.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")
        self.progress_bar.set(0)

        self.send_button = ctk.CTkButton(self.input_frame, text=T['btn_send'], width=100, corner_radius=20, command=self.send_input_to_script, state="disabled", fg_color=self.accent_color, hover_color=self.hover_color, text_color="#000000", font=ctk.CTkFont(weight="bold"))
        self.send_button.grid(row=0, column=1)

        self.stop_button = ctk.CTkButton(self.input_frame, text=T['btn_cancel'], width=100, corner_radius=20, fg_color="#333333", hover_color="#444444", command=self.stop_current_process, state="disabled", font=ctk.CTkFont(weight="bold"))
        self.stop_button.grid(row=0, column=2, padx=(10, 0))

        if check_credentials():
            self.add_log(T['ready'])
        else:
            self.add_log(T['no_creds'])

        self.show_home()

    def set_active_nav(self, active_key):
        """Highlights the active sidebar button and hides all others."""
        for key, btn in self.nav_buttons.items():
            indicator = self.nav_indicators[key]
            if key == active_key:
                btn.configure(text_color=self.text_color)
                indicator.configure(fg_color=self.accent_color)
            else:
                btn.configure(text_color=self.subtext_color)
                indicator.configure(fg_color="transparent")

    def toggle_language(self):
        global LANG, T
        LANG = 'en' if LANG == 'es' else 'es'
        T = TEXTS[LANG]
        self.title(T['title'])
        # Refresh sidebar nav button labels
        self.home_button.configure(text="  🏠  " + T['sidebar_home'])
        self.clean_button.configure(text="  ✨  " + T['sidebar_clean'])
        self.organize_button.configure(text="  📁  " + T['sidebar_organize'])
        self.utils_button.configure(text="  🛠️  " + T['sidebar_utils'])
        self.stats_button.configure(text="  📊  " + T['sidebar_stats'])
        self.logout_btn.configure(text="  🚪  " + T['btn_logout'])
        # Refresh current view
        if hasattr(self, 'current_view'):
            getattr(self, f"show_{self.current_view}")()
        else:
            self.show_home()

    def logout(self):
        try:
            # Token cache now lives in the OS app-data directory, not the project root.
            cache_path = get_cache_path()
            if os.path.exists(cache_path):
                os.remove(cache_path)
            self.add_log("👋 Cerrando sesión y reiniciando...")
            # Restart the app
            os.execl(sys.executable, sys.executable, *sys.argv)
        except Exception as e:
            self.add_log(f"❌ Error al cerrar sesión: {e}")

    def add_log(self, text):
        def _append():
            self.log_textbox.configure(state="normal")
            self.log_textbox.insert("end", text + "\n")
            self.log_textbox.configure(state="disabled")
            self.log_textbox.see("end")
        self.after(0, _append)

    def add_log_raw(self, text):
        """Adds text to the console, filtering out progress markers and handling artifacts."""
        def _append():
            # Buffering logic could be here, but for now we filter common patterns
            if "PROG:" in text:
                try:
                    import re
                    match = re.search(r'PROG:(\d+)', text)
                    if match:
                        val = int(match.group(1)) / 100.0
                        self.progress_bar.set(val)
                    # If the line is ONLY a progress marker (possibly with whitespace), don't print it
                    if re.fullmatch(r'\s*PROG:\d+\s*', text):
                        return
                except:
                    pass

            self.log_textbox.configure(state="normal")
            
            # Clean up text: replace \r\n with \n, or handle \r if needed
            clean_text = text.replace('\r', '')
            
            # Determine tag based on content
            tag = None
            if "✅" in clean_text: tag = "success"
            elif "❌" in clean_text or "🛑" in clean_text: tag = "error"
            elif "⚠️" in clean_text: tag = "warning"
            elif "🚀" in clean_text or "🔍" in clean_text: tag = "info"
            
            self.log_textbox.insert("end", clean_text, tag)
            self.log_textbox.configure(state="disabled")
            self.log_textbox.see("end")
        self.after(0, _append)

    def send_input_to_script(self):
        if self.is_running:
            cmd = self.command_entry.get()
            try:
                self.input_queue.put(cmd + "\n")
                self.add_log(f"> {cmd}")
                self.command_entry.delete(0, "end")
            except Exception as e:
                self.add_log(f"{T['error_input']}{e}")

    def stop_current_process(self):
        if self.is_running:
            self.stop_event.set()
            self.input_queue.put(None)
            self.add_log(T['cancelled'])

    def run_script_thread(self, script_path):
        if self.is_running:
            self.add_log(T['already_running'])
            return

        self.is_running = True
        self.stop_event.clear()
        while not self.input_queue.empty():
            try:
                self.input_queue.get_nowait()
            except queue.Empty:
                break

        app = self

        class _GuiStdout:
            def write(self, text):
                if app.stop_event.is_set():
                    raise KeyboardInterrupt("Cancelled by user")
                if text:
                    app.add_log_raw(text)
                return len(text)

            def flush(self):
                pass

            def isatty(self):
                return False

        class _GuiStdin:
            def readline(self):
                val = app.input_queue.get()
                if val is None or app.stop_event.is_set():
                    raise KeyboardInterrupt("Cancelled by user")
                return val

        def run():
            self.after(0, lambda: self.send_button.configure(state="normal"))
            self.after(0, lambda: self.stop_button.configure(state="normal"))
            self.after(0, self.command_entry.focus)
            self.after(0, lambda: self.progress_bar.set(0))
            abs_script_path = get_resource_path(script_path)
            self.add_log(f"{T['running']} {os.path.basename(script_path)}")

            orig_stdout, orig_stderr, orig_stdin = sys.stdout, sys.stderr, sys.stdin
            orig_cwd = os.getcwd()

            try:
                if not os.path.exists(abs_script_path):
                    raise FileNotFoundError(abs_script_path)

                base_dir = sys._MEIPASS if hasattr(sys, '_MEIPASS') else get_base_path()
                if base_dir not in sys.path:
                    sys.path.insert(0, base_dir)

                sys.stdout = _GuiStdout()
                sys.stderr = sys.stdout
                sys.stdin = _GuiStdin()
                os.chdir(os.path.dirname(abs_script_path))

                orig_argv = sys.argv[:]
                sys.argv = [abs_script_path]
                try:
                    runpy.run_path(abs_script_path, run_name="__main__")
                finally:
                    sys.argv = orig_argv
            except (KeyboardInterrupt, SystemExit):
                pass
            except Exception as e:
                app.add_log(f"{T['error_fatal']}{e}")
            finally:
                sys.stdout, sys.stderr, sys.stdin = orig_stdout, orig_stderr, orig_stdin
                try:
                    os.chdir(orig_cwd)
                except Exception:
                    pass
                self.is_running = False
                self.add_log(T['finished'])
                self.after(0, lambda: self.send_button.configure(state="disabled"))
                self.after(0, lambda: self.stop_button.configure(state="disabled"))

        threading.Thread(target=run, daemon=True).start()

    def clear_content_frame(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_home(self):
        self.current_view = "home"
        self.set_active_nav("home")
        self.clear_content_frame()
        ctk.CTkLabel(self.content_frame, text=T['welcome_title'], font=self.font_title, text_color=self.text_color).grid(row=0, column=0, pady=(0, 10), sticky="w")
        ctk.CTkLabel(self.content_frame, text=T['welcome_desc'], font=self.font_subtitle, text_color=self.subtext_color).grid(row=1, column=0, sticky="nw")

    def add_tool_card(self, name, desc, path, row, col):
        # Card Container
        card = ctk.CTkFrame(self.content_frame, fg_color=self.card_color, corner_radius=12, border_width=1, border_color="#2A2A2A")
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)

        # Title
        title_lbl = ctk.CTkLabel(card, text=name, font=self.font_subtitle, text_color=self.accent_color, anchor="w")
        title_lbl.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        # Description
        desc_lbl = ctk.CTkLabel(card, text=desc, font=self.font_desc, text_color=self.subtext_color, wraplength=280, justify="left", anchor="nw")
        desc_lbl.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nw")

        # Button
        btn = ctk.CTkButton(card, text=T['btn_send'] if LANG == 'en' else "Lanzar", height=32, 
                            fg_color="#282828", hover_color="#3E3E3E", 
                            font=ctk.CTkFont(size=12, weight="bold"),
                            command=lambda: self.run_script_thread(path))
        btn.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")
        
        # Hover effect (Visual only)
        def on_enter(e): card.configure(border_color=self.accent_color)
        def on_leave(e): card.configure(border_color="#2A2A2A")
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

    def show_clean(self):
        self.current_view = "clean"
        self.set_active_nav("clean")
        self.clear_content_frame()
        self.content_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(self.content_frame, text=T['clean_title'], font=self.font_title, text_color=self.text_color).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="w")
        tools = [
            (T['btn_delete_duplicates'], T['desc_delete_duplicates'], "tools/delete_duplicates/delete_duplicates.py"),
            (T['btn_smart_shuffle'],     T['desc_smart_shuffle'],     "tools/smart_shuffle/smart_shuffle.py"),
            (T['btn_dead_tracks'],       T['desc_dead_tracks'],       "tools/dead_tracks_detector/dead_tracks_detector.py"),
        ]
        for i, (name, desc, path) in enumerate(tools):
            self.add_tool_card(name, desc, path, (i // 2) + 1, i % 2)

    def show_organize(self):
        self.current_view = "organize"
        self.set_active_nav("organize")
        self.clear_content_frame()
        self.content_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(self.content_frame, text=T['organize_title'], font=self.font_title, text_color=self.text_color).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="w")
        tools = [
            (T['btn_separate_genres'],  T['desc_separate_genres'],  "tools/separate_genres/separate_genres.py"),
            (T['btn_separate_artists'], T['desc_separate_artists'], "tools/separate_artists/separate_artists.py"),
            (T['btn_reorder_tracks'],   T['desc_reorder_tracks'],   "tools/reorder_tracks/reorder_tracks.py"),
        ]
        for i, (name, desc, path) in enumerate(tools):
            self.add_tool_card(name, desc, path, (i // 2) + 1, i % 2)

    def show_utils(self):
        self.current_view = "utils"
        self.set_active_nav("utils")
        self.clear_content_frame()
        self.content_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(self.content_frame, text=T['utils_title'], font=self.font_title, text_color=self.text_color).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="w")
        tools = [
            (T['btn_metadata_export'],  T['desc_metadata_export'],  "tools/metadata_export/metadata_export.py"),
            (T['btn_library_backup'],   T['desc_library_backup'],   "tools/library_backup/library_backup.py"),
            (T['btn_playlist_merger'],  T['desc_playlist_merger'],  "tools/playlist_merger/playlist_merger.py"),
            (T['btn_playlist_time'],    T['desc_playlist_time'],    "tools/playlist_time/playlist_time.py"),
            (T['btn_artist_extractor'], T['desc_artist_extractor'], "tools/artist_extractor/artist_extractor.py"),
        ]
        for i, (name, desc, path) in enumerate(tools):
            self.add_tool_card(name, desc, path, (i // 2) + 1, i % 2)

    def show_stats(self):
        self.current_view = "stats"
        self.set_active_nav("stats")
        self.clear_content_frame()
        self.content_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(self.content_frame, text=T['stats_title'], font=self.font_title, text_color=self.text_color).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="w")
        tools = [
            (T['btn_top_tracks'],       T['desc_top_tracks'],       "tools/top_tracks_generator/top_tracks_generator.py"),
            (T['btn_trend_reports'],    T['desc_trend_reports'],    "tools/trend_reports/trend_reports.py"),
            (T['btn_mood_mixer'],       T['desc_mood_mixer'],       "tools/mood_mixer/mood_mixer.py"),
            (T['btn_discovery_engine'], T['desc_discovery_engine'], "tools/discovery_engine/discovery_engine.py"),
        ]
        for i, (name, desc, path) in enumerate(tools):
            self.add_tool_card(name, desc, path, (i // 2) + 1, i % 2)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--run":
        target_script = sys.argv[2]
        if os.path.exists(target_script):
            os.chdir(os.path.dirname(target_script))
            if hasattr(sys, '_MEIPASS'):
                sys.path.append(sys._MEIPASS)
            try:
                # Limpiamos sys.argv para que el script hijo no reciba los argumentos del padre (--run)
                original_argv = sys.argv[:]
                sys.argv = [target_script] + sys.argv[3:]
                runpy.run_path(target_script, run_name="__main__")
            except Exception as e:
                print(f"{T['error_fatal']}{e}")
        sys.exit()
    else:
        app = SpotifyToolkitApp()
        app.mainloop()
