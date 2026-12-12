import gevent
import gevent.monkey
gevent.monkey.patch_all()

import os
import sys
import signal
import uuid
import json
import csv
from datetime import datetime
from flask import Flask, request, send_from_directory, jsonify, Response
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename
import qrcode
import socket
from io import BytesIO

# Frozen exe: stdout falls back to cp1252 when not attached to a console, and
# printing a team name like "Łódź" would crash the request. Never fail on output.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Determine base directory for PyInstaller compatibility
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
    EXE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    EXE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "static"))
socketio = SocketIO(app, cors_allowed_origins="*")

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
UPLOAD_FOLDER = os.path.join(EXE_DIR, 'uploads')
# Config/log paths can be overridden via env vars so tests and E2E runs can
# use isolated state without touching the real config.json / logs.
CONFIG_FILE = os.environ.get("VOLLEYSCORE_CONFIG", os.path.join(EXE_DIR, 'config.json'))
LOG_FOLDER = os.environ.get("VOLLEYSCORE_LOG_DIR", os.path.join(EXE_DIR, 'logs'))

def get_daily_log_file():
    """Returns the log file path for the current day."""
    today = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(LOG_FOLDER, f'match_report_{today}.csv')

LOG_FILE = get_daily_log_file()

# Ensure upload and log directories exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
if not os.path.exists(LOG_FOLDER):
    os.makedirs(LOG_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload limit

PORT = int(os.environ.get("VOLLEYSCORE_PORT", "8000"))

# Per-overlay show/hide defaults; the standard scorebug is always visible
DEFAULT_OVERLAY_VISIBILITY = {
    "scorebug_sets": False,
    "timer": False,
    "timeouts": False,
    "score_history": False,
}

# Substitution graphic. Unlike the toggle overlays above it is event-driven:
# triggering a substitution puts the graphic on air and it takes itself off
# after `duration` seconds (0 = stays until hidden by hand). That is why its
# flag lives in the "substitution" state and not in overlayVisibility.
SUBSTITUTION_TYPES = ("temporary", "permanent")  # "return" is server-generated
SUBSTITUTION_NAME_MAX = 40
SUBSTITUTION_MAX_DURATION = 60
DEFAULT_SUBSTITUTION = {
    "id": 0,              # grows with every trigger; overlays use it to spot a new event
    "visible": False,
    "team": "home",
    "type": "permanent",  # temporary | permanent | return
    "outName": "",
    "inName": "",
    "slot": None,         # lineup position 1-6, None when the player was not in the lineup
    "duration": 8,
}

# Configurable keyboard shortcuts (control panel). Combos are canonical:
# modifiers in ctrl+shift+alt order, key lowercased ("space" for Space).
DEFAULT_KEYBOARD_SHORTCUTS = {
    "home_point_plus": "1",
    "home_point_minus": "shift+1",
    "away_point_plus": "2",
    "away_point_minus": "shift+2",
    "home_set_plus": "3",
    "home_set_minus": "shift+3",
    "away_set_plus": "4",
    "away_set_minus": "shift+4",
    "possession_cycle": "space",
    "timer_toggle": "t",
    "timer_reset": "shift+t",
    "home_timeout_plus": "u",
    "home_timeout_minus": "shift+u",
    "away_timeout_plus": "i",
    "away_timeout_minus": "shift+i",
    "overlay_sets": "ctrl+1",
    "overlay_timer": "ctrl+2",
    "overlay_timeouts": "ctrl+3",
    "overlay_history": "ctrl+4",
    "overlay_substitution": "ctrl+5",
    "tab_match": "alt+1",
    "tab_teams": "alt+2",
    "tab_settings": "alt+3",
}

# Global state to store the current score
DEFAULT_SCORE = {
    "awayName": "Away",
    "homeName": "Home",
    "awayScore": 0,
    "homeScore": 0,
    "awaySets": 0,
    "homeSets": 0,
    "currentSet": 1,
    "possession": "none",
    "awayLogo": "/static/away_logo.jpg",
    "homeLogo": "/static/home_logo_placeholder.jpg",
    "homePlayers": ["", "", "", "", "", ""],
    "awayPlayers": ["", "", "", "", "", ""],
    # Slot-aligned previous set scores: index = set number - 1, None when unplayed
    "previousSetScores": [None, None, None, None, None],
    "awayColorPrimary": "#FF0000",
    "awayColorSecondary": "#FFAAAA",
    "homeColorPrimary": "#0000FF",
    "homeColorSecondary": "#AAAAFF",
    # Overlay theme: shared palette for scorebug/sets/timer/timeouts/history (not formations)
    "themeBgPrimary": "#142850",
    "themeBgSecondary": "#0a1f3c",
    "themeAccent": "#F0A500",
    "themeAccentSecondary": "#B87B00",
    "themeBorder": "#2a406b",
    # Per-overlay show/hide; the standard scorebug is always visible
    "overlayVisibility": dict(DEFAULT_OVERLAY_VISIBILITY),
    # Configurable keyboard shortcuts for the control panel
    "keyboardShortcuts": dict(DEFAULT_KEYBOARD_SHORTCUTS),
    "matchTitle": "Volleyball Match",
    "pin": "",
    # Match Timer
    "timerStarted": False,
    "timerPaused": False,
    "timerStartTimestamp": None,
    "timerPausedTimestamp": None,
    "accumulatedTime": 0,
    # Timeouts (resets to 2 each new set)
    "homeTimeouts": 2,
    "awayTimeouts": 2,
    # Score History (last 5 points)
    "scoreHistory": [],
    # Substitution graphic: the event on air (or the last one) and the full
    # per-match log of substitutions (cleared on game reset)
    "substitution": dict(DEFAULT_SUBSTITUTION),
    "substitutionLog": [],
}

def normalize_previous_set_slots(raw):
    """Return a 5-element slot list (index = set number - 1, None = not played)."""
    if not isinstance(raw, list):
        return [None] * 5
    if len(raw) >= 5:
        # Already slot-aligned: coerce each entry to a dict or None
        return [
            (slot if isinstance(slot, dict) else None)
            for slot in raw[:5]
        ]
    # Compressed legacy list: place entry i in slot i (positional), rest None
    slots = [None] * 5
    for i, slot in enumerate(raw):
        if isinstance(slot, dict):
            slots[i] = {"home": slot.get("home", 0), "away": slot.get("away", 0)}
    return slots

def normalize_loaded_config(config):
    """Fix up nested state after merging a saved/imported config over the defaults.

    - keyboardShortcuts: a config saved by an older version lacks the shortcuts
      added since, so merge key by key (an unbound key is "" and is kept).
    - substitution: fill missing keys, and never come back on air after a
      restart or an import.
    """
    shortcuts = dict(DEFAULT_KEYBOARD_SHORTCUTS)
    if isinstance(config.get("keyboardShortcuts"), dict):
        shortcuts.update(config["keyboardShortcuts"])
    config["keyboardShortcuts"] = shortcuts

    substitution = dict(DEFAULT_SUBSTITUTION)
    if isinstance(config.get("substitution"), dict):
        substitution.update(config["substitution"])
    substitution["visible"] = False
    config["substitution"] = substitution

    log = config.get("substitutionLog")
    config["substitutionLog"] = [e for e in log if isinstance(e, dict)] if isinstance(log, list) else []
    return config

def load_config():
    """Load configuration from file or return defaults."""
    config = json.loads(json.dumps(DEFAULT_SCORE))
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                loaded_config = json.load(f)
                config.update(loaded_config) # Merge loaded config with defaults
        except Exception as e:
            print(f"Error loading config: {e}")
    config["previousSetScores"] = normalize_previous_set_slots(config.get("previousSetScores"))
    normalize_loaded_config(config)
    return config

def compute_timer_elapsed(state):
    """Authoritative elapsed match time (seconds, float), computed server-side."""
    if not state.get("timerStarted"):
        return state.get("accumulatedTime", 0)
    acc = state.get("accumulatedTime", 0)
    start = state.get("timerStartTimestamp")
    if state.get("timerPaused") and state.get("timerPausedTimestamp") and start:
        return acc + (state["timerPausedTimestamp"] - start)
    if start:
        return acc + (datetime.now().timestamp() - start)
    return acc

def save_config(config):
    """Save configuration to file atomically."""
    config["timerElapsed"] = compute_timer_elapsed(config)
    try:
        tmp_file = f"{CONFIG_FILE}.tmp.{os.getpid()}"
        with open(tmp_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4)
        os.replace(tmp_file, CONFIG_FILE)
    except Exception as e:
        print(f"Error saving config: {e}")

current_score = load_config()

def parse_int(raw, low=None, high=None):
    """int(raw) if it is a plain integer within [low, high], else None."""
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return None
    if (low is not None and n < low) or (high is not None and n > high):
        return None
    return n

def allowed_file(filename):
    """
    Check if the file has an allowed extension.
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def log_score_event(old_score_state, new_score_state):
    """
    Logs score changes to a CSV file (all match fields except theme).
    Daily file appends in order; survives reboot.
    """
    timestamp = datetime.now().isoformat()
    log_entry = {
        "timestamp": timestamp,
        "homeName": new_score_state["homeName"],
        "awayName": new_score_state["awayName"],
        "matchTitle": new_score_state.get("matchTitle", ""),
        "currentSet": new_score_state.get("currentSet", 1),
        "oldHomeScore": old_score_state["homeScore"],
        "newHomeScore": new_score_state["homeScore"],
        "oldAwayScore": old_score_state["awayScore"],
        "newAwayScore": new_score_state["awayScore"],
        "oldHomeSets": old_score_state["homeSets"],
        "newHomeSets": new_score_state["homeSets"],
        "oldAwaySets": old_score_state["awaySets"],
        "newAwaySets": new_score_state["awaySets"],
        "homeTimeouts": new_score_state.get("homeTimeouts", 2),
        "awayTimeouts": new_score_state.get("awayTimeouts", 2),
        "homeTimeoutsUsed": 2 - new_score_state.get("homeTimeouts", 2),
        "awayTimeoutsUsed": 2 - new_score_state.get("awayTimeouts", 2),
        "timerStarted": new_score_state.get("timerStarted", False),
        "timerPaused": new_score_state.get("timerPaused", False),
        "timerElapsed": round(compute_timer_elapsed(new_score_state), 1),
        "accumulatedTime": new_score_state.get("accumulatedTime", 0),
        "possession": new_score_state["possession"],
        "event": "score_update" # Can be expanded for other events
    }

    # Determine which team scored, if any
    if new_score_state["homeScore"] > old_score_state["homeScore"]:
        log_entry["scoredTeam"] = new_score_state["homeName"]
    elif new_score_state["awayScore"] > old_score_state["awayScore"]:
        log_entry["scoredTeam"] = new_score_state["awayName"]
    else:
        log_entry["scoredTeam"] = "None"

    # Get the daily log file path (in case day changed while server was running)
    current_log_file = get_daily_log_file()
    file_exists = os.path.exists(current_log_file)
    with open(current_log_file, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = log_entry.keys()
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader() # Write header only if file is new
        writer.writerow(log_entry)
    print(f"Logged score event: {log_entry}")

def get_local_ip():
    """
    Get the local IP address of the machine.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80)) # Connect to a public DNS server
        ip_address = s.getsockname()[0]
        s.close()
        return ip_address
    except Exception:
        return "127.0.0.1" # Fallback to localhost


def make_listener(port):
    """
    Dual-stack (IPv6 + IPv4) listening socket. On Windows "localhost" resolves
    to ::1 first, and an IPv4-only socket makes each new connection wait for
    that attempt to fail before falling back to 127.0.0.1.
    """
    sock = None
    try:
        sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        sock.bind(("::", port))
    except (OSError, AttributeError):
        if sock:
            sock.close()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("0.0.0.0", port))
    sock.listen(1024)
    return sock


@app.route("/")
def index():
    """
    Route for scorebug overlay (used in OBS).
    """
    return app.send_static_file("scorebug.html")

@app.route("/control_panel")
def control_panel():
    """
    Route for control panel.
    """
    return app.send_static_file("control_panel.html")

@app.route("/match_timer")
def match_timer():
    """
    Route for match timer overlay.
    """
    return app.send_static_file("match_timer.html")

@app.route("/timeouts")
def timeouts_overlay():
    """
    Route for timeouts overlay.
    """
    return app.send_static_file("timeouts.html")

@app.route("/score_history")
def score_history():
    """
    Route for score history overlay.
    """
    return app.send_static_file("score_history.html")

@app.route("/scorebug_sets")
def scorebug_sets():
    """
    Route for scorebug sets overlay (shows all set scores).
    """
    return app.send_static_file("scorebug_sets.html")

@app.route("/substitution")
def substitution_overlay():
    """
    Route for substitution overlay (player out / player in).
    """
    return app.send_static_file("substitution.html")

@app.route("/home_formation")
def home_formation():
    """
    Route for home team starting lineup overlay.
    """
    return app.send_static_file("home_formation.html")

@app.route("/away_formation")
def away_formation():
    """
    Route for away team starting lineup overlay.
    """
    return app.send_static_file("away_formation.html")

@app.route("/dual_formation")
def dual_formation():
    """
    Route for dual (both teams) starting lineup overlay.
    """
    return app.send_static_file("dual_formation.html")

@app.route("/guide")
def guide():
    """Separate guide page (ITA/ENG switch via localStorage)."""
    return app.send_static_file("guide.html")

@app.route("/qrcode_image")
def qrcode_image():
    """
    Generates and serves a QR code for the control panel URL.
    """
    local_ip = get_local_ip()
    control_panel_url = f"http://{local_ip}:{PORT}/control_panel"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(control_panel_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    return Response(buffer.getvalue(), mimetype="image/png")


@app.route("/update", methods=["POST"])
def update():
    """
    Endpoint to update score from control panel.
    """
    global current_score
    form_data = request.form

    # Validate numbers up front: reject the whole request (no partial update,
    # no saved upload) instead of crashing with a 500 on int()
    for key, low, high in (("homeScore", 0, None), ("awayScore", 0, None),
                           ("homeSets", 0, None), ("awaySets", 0, None),
                           ("currentSet", 1, 5)):
        raw = form_data.get(key, "").strip()
        if raw and parse_int(raw, low, high) is None:
            return jsonify({"status": "error", "message": f"Invalid value for {key}"}), 400

    old_current_score = current_score.copy()

    def get_val(key, current_val):
        val = form_data.get(key)
        # For colors, ensure a default if empty string is passed
        if key.endswith("ColorPrimary") or key.endswith("ColorSecondary"):
            return val if val and val.strip() != "" else current_val
        return val if val and val.strip() != "" else current_val

    new_logo_url = get_val("awayLogo", current_score["awayLogo"])
    new_home_logo_url = get_val("homeLogo", current_score["homeLogo"])

    if 'awayLogoFile' in request.files:
        file = request.files['awayLogoFile']
        if file and file.filename and allowed_file(file.filename):
            extension = os.path.splitext(file.filename)[1]
            filename = secure_filename(f"away_logo_{uuid.uuid4().hex}{extension}")
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            try:
                file.save(save_path)
                new_logo_url = f"/uploads/{filename}"
            except Exception as e:
                print(f"Error saving file: {e}")

    if 'homeLogoFile' in request.files:
        file = request.files['homeLogoFile']
        if file and file.filename and allowed_file(file.filename):
            extension = os.path.splitext(file.filename)[1]
            filename = secure_filename(f"home_logo_{uuid.uuid4().hex}{extension}")
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            try:
                file.save(save_path)
                new_home_logo_url = f"/uploads/{filename}"
            except Exception as e:
                print(f"Error saving file: {e}")

    def get_player_val(key, current_val):
        # If the field was submitted, use it as-is (empty string = clear the name)
        if key in form_data:
            return form_data[key]
        return current_val

    home_players = [get_player_val(f"homeP{i}", current_score["homePlayers"][i-1]) for i in range(1, 7)]
    away_players = [get_player_val(f"awayP{i}", current_score["awayPlayers"][i-1]) for i in range(1, 7)]

    # Handle previous set scores (expecting a JSON string from the frontend)
    previous_set_scores_str = form_data.get("previousSetScores")
    if previous_set_scores_str:
        try:
            previous_set_scores = normalize_previous_set_slots(json.loads(previous_set_scores_str))
        except json.JSONDecodeError:
            previous_set_scores = normalize_previous_set_slots(current_score["previousSetScores"]) # Fallback to current if invalid
    else:
        previous_set_scores = normalize_previous_set_slots(current_score["previousSetScores"])

    # PIN verification - reject updates if PIN doesn't match (unless setting/changing PIN)
    submitted_pin = form_data.get("pin", "")
    is_setting_pin = form_data.get("isSettingPin", "false") == "true"
    current_pin = current_score.get("pin", "")

    # Allow if: no PIN set, PIN matches, or setting/changing PIN with correct current PIN
    if current_pin and submitted_pin != current_pin and not is_setting_pin:
        return jsonify({"status": "error", "message": "Invalid PIN"}), 403

    # If setting/changing PIN, validate current PIN first
    if is_setting_pin:
        new_pin = form_data.get("newPin", "")
        confirm_pin = form_data.get("confirmPin", "")

        if current_pin and submitted_pin != current_pin:
            return jsonify({"status": "error", "message": "Current PIN is incorrect"}), 403

        if new_pin != confirm_pin:
            return jsonify({"status": "error", "message": "New PINs do not match"}), 403

        if len(new_pin) != 4 or not new_pin.isdigit():
            return jsonify({"status": "error", "message": "PIN must be exactly 4 digits"}), 403

        current_score["pin"] = new_pin

    # ===== Game reset detection =====
    # Check BEFORE updating currentSet to detect if this is a reset
    form_current_set_str = form_data.get("currentSet", "")
    form_current_set = int(form_current_set_str) if form_current_set_str else None
    explicit_reset = form_data.get("resetGame", "false") == "true"
    is_game_reset = explicit_reset or (
        form_current_set == 1 and
        old_current_score.get("currentSet", 1) > 1
    )

    # Determine new currentSet value
    if form_current_set is not None:
        new_current_set = form_current_set
    else:
        new_current_set = current_score["currentSet"]

    current_score.update({
        "awayName": get_val("awayName", current_score["awayName"]),
        "homeName": get_val("homeName", current_score["homeName"]),
        "awayScore": int(get_val("awayScore", current_score["awayScore"])),
        "homeScore": int(get_val("homeScore", current_score["homeScore"])),
        "awaySets": int(get_val("awaySets", current_score["awaySets"])),
        "homeSets": int(get_val("homeSets", current_score["homeSets"])),
        "currentSet": new_current_set,
        "possession": get_val("possession", current_score["possession"]),
        "awayLogo": new_logo_url,
        "homeLogo": new_home_logo_url,
        "homePlayers": home_players,
        "awayPlayers": away_players,
        "previousSetScores": previous_set_scores,
        "awayColorPrimary": get_val("awayColorPrimary", current_score["awayColorPrimary"]),
        "awayColorSecondary": get_val("awayColorSecondary", current_score["awayColorSecondary"]),
        "homeColorPrimary": get_val("homeColorPrimary", current_score["homeColorPrimary"]),
        "homeColorSecondary": get_val("homeColorSecondary", current_score["homeColorSecondary"]),
        "themeBgPrimary": get_val("themeBgPrimary", current_score["themeBgPrimary"]),
        "themeBgSecondary": get_val("themeBgSecondary", current_score["themeBgSecondary"]),
        "themeAccent": get_val("themeAccent", current_score["themeAccent"]),
        "themeAccentSecondary": get_val("themeAccentSecondary", current_score["themeAccentSecondary"]),
        "themeBorder": get_val("themeBorder", current_score["themeBorder"]),
        "matchTitle": get_val("matchTitle", current_score["matchTitle"]),
    })

    # Overlay visibility: an update with no overlay_* fields leaves visibility
    # untouched; otherwise all four flags are replaced outright (any field not
    # sent is treated as false) — the panel always sends all four together.
    # Form keys (overlay_sets/overlay_history) map onto the longer state keys.
    if any(k in form_data for k in ("overlay_timer", "overlay_timeouts",
                                    "overlay_history", "overlay_sets")):
        vis = dict(current_score.get("overlayVisibility", dict(DEFAULT_OVERLAY_VISIBILITY)))
        vis["timer"] = form_data.get("overlay_timer") == "true"
        vis["timeouts"] = form_data.get("overlay_timeouts") == "true"
        vis["score_history"] = form_data.get("overlay_history") == "true"
        vis["scorebug_sets"] = form_data.get("overlay_sets") == "true"
        current_score["overlayVisibility"] = vis

    # Keyboard shortcuts: optional JSON mapping of action name -> canonical
    # combo string ("" unbinds). Keys not mentioned keep their current value;
    # invalid JSON is ignored, keeping the current map.
    shortcuts_str = form_data.get("keyboardShortcuts")
    if shortcuts_str is not None:
        try:
            parsed_shortcuts = json.loads(shortcuts_str)
        except json.JSONDecodeError:
            parsed_shortcuts = None
        if isinstance(parsed_shortcuts, dict):
            merged_shortcuts = dict(current_score.get(
                "keyboardShortcuts", DEFAULT_KEYBOARD_SHORTCUTS))
            merged_shortcuts.update(
                {str(k): str(v) for k, v in parsed_shortcuts.items()})
            current_score["keyboardShortcuts"] = merged_shortcuts

    # Check if set is complete (25 points, or 15 for tie-break set 5)
    set_complete = False
    winning_score = 15 if current_score["currentSet"] == 5 else 25

    # Only check for set completion if at least one score is > 0
    # (prevents processing a 0-0 reset as a set end; legal 25-0 sets still complete)
    if not (current_score["homeScore"] == 0 and current_score["awayScore"] == 0):
        if current_score["homeScore"] >= winning_score or current_score["awayScore"] >= winning_score:
            # Check for minimum 2 point difference
            if abs(current_score["homeScore"] - current_score["awayScore"]) >= 2:
                set_complete = True
    
    if set_complete:
        # Store the old sets values BEFORE resetting (to detect if client already counted this set)
        old_home_sets = old_current_score.get("homeSets", 0)
        old_away_sets = old_current_score.get("awaySets", 0)
        
        # Only record the set and increment if client hasn't already counted it
        # (compare with old sets, not current, because current might have client's manual value)
        if current_score["homeScore"] > current_score["awayScore"]:
            if current_score["homeSets"] == old_home_sets:
                current_score["homeSets"] += 1
                current_score["previousSetScores"][current_score["currentSet"] - 1] = {
                    "home": current_score["homeScore"],
                    "away": current_score["awayScore"]
                }
                # Record the winning point in history before resetting
                current_score["scoreHistory"].append({
                    "homeScore": current_score["homeScore"],
                    "awayScore": current_score["awayScore"]
                })
        else:
            if current_score["awaySets"] == old_away_sets:
                current_score["awaySets"] += 1
                current_score["previousSetScores"][current_score["currentSet"] - 1] = {
                    "home": current_score["homeScore"],
                    "away": current_score["awayScore"]
                }
                # Record the winning point in history before resetting
                current_score["scoreHistory"].append({
                    "homeScore": current_score["homeScore"],
                    "awayScore": current_score["awayScore"]
                })
        
        # Move to next set (max 5 sets) - but not if this is a game reset
        if current_score["currentSet"] < 5 and not is_game_reset:
            current_score["currentSet"] += 1
        
        # Reset scores for new set
        current_score["homeScore"] = 0
        current_score["awayScore"] = 0

    # Recompute currentSet from the set counters whenever sets are sent.
    # The server owns set progression; the client only reports the counters.
    # Runs after completion so a client that already counted a set doesn't
    # cause the current set to advance twice.
    if "homeSets" in form_data or "awaySets" in form_data:
        current_score["currentSet"] = min(
            5,
            current_score["homeSets"] + current_score["awaySets"] + 1
        )

    # Log when any match-relevant field changes (score/sets/timer/timeouts/currentSet/possession/matchTitle) — daily file, ordered append
    if (current_score["homeScore"] != old_current_score["homeScore"] or
        current_score["awayScore"] != old_current_score["awayScore"] or
        current_score["homeSets"] != old_current_score["homeSets"] or
        current_score["awaySets"] != old_current_score["awaySets"] or
        current_score.get("currentSet", 1) != old_current_score.get("currentSet", 1) or
        current_score.get("homeTimeouts", 2) != old_current_score.get("homeTimeouts", 2) or
        current_score.get("awayTimeouts", 2) != old_current_score.get("awayTimeouts", 2) or
        current_score.get("timerStarted", False) != old_current_score.get("timerStarted", False) or
        current_score.get("timerPaused", False) != old_current_score.get("timerPaused", False) or
        current_score.get("possession", "none") != old_current_score.get("possession", "none") or
        current_score.get("matchTitle", "") != old_current_score.get("matchTitle", "")):
        log_score_event(old_current_score, current_score)

        # Start timer on first point scored
        if not current_score["timerStarted"]:
            if current_score["homeScore"] > 0 or current_score["awayScore"] > 0:
                current_score["timerStarted"] = True
                current_score["timerStartTimestamp"] = datetime.now().timestamp()
                current_score["accumulatedTime"] = 0

        # Add to score history (full point-by-point record, kept for export)
        if current_score["homeScore"] > 0 or current_score["awayScore"] > 0:
            current_score["scoreHistory"].append({
                "homeScore": current_score["homeScore"],
                "awayScore": current_score["awayScore"]
            })

    # Reset timeouts when currentSet changes
    if current_score["currentSet"] != old_current_score.get("currentSet", 1):
        current_score["homeTimeouts"] = 2
        current_score["awayTimeouts"] = 2

    # Clear score history on game reset
    if is_game_reset:
        current_score["scoreHistory"] = []
        current_score["previousSetScores"] = [None] * 5
        # A new match: no substitutions yet, nothing left on air and no stale
        # names for "Show last" (the lineup they refer to is gone too)
        current_score["substitutionLog"] = []
        cancel_substitution_timer()
        current_score["substitution"] = dict(DEFAULT_SUBSTITUTION)
    
    save_config(current_score)
    socketio.emit('score_update', current_score)

    return jsonify({
        "status": "ok",
        "newLogoUrl": new_logo_url,
        "newHomeLogoUrl": new_home_logo_url,
        "pinSet": bool(current_score.get("pin")),
        "isSettingPin": form_data.get("isSettingPin", "false") == "true"
    })

@app.route("/current")
def current():
    """
    Endpoint to provide current score to overlay (fallback/initial load).
    Returns the live score.
    """
    current_score["timerElapsed"] = compute_timer_elapsed(current_score)
    return jsonify(current_score)

@app.route("/timer_control", methods=["POST"])
def timer_control():
    """
    Endpoint to control the match timer (start, pause, resume, reset).
    """
    global current_score
    old_current_score = current_score.copy()
    action = request.form.get("action", "")

    # PIN verification - reject controls if PIN doesn't match
    submitted_pin = request.form.get("pin", "")
    current_pin = current_score.get("pin", "")
    if current_pin and submitted_pin != current_pin:
        return jsonify({"status": "error", "message": "Invalid PIN"}), 403

    if action == "start":
        if not current_score["timerStarted"]:
            current_score["timerStarted"] = True
            current_score["timerStartTimestamp"] = datetime.now().timestamp()
            current_score["accumulatedTime"] = 0
            current_score["timerPaused"] = False
            current_score["timerPausedTimestamp"] = None
    elif action == "pause":
        current_score["timerPaused"] = True
        current_score["timerPausedTimestamp"] = datetime.now().timestamp()
    elif action == "resume":
        if current_score["timerPaused"] and current_score["timerPausedTimestamp"]:
            # Move the pre-pause elapsed time into accumulated and shift the
            # start timestamp forward so the elapsed-time formula stays correct
            current_score["accumulatedTime"] += (
                current_score["timerPausedTimestamp"] - current_score["timerStartTimestamp"]
            )
            current_score["timerStartTimestamp"] = datetime.now().timestamp()
        current_score["timerPaused"] = False
        current_score["timerPausedTimestamp"] = None
    elif action == "reset":
        current_score["timerStarted"] = False
        current_score["timerPaused"] = False
        current_score["timerStartTimestamp"] = None
        current_score["timerPausedTimestamp"] = None
        current_score["accumulatedTime"] = 0

    if old_current_score != current_score:
        log_score_event(old_current_score, current_score)
    save_config(current_score)
    socketio.emit('score_update', current_score)

    return jsonify({"status": "ok"})

@app.route("/timeout_control", methods=["POST"])
def timeout_control():
    """
    Endpoint to update timeout counts.
    """
    global current_score
    old_current_score = current_score.copy()
    team = request.form.get("team", "")
    change = parse_int(request.form.get("change", "0"))

    # PIN verification - reject controls if PIN doesn't match
    submitted_pin = request.form.get("pin", "")
    current_pin = current_score.get("pin", "")
    if current_pin and submitted_pin != current_pin:
        return jsonify({"status": "error", "message": "Invalid PIN"}), 403

    if team not in ("home", "away") or change is None:
        return jsonify({"status": "error", "message": "Invalid timeout request"}), 400

    if team == "home":
        current_score["homeTimeouts"] = max(0, min(2, current_score["homeTimeouts"] + change))
    elif team == "away":
        current_score["awayTimeouts"] = max(0, min(2, current_score["awayTimeouts"] + change))

    if old_current_score != current_score:
        log_score_event(old_current_score, current_score)
    save_config(current_score)
    socketio.emit('score_update', current_score)

    return jsonify({"status": "ok"})

# ============================================
# SUBSTITUTION GRAPHIC
# ============================================
_substitution_hide_timer = None


def cancel_substitution_timer():
    """Drop a pending auto-hide (new trigger, manual hide, reset, import)."""
    global _substitution_hide_timer
    if _substitution_hide_timer is not None:
        _substitution_hide_timer.kill(block=False)
        _substitution_hide_timer = None


def schedule_substitution_hide(sub_id, seconds):
    """Take the graphic off air after `seconds` (0 = never, hidden by hand)."""
    global _substitution_hide_timer
    cancel_substitution_timer()
    if seconds > 0:
        _substitution_hide_timer = gevent.spawn_later(seconds, auto_hide_substitution, sub_id)


def auto_hide_substitution(sub_id):
    """Timer callback: hide the graphic, but only if it is still the same event."""
    global _substitution_hide_timer
    _substitution_hide_timer = None
    sub = current_score.get("substitution", {})
    if sub.get("visible") and sub.get("id") == sub_id:
        sub["visible"] = False
        save_config(current_score)
        socketio.emit('score_update', current_score)


def clean_player_name(raw):
    """Trimmed player name, or None when it is empty or too long."""
    name = (raw or "").strip()
    if not name or len(name) > SUBSTITUTION_NAME_MAX:
        return None
    return name


@app.route("/substitution_control", methods=["POST"])
def substitution_control():
    """
    Endpoint for the substitution graphic.

    action=trigger  team, type (temporary|permanent), outName, inName,
                    optional slot (1-6), updateLineup (default true), duration
    action=return   id of a temporary substitution: the original player comes
                    back (the graphic is shown with the names swapped)
    action=show|hide|toggle   re-show the last substitution / take it off air
    Every trigger/return is appended to substitutionLog.
    """
    global current_score
    form = request.form

    # PIN verification - reject controls if PIN doesn't match
    submitted_pin = form.get("pin", "")
    current_pin = current_score.get("pin", "")
    if current_pin and submitted_pin != current_pin:
        return jsonify({"status": "error", "message": "Invalid PIN"}), 403

    def error(message):
        return jsonify({"status": "error", "message": message}), 400

    action = form.get("action", "")
    sub = current_score["substitution"]

    # Seconds on air: the request wins, else the last one used
    duration_raw = form.get("duration", "").strip()
    if duration_raw:
        duration = parse_int(duration_raw, 0, SUBSTITUTION_MAX_DURATION)
        if duration is None:
            return error("Invalid substitution request")
    else:
        duration = parse_int(sub.get("duration"), 0, SUBSTITUTION_MAX_DURATION)
        if duration is None:
            duration = DEFAULT_SUBSTITUTION["duration"]

    if action in ("show", "hide", "toggle"):
        if action == "toggle":
            action = "hide" if sub.get("visible") else "show"
        if action == "hide":
            cancel_substitution_timer()
            sub["visible"] = False
        else:
            if not (sub.get("inName") and sub.get("outName")):
                return error("No substitution to show")
            sub["visible"] = True
            sub["duration"] = duration
            schedule_substitution_hide(sub.get("id"), duration)
        save_config(current_score)
        socketio.emit('score_update', current_score)
        return jsonify({"status": "ok", "visible": sub["visible"]})

    if action not in ("trigger", "return"):
        return error("Invalid substitution request")

    log = current_score["substitutionLog"]
    original = None
    if action == "return":
        return_id = parse_int(form.get("id"), 1)
        original = next((e for e in log if e.get("id") == return_id), None) if return_id else None
        if (original is None or original.get("type") != "temporary"
                or original.get("returned")):
            return error("Substitution cannot be returned")
        team = original.get("team")
        sub_type = "return"
        out_name = clean_player_name(original.get("inName"))
        in_name = clean_player_name(original.get("outName"))
        slot = parse_int(original.get("slot"), 1, 6)
    else:
        team = form.get("team", "")
        sub_type = form.get("type", "")
        out_name = clean_player_name(form.get("outName"))
        in_name = clean_player_name(form.get("inName"))
        slot_raw = form.get("slot", "").strip()
        slot = parse_int(slot_raw, 1, 6) if slot_raw else None
        if (slot_raw and slot is None) or sub_type not in SUBSTITUTION_TYPES:
            return error("Invalid substitution request")

    if (team not in ("home", "away") or not out_name or not in_name
            or out_name.casefold() == in_name.casefold()):
        return error("Invalid substitution request")

    # The player coming on takes the lineup position of the one going off, so
    # the formation overlays stay right without retyping the lineup
    if slot and form.get("updateLineup", "true") != "false":
        players = current_score["homePlayers" if team == "home" else "awayPlayers"]
        while len(players) < 6:
            players.append("")
        players[slot - 1] = in_name

    if original is not None:
        original["returned"] = True

    new_id = max([sub.get("id", 0)] + [e.get("id", 0) for e in log
                                       if isinstance(e.get("id"), int)]) + 1
    entry = {
        "id": new_id,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "set": current_score.get("currentSet", 1),
        "homeScore": current_score.get("homeScore", 0),
        "awayScore": current_score.get("awayScore", 0),
        "timerElapsed": round(compute_timer_elapsed(current_score), 1),
        "team": team,
        "type": sub_type,
        "slot": slot,
        "outName": out_name,
        "inName": in_name,
        "returned": False,
    }
    if original is not None:
        entry["returnOf"] = original["id"]
    log.append(entry)

    current_score["substitution"] = {
        "id": new_id,
        "visible": True,
        "team": team,
        "type": sub_type,
        "outName": out_name,
        "inName": in_name,
        "slot": slot,
        "duration": duration,
    }
    schedule_substitution_hide(new_id, duration)

    save_config(current_score)
    socketio.emit('score_update', current_score)
    return jsonify({"status": "ok", "id": new_id})


@app.route("/export_config")
def export_config():
    """
    Export current configuration as JSON file download.
    """
    response = Response(
        json.dumps(current_score, indent=4),
        mimetype='application/json',
        headers={'Content-Disposition': 'attachment;filename=config.json'}
    )
    return response

@app.route("/import_config", methods=["POST"])
def import_config():
    """
    Import configuration from JSON file upload.
    """
    global current_score

    if 'configFile' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400

    file = request.files['configFile']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No file selected"}), 400

    try:
        config_data = json.load(file)

        # Validate required fields exist
        required_fields = ['homeName', 'awayName']
        for field in required_fields:
            if field not in config_data:
                return jsonify({"status": "error", "message": f"Invalid config file: missing {field}"}), 400

        # Merge imported config with defaults so missing keys can't break
        # later updates from older/partial export files
        merged = json.loads(json.dumps(DEFAULT_SCORE))
        merged.update(config_data)
        merged["previousSetScores"] = normalize_previous_set_slots(config_data.get("previousSetScores"))
        normalize_loaded_config(merged)
        cancel_substitution_timer()
        current_score = merged
        save_config(current_score)
        socketio.emit('score_update', current_score)

        return jsonify({"status": "ok", "message": "Config imported successfully"})
    except json.JSONDecodeError:
        return jsonify({"status": "error", "message": "Invalid JSON file"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/reset_config", methods=["POST"])
def reset_config():
    """
    Reset configuration to defaults.
    """
    global current_score

    # Deep copy so nested structures (e.g. scoreHistory) are not shared with
    # DEFAULT_SCORE and mutated in place by later updates
    current_score = json.loads(json.dumps(DEFAULT_SCORE))
    cancel_substitution_timer()
    save_config(current_score)
    socketio.emit('score_update', current_score)

    return jsonify({"status": "ok", "message": "Config reset to defaults"})

@app.route("/export_match_json")
def export_match_json():
    """
    Export match data as JSON file.
    """
    # Calculate match duration
    match_duration = ""
    if current_score.get("timerStarted"):
        if current_score.get("timerPaused") and current_score.get("timerPausedTimestamp"):
            total_seconds = current_score.get("accumulatedTime", 0) + \
                (current_score["timerPausedTimestamp"] - current_score.get("timerStartTimestamp", 0))
        elif current_score.get("timerStartTimestamp"):
            total_seconds = current_score.get("accumulatedTime", 0) + \
                (datetime.now().timestamp() - current_score.get("timerStartTimestamp", 0))
        else:
            total_seconds = current_score.get("accumulatedTime", 0)

        mins = int(total_seconds // 60)
        secs = int(total_seconds % 60)
        match_duration = f"{mins:02d}:{secs:02d}"

    export_data = {
        "matchTitle": current_score.get("matchTitle", "Volleyball Match"),
        "homeTeam": current_score.get("homeName", "Home"),
        "awayTeam": current_score.get("awayName", "Away"),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "homeColorPrimary": current_score.get("homeColorPrimary", "#0000FF"),
        "awayColorPrimary": current_score.get("awayColorPrimary", "#FF0000"),
        "previousSetScores": current_score.get("previousSetScores", []),
        "scoreHistory": current_score.get("scoreHistory", []),
        "finalScore": {
            "homeSets": current_score.get("homeSets", 0),
            "awaySets": current_score.get("awaySets", 0),
            "homePoints": current_score.get("homeScore", 0),
            "awayPoints": current_score.get("awayScore", 0)
        },
        "homeTimeoutsUsed": 2 - current_score.get("homeTimeouts", 2),
        "awayTimeoutsUsed": 2 - current_score.get("awayTimeouts", 2),
        "substitutions": current_score.get("substitutionLog", []),
        "matchDuration": match_duration
    }

    response = Response(
        json.dumps(export_data, indent=4),
        mimetype='application/json',
        headers={'Content-Disposition': 'attachment;filename=match_export.json'}
    )
    return response

@app.route("/export_match_csv")
def export_match_csv():
    """
    Export match data as CSV file.
    """
    history = current_score.get("scoreHistory", [])

    csv_lines = ["Point,Home Score,Away Score,Scoring Team"]

    last_home = 0
    last_away = 0
    point_num = 1

    for entry in history:
        home_scored = entry.get("homeScore", 0) > last_home
        scoring_team = current_score.get("homeName", "Home") if home_scored else current_score.get("awayName", "Away")

        csv_lines.append(f"{point_num},{entry.get('homeScore', 0)},{entry.get('awayScore', 0)},{scoring_team}")

        last_home = entry.get("homeScore", 0)
        last_away = entry.get("awayScore", 0)
        point_num += 1

    csv_content = "\n".join(csv_lines)

    response = Response(
        csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment;filename=match_export.csv'}
    )
    return response

@app.route("/export_match")
def export_match():
    """
    Route for match export page.
    """
    return app.send_static_file("export_match.html")

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    """
    Serve uploaded files from the UPLOAD_FOLDER.
    """
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@socketio.on('connect')
def handle_connect():
    """Send current state to client upon connection."""
    current_score["timerElapsed"] = compute_timer_elapsed(current_score)
    emit('score_update', current_score)

if __name__ == "__main__":
    def handle_exit(sig, frame):
        print("\nShutting down VolleyScore Server...")
        os._exit(0)

    signal.signal(signal.SIGINT, handle_exit)

    print("VolleyScore Server starting...")
    print("-" * 40)
    print(f"Control Panel: http://{get_local_ip()}:{PORT}/control_panel")
    print("-" * 40)

    # Same gevent server socketio.run() would build, on a dual-stack socket
    from gevent import pywsgi
    from geventwebsocket.handler import WebSocketHandler
    pywsgi.WSGIServer(make_listener(PORT), app,
                      handler_class=WebSocketHandler, log=None).serve_forever()