import os
import sys
from typing import Any, Final, List, Tuple
from PyQt6.QtCore import QObject, pyqtSignal

# ---------------------------------------------------------
# High-DPI Support Configuration
# ---------------------------------------------------------
def setup_high_dpi() -> None:
    """Configures high-DPI scaling before QApplication is instantiated."""
    try:
        import ctypes
        # Ensure Windows 10/11 per-monitor DPI awareness (2 = PROCESS_PER_MONITOR_DPI_AWARE)
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
    os.environ["QT_SCALE_FACTOR_ROUNDING_POLICY"] = "PassThrough"

# ---------------------------------------------------------
# Directory Initialization & Path Configurations
# ---------------------------------------------------------
def _resolve_data_dir() -> str:
    """Returns a writable user-data directory for screenshots and SQLite history."""
    if getattr(sys, "frozen", False):
        local_app_data = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(local_app_data, "ScreenLens AI")
    return os.path.dirname(os.path.abspath(__file__))


WORKSPACE_DIR: Final[str] = _resolve_data_dir()
SCREENSHOTS_DIR: Final[str] = os.path.join(WORKSPACE_DIR, "screenshots")
DATABASE_PATH: Final[str] = os.path.join(WORKSPACE_DIR, "screenlens.db")

def initialize_directories() -> None:
    """Ensures necessary operational directories exist."""
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

# ---------------------------------------------------------
# Application Constants
# ---------------------------------------------------------
OLLAMA_MODEL: Final[str] = "gemma3"
OLLAMA_HOST: Final[str] = "http://localhost:11434"
HOTKEY_SEQUENCE: Final[str] = "ctrl+shift+s"

# ---------------------------------------------------------
# Global Thread-Safe Hotkey Bridge
# ---------------------------------------------------------
class HotkeySignalBridge(QObject):
    """QObject bridge to emit Qt signals from non-Qt threads (like keyboard library)."""
    hotkey_triggered = pyqtSignal()

# ---------------------------------------------------------
# Premium UI Stylesheet Configuration
# ---------------------------------------------------------
# HSL / Hex Custom Curated Palette
# Primary Accent:   hsl(215, 100%, 60%)  => #3388ff (Vibrant Deep Blue)
# Dark Main Background: hsl(220, 20%, 8%)    => #101216 (Sleek Dark Matte)
# Card Background:  hsl(220, 15%, 12%)   => #1a1d24 (Elevated Slate)
# Border & Divider: hsl(220, 10%, 20%)   => #2d313c (Subtle Charcoal Border)
# Primary Text:     hsl(210, 40%, 96%)   => #f1f3f7 (Crisp Off-White)
# Secondary Text:   hsl(215, 15%, 65%)   => #9fa6b2 (Muted Muted Blue)

DARK_STYLESHEET: Final[str] = """
QMainWindow, QWidget#AssistantWindow {
    background-color: #101216;
    color: #f1f3f7;
    font-family: "Segoe UI", "Inter", sans-serif;
    border-radius: 12px;
}

/* Scrollbars styling */
QScrollBar:vertical {
    border: none;
    background: #101216;
    width: 8px;
    margin: 0px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #2d313c;
    min-height: 20px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #3388ff;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background: #101216;
    height: 8px;
    margin: 0px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #2d313c;
    min-width: 20px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal:hover {
    background: #3388ff;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Custom Card Container */
QFrame#PreviewContainer, QFrame#ContentCard {
    background-color: #1a1d24;
    border: 1px solid #2d313c;
    border-radius: 10px;
}

/* Text Displays & Editors */
QTextEdit, QPlainTextEdit {
    background-color: #1a1d24;
    border: 1px solid #2d313c;
    border-radius: 8px;
    color: #f1f3f7;
    font-size: 13.5px;
    padding: 8px;
    selection-background-color: #3388ff;
    selection-color: #ffffff;
}
QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #3388ff;
}

/* Labels */
QLabel {
    color: #f1f3f7;
    font-size: 13px;
}
QLabel#TitleLabel {
    font-weight: bold;
    font-size: 15px;
    color: #ffffff;
}
QLabel#PreviewPlaceholder {
    color: #9fa6b2;
    font-style: italic;
}

/* Premium Buttons */
QPushButton {
    background-color: #1a1d24;
    border: 1px solid #2d313c;
    border-radius: 8px;
    color: #f1f3f7;
    padding: 8px 16px;
    font-size: 12.5px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #21252e;
    border: 1px solid #3388ff;
}
QPushButton:pressed {
    background-color: #101216;
}

QPushButton#PrimaryButton {
    background-color: #3388ff;
    border: 1px solid #3388ff;
    color: #ffffff;
    font-weight: 600;
}
QPushButton#PrimaryButton:hover {
    background-color: #4d9cff;
    border: 1px solid #4d9cff;
}
QPushButton#PrimaryButton:pressed {
    background-color: #1a66cc;
}

QPushButton#CloseButton {
    background-color: transparent;
    border: none;
    border-radius: 4px;
    padding: 4px;
}
QPushButton#CloseButton:hover {
    background-color: #ea4335;
}

QPushButton#MinButton {
    background-color: transparent;
    border: none;
    border-radius: 4px;
    padding: 4px;
}
QPushButton#MinButton:hover {
    background-color: #2d313c;
}

/* Tool Buttons / Icon Buttons */
QToolButton {
    background-color: #1a1d24;
    border: 1px solid #2d313c;
    border-radius: 6px;
    padding: 6px;
}
QToolButton:hover {
    background-color: #2d313c;
    border: 1px solid #3388ff;
}
"""

# ---------------------------------------------------------
# Smart Ollama Model Selection & Fallback Helpers
# ---------------------------------------------------------
def _extract_model_meta(entry: Any) -> Tuple[str, int]:
    """Extracts (model_name, byte_size) from a dict or Ollama SDK model object."""
    if isinstance(entry, dict):
        name = entry.get("model") or entry.get("name") or ""
        size = int(entry.get("size") or 0)
    else:
        name = getattr(entry, "model", None) or getattr(entry, "name", "") or ""
        size = int(getattr(entry, "size", 0) or 0)
    return str(name), size


def _get_model_capabilities(client: Any, model_name: str) -> List[str]:
    """Safely queries a model's declared capabilities (e.g., ['completion', 'vision'])."""
    try:
        info = client.show(model_name)
        caps = info.get("capabilities", []) if isinstance(info, dict) else getattr(info, "capabilities", [])
        return [str(c).lower() for c in (caps or [])]
    except Exception:
        return []


def is_cloud_ollama_model(model_name: str, size: int = 0) -> bool:
    """Returns True for remote Ollama cloud models or stub-sized entries."""
    lowered = model_name.lower()
    if ":cloud" in lowered or "-cloud" in lowered:
        return True
    return 0 < size < 1024 * 1024


def is_retryable_model_error(error_msg: str) -> bool:
    """Returns True when an Ollama error indicates quota/model issues recoverable via fallback."""
    lowered = error_msg.lower()
    return any(
        token in lowered
        for token in ("402", "credits", "subscribe", "payment", "quota", "not found", "404", "does not support images")
    )


def get_ranked_ollama_models(client: Any, require_vision: bool = True) -> List[str]:
    """
    Lists installed Ollama models and ranks them from best to fallback:
    1. Vision capability match (when require_vision=True)
    2. Local models before cloud models (avoids 402 credit exhaustion)
    3. Preferred reliable model family (gemma3 > qwen-vl/llama-vision > gemma4 > others)
    4. Larger model size (higher capability) first
    """
    models_data = client.list()
    raw_models = models_data.get("models", []) if isinstance(models_data, dict) else getattr(models_data, "models", [])

    scored: List[Tuple[Tuple[int, int, int, int, str], str]] = []
    for entry in raw_models or []:
        name, size = _extract_model_meta(entry)
        if not name:
            continue

        caps = _get_model_capabilities(client, name)
        if "embedding" in caps and "completion" not in caps:
            continue
        if not caps and "embed" in name.lower():
            continue

        lowered = name.lower()
        has_vision = ("vision" in caps) or (
            not caps
            and "gemma3:1b" not in lowered
            and "gemma3:270m" not in lowered
            and any(k in lowered for k in ("gemma3", "gemma4", "vision", "-vl", "vl:", "llava", "minicpm-v"))
        )
        is_cloud = is_cloud_ollama_model(name, size)

        if "gemma3" in lowered:
            family_rank = 0
        elif "qwen3" in lowered or "qwen2.5" in lowered:
            family_rank = 1
        elif "llama4" in lowered or "llama3" in lowered:
            family_rank = 2
        elif "llava" in lowered or "minicpm" in lowered:
            family_rank = 3
        elif "gemma4" in lowered:
            # Local gemma4 quantized builds can misread wide PNG screenshots; keep as fallback after gemma3
            family_rank = 4 if require_vision else 1
        elif "gemma" in lowered:
            family_rank = 5
        elif "phi" in lowered or "mistral" in lowered:
            family_rank = 6
        else:
            family_rank = 7

        vision_penalty = 0 if (not require_vision or has_vision) else 1
        cloud_penalty = 1 if is_cloud else 0
        scored.append(((vision_penalty, cloud_penalty, family_rank, -size, lowered), name))

    scored.sort(key=lambda item: item[0])
    return [name for _, name in scored]


def select_best_ollama_model(client: Any, require_vision: bool = True) -> str:
    """Returns the best available Ollama model or the default fallback constant."""
    ranked = get_ranked_ollama_models(client, require_vision=require_vision)
    return ranked[0] if ranked else OLLAMA_MODEL
