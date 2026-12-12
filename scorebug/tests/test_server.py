import json
import time

import pytest
import requests

from conftest import URL


def get_state():
    r = requests.get(f"{URL}/current")
    r.raise_for_status()
    return r.json()


def post_update(data):
    return requests.post(f"{URL}/update", data=data)


def post(route, data=None):
    return requests.post(f"{URL}/{route}", data=data or {})


# ============================================
# TIMER
# ============================================

def test_first_point_auto_start_has_zero_accumulated(clean_state):
    r = post_update({"homeScore": 1, "awayScore": 0})
    assert r.status_code == 200
    s = get_state()
    assert s["timerStarted"] is True
    assert s["timerStartTimestamp"] is not None
    assert s["accumulatedTime"] == 0


def test_timer_resume_shifts_start_and_accumulates(clean_state):
    post("/timer_control", {"action": "start"})
    s = get_state()
    start0 = s["timerStartTimestamp"]
    time.sleep(0.6)
    post("/timer_control", {"action": "pause"})
    s = get_state()
    paused_at = s["timerPausedTimestamp"]
    time.sleep(0.3)
    post("/timer_control", {"action": "resume"})
    s = get_state()
    assert s["timerPaused"] is False
    assert abs(s["accumulatedTime"] - (paused_at - start0)) < 0.3
    assert s["timerStartTimestamp"] >= paused_at


def test_elapsed_time_after_pause_resume(clean_state):
    post("/timer_control", {"action": "start"})
    time.sleep(1.0)
    post("/timer_control", {"action": "pause"})
    time.sleep(0.5)
    post("/timer_control", {"action": "resume"})
    time.sleep(1.0)
    s = get_state()
    displayed = s["accumulatedTime"] + (time.time() - s["timerStartTimestamp"])
    assert 1.6 <= displayed <= 2.3


def test_timer_elapsed_frozen_while_paused(clean_state):
    post("/timer_control", {"action": "start"})
    time.sleep(1.0)
    post("/timer_control", {"action": "pause"})
    paused_first = get_state()["timerElapsed"]
    time.sleep(0.7)
    s = get_state()
    # While paused, the authoritative elapsed value must stay frozen
    assert abs(s["timerElapsed"] - paused_first) < 0.3


def test_timer_elapsed_advances_while_running(clean_state):
    post("/timer_control", {"action": "start"})
    s0 = get_state()
    time.sleep(1.1)
    s1 = get_state()
    assert s1["timerElapsed"] - s0["timerElapsed"] >= 0.9
    assert s1["timerElapsed"] > 0


# ============================================
# SCORE HISTORY
# ============================================

def test_set_completion_records_winning_point_and_resets(clean_state):
    r = post_update({"homeScore": 25, "awayScore": 20})
    assert r.status_code == 200
    s = get_state()
    assert s["homeSets"] == 1
    assert s["awaySets"] == 0
    assert s["currentSet"] == 2
    assert s["homeScore"] == 0
    assert s["awayScore"] == 0
    assert s["previousSetScores"] == [{"home": 25, "away": 20}, None, None, None, None]
    assert {"homeScore": 25, "awayScore": 20} in s["scoreHistory"]


def test_score_history_keeps_more_than_five_points(clean_state):
    for i in range(1, 8):
        r = post_update({"homeScore": i, "awayScore": 0})
        assert r.status_code == 200
    s = get_state()
    assert len(s["scoreHistory"]) == 7


def test_csv_export_includes_completed_set_point(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    r = requests.get(f"{URL}/export_match_csv")
    assert r.status_code == 200
    assert "25,20" in r.text
    assert len(r.text.strip().splitlines()) >= 2


def test_game_reset_clears_score_history(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    assert get_state()["currentSet"] == 2
    r = post_update({"homeScore": 0, "awayScore": 0, "homeSets": 0, "awaySets": 0,
                     "currentSet": 1})
    assert r.status_code == 200
    s = get_state()
    assert s["currentSet"] == 1
    assert s["scoreHistory"] == []


# ============================================
# SET COMPLETION
# ============================================

def test_fifth_set_ends_at_15(clean_state):
    post_update({"currentSet": 5})
    r = post_update({"homeScore": 15, "awayScore": 13})
    assert r.status_code == 200
    s = get_state()
    assert s["homeSets"] == 1
    assert s["currentSet"] == 5
    assert s["homeScore"] == 0


def test_set_completes_at_25_0(clean_state):
    r = post_update({"homeScore": 25, "awayScore": 0})
    assert r.status_code == 200
    s = get_state()
    assert s["homeSets"] == 1
    assert s["currentSet"] == 2
    assert s["previousSetScores"][0] == {"home": 25, "away": 0}
    assert s["homeScore"] == 0


def test_set_completes_at_0_25(clean_state):
    r = post_update({"homeScore": 0, "awayScore": 25})
    assert r.status_code == 200
    s = get_state()
    assert s["awaySets"] == 1
    assert s["currentSet"] == 2
    assert s["previousSetScores"][0] == {"home": 0, "away": 25}


def test_score_only_update_keeps_sets_and_current_set(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    assert get_state()["currentSet"] == 2
    r = post_update({"homeScore": 3, "awayScore": 1})
    assert r.status_code == 200
    s = get_state()
    assert s["homeSets"] == 1
    assert s["currentSet"] == 2


def test_manual_set_change_recomputes_current_set(clean_state):
    r = post_update({"homeSets": 2})
    assert r.status_code == 200
    s = get_state()
    assert s["homeSets"] == 2
    assert s["currentSet"] == 3


def test_previous_sets_update_preserves_scores_and_sets(clean_state):
    post_update({"homeScore": 5, "awayScore": 3, "homeSets": 1})
    r = post_update({
        "previousSetScores": json.dumps([{"home": 25, "away": 20}, None, None, None, None]),
    })
    assert r.status_code == 200
    s = get_state()
    assert s["homeScore"] == 5
    assert s["awayScore"] == 3
    assert s["homeSets"] == 1
    assert s["currentSet"] == 2
    assert s["previousSetScores"][0] == {"home": 25, "away": 20}


def test_history_not_wiped_by_normal_updates(clean_state):
    post_update({"homeScore": 1, "awayScore": 0})
    post_update({"homeScore": 2, "awayScore": 0})
    post_update({"homeScore": 0, "awayScore": 0})
    s = get_state()
    assert len(s["scoreHistory"]) == 2


def test_explicit_reset_flag_clears_history(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    assert get_state()["currentSet"] == 2
    r = post_update({
        "homeScore": 0, "awayScore": 0, "homeSets": 0, "awaySets": 0,
        "currentSet": 1, "resetGame": "true",
    })
    assert r.status_code == 200
    s = get_state()
    assert s["currentSet"] == 1
    assert s["scoreHistory"] == []
    assert s["previousSetScores"] == [None, None, None, None, None]


def test_set_completion_no_duplicate_when_client_recorded_set(clean_state):
    r = post_update({
        "homeScore": 25, "awayScore": 20, "homeSets": 1,
        "previousSetScores": json.dumps([{"home": 25, "away": 20}, None, None, None, None]),
    })
    assert r.status_code == 200
    s = get_state()
    assert s["previousSetScores"] == [{"home": 25, "away": 20}, None, None, None, None]
    assert s["homeSets"] == 1


def test_previous_set_slots_fill_in_order(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    assert get_state()["currentSet"] == 2
    post_update({"homeScore": 18, "awayScore": 25})
    s = get_state()
    assert s["currentSet"] == 3
    assert s["previousSetScores"][0] == {"home": 25, "away": 20}
    assert s["previousSetScores"][1] == {"home": 18, "away": 25}
    assert s["previousSetScores"][2] is None


def test_delete_one_set_keeps_others(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    post_update({"homeScore": 18, "awayScore": 25})
    # Delete set 1 only (slot 0 -> None); set 2 must stay
    r = post_update({
        "previousSetScores": json.dumps([None, {"home": 18, "away": 25}, None, None, None]),
    })
    assert r.status_code == 200
    s = get_state()
    assert s["previousSetScores"][0] is None
    assert s["previousSetScores"][1] == {"home": 18, "away": 25}


def test_legacy_compressed_previous_sets_normalized(clean_state):
    r = post_update({
        "homeScore": 1, "awayScore": 0,
        "previousSetScores": json.dumps([{"home": 25, "away": 20}]),
    })
    assert r.status_code == 200
    s = get_state()
    assert len(s["previousSetScores"]) == 5
    assert s["previousSetScores"][0] == {"home": 25, "away": 20}
    assert s["previousSetScores"][1] is None


def test_reset_game_clears_previous_set_slots(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    r = post_update({
        "homeScore": 0, "awayScore": 0, "homeSets": 0, "awaySets": 0,
        "currentSet": 1,
        "previousSetScores": json.dumps([None, None, None, None, None]),
    })
    assert r.status_code == 200
    s = get_state()
    assert s["currentSet"] == 1
    assert s["previousSetScores"] == [None, None, None, None, None]


# ============================================
# RESET CONFIG
# ============================================

def test_reset_config_clears_score_history(clean_state):
    post_update({"homeScore": 1, "awayScore": 0})
    r = post("/reset_config")
    assert r.status_code == 200
    assert get_state()["scoreHistory"] == []
    post_update({"homeScore": 1, "awayScore": 0})
    r = post("/reset_config")
    assert r.status_code == 200
    assert get_state()["scoreHistory"] == []


# ============================================
# IMPORT CONFIG
# ============================================

def test_import_minimal_config_merges_with_defaults(clean_state):
    minimal = json.dumps({"homeName": "X", "awayName": "Y"})
    r = requests.post(
        f"{URL}/import_config",
        files={"configFile": ("c.json", minimal.encode(), "application/json")},
    )
    assert r.status_code == 200
    s = get_state()
    assert s["homeName"] == "X"
    assert s["homeTimeouts"] == 2
    r = post_update({"homeScore": 1, "awayScore": 0})
    assert r.status_code == 200
    r = post("/timeout_control", {"team": "home", "change": -1})
    assert r.status_code == 200
    assert get_state()["homeTimeouts"] == 1


# ============================================
# PLAYERS
# ============================================

def test_update_sets_player_names(clean_state):
    r = post_update({"homeP1": "Alice", "homeP2": "Bob", "awayP1": "Zed"})
    assert r.status_code == 200
    s = get_state()
    assert s["homePlayers"][0] == "Alice"
    assert s["homePlayers"][1] == "Bob"
    assert s["awayPlayers"][0] == "Zed"


def test_update_clears_player_name_when_sent_empty(clean_state):
    post_update({"homeP1": "Alice"})
    r = post_update({"homeP1": ""})
    assert r.status_code == 200
    assert get_state()["homePlayers"][0] == ""


def test_update_preserves_players_when_fields_not_sent(clean_state):
    post_update({"homeP1": "Alice"})
    r = post_update({"homeScore": 2})
    assert r.status_code == 200
    s = get_state()
    assert s["homePlayers"][0] == "Alice"


# ============================================
# OVERLAY ROUTES
# ============================================

def test_clean_overlay_routes(clean_state):
    for route in ["/", "/control_panel", "/scorebug_sets", "/match_timer", "/timeouts",
                  "/score_history", "/export_match", "/home_formation", "/away_formation",
                  "/dual_formation", "/substitution"]:
        r = requests.get(f"{URL}{route}")
        assert r.status_code == 200, f"{route} returned {r.status_code}"


def test_static_overlay_files_still_served(clean_state):
    for path in ["/static/scorebug.html", "/static/home_formation.html",
                 "/static/away_formation.html", "/static/dual_formation.html"]:
        r = requests.get(f"{URL}{path}")
        assert r.status_code == 200, f"{path} returned {r.status_code}"


# ============================================
# REGRESSION GUARDS
# ============================================

def test_update_score_and_possession(clean_state):
    r = post_update({"homeScore": 12, "awayScore": 9, "possession": "home"})
    assert r.status_code == 200
    s = get_state()
    assert s["homeScore"] == 12
    assert s["awayScore"] == 9
    assert s["possession"] == "home"


def test_pin_gate_rejects_wrong_pin(clean_state):
    post_update({"pin": "1234", "isSettingPin": "true", "newPin": "1234",
                 "confirmPin": "1234"})
    r = post_update({"homeScore": 5, "pin": "0000"})
    assert r.status_code == 403
    assert get_state()["homeScore"] == 0


def test_timeout_control_bounds(clean_state):
    post("/timeout_control", {"team": "home", "change": -5})
    assert get_state()["homeTimeouts"] == 0
    post("/timeout_control", {"team": "away", "change": 5})
    assert get_state()["awayTimeouts"] == 2


# ============================================
# TIMER EDGE CASES
# ============================================

def test_timer_start_while_running_keeps_timestamp(clean_state):
    post("/timer_control", {"action": "start"})
    s = get_state()
    ts1 = s["timerStartTimestamp"]
    time.sleep(0.4)
    post("/timer_control", {"action": "start"})
    s = get_state()
    assert s["timerStarted"] is True
    assert s["timerStartTimestamp"] == ts1
    assert s["timerPaused"] is False


def test_timer_reset_clears_all_timer_state(clean_state):
    post("/timer_control", {"action": "start"})
    time.sleep(0.5)
    post("/timer_control", {"action": "pause"})
    post_update({"homeScore": 1, "awayScore": 0})
    assert len(get_state()["scoreHistory"]) == 1
    r = post("/timer_control", {"action": "reset"})
    assert r.status_code == 200
    s = get_state()
    assert s["timerStarted"] is False
    assert s["timerPaused"] is False
    assert s["timerStartTimestamp"] is None
    assert s["timerPausedTimestamp"] is None
    assert s["accumulatedTime"] == 0
    assert s["timerElapsed"] == 0


def test_timer_reset_only_touches_the_timer(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})  # set 1 done -> set 2
    post_update({"homeScore": 3, "awayScore": 1})
    before = get_state()
    assert before["currentSet"] == 2
    r = post("/timer_control", {"action": "reset"})
    assert r.status_code == 200
    s = get_state()
    assert s["timerStarted"] is False
    assert s["scoreHistory"] == before["scoreHistory"]
    assert s["currentSet"] == 2
    assert (s["homeScore"], s["awayScore"], s["homeSets"]) == (3, 1, 1)
    assert s["previousSetScores"] == before["previousSetScores"]


def test_export_match_json_duration_formats(clean_state):
    post("/timer_control", {"action": "start"})
    time.sleep(1.1)
    r = requests.get(f"{URL}/export_match_json")
    assert r.status_code == 200
    data = r.json()
    assert data["matchDuration"] == "00:01"
    assert data["homeTeam"] == "Home"
    assert data["awayTeam"] == "Away"
    assert data["finalScore"] == {"homeSets": 0, "awaySets": 0, "homePoints": 0, "awayPoints": 0}
    post("/timer_control", {"action": "pause"})
    r = requests.get(f"{URL}/export_match_json")
    data = r.json()
    assert data["matchDuration"] == "00:01"


# ============================================
# TIMEOUT RESETS
# ============================================

def test_timeouts_reset_on_set_completion(clean_state):
    post("/timeout_control", {"team": "home", "change": -1})
    assert get_state()["homeTimeouts"] == 1
    post_update({"homeScore": 25, "awayScore": 20})
    s = get_state()
    assert s["currentSet"] == 2
    assert s["homeTimeouts"] == 2
    assert s["awayTimeouts"] == 2


def test_timeouts_reset_on_manual_set_change(clean_state):
    post("/timeout_control", {"team": "away", "change": -1})
    assert get_state()["awayTimeouts"] == 1
    r = post_update({"homeSets": 2})
    assert r.status_code == 200
    s = get_state()
    assert s["currentSet"] == 3
    assert s["homeTimeouts"] == 2
    assert s["awayTimeouts"] == 2


# ============================================
# PIN LIFECYCLE
# ============================================

def set_pin(pin="1234"):
    return post_update({"pin": "", "isSettingPin": "true", "newPin": pin, "confirmPin": pin})


def test_pin_set_for_first_time(clean_state):
    r = set_pin()
    assert r.status_code == 200
    assert get_state()["pin"] == "1234"


def test_pin_change_with_correct_current_pin(clean_state):
    set_pin("1234")
    r = post_update({"pin": "1234", "isSettingPin": "true", "newPin": "5678", "confirmPin": "5678"})
    assert r.status_code == 200
    assert get_state()["pin"] == "5678"


def test_pin_change_rejects_wrong_current_pin(clean_state):
    set_pin("1234")
    r = post_update({"pin": "0000", "isSettingPin": "true", "newPin": "5678", "confirmPin": "5678"})
    assert r.status_code == 403
    assert get_state()["pin"] == "1234"


def test_pin_rejects_invalid_format(clean_state):
    r = post_update({"pin": "", "isSettingPin": "true", "newPin": "12ab", "confirmPin": "12ab"})
    assert r.status_code == 403
    assert get_state()["pin"] == ""
    r = post_update({"pin": "", "isSettingPin": "true", "newPin": "123", "confirmPin": "123"})
    assert r.status_code == 403
    r = post_update({"pin": "", "isSettingPin": "true", "newPin": "1111", "confirmPin": "2222"})
    assert r.status_code == 403


def test_timer_control_pin_gate(clean_state):
    set_pin()
    r = post("/timer_control", {"action": "start", "pin": "0000"})
    assert r.status_code == 403
    assert get_state()["timerStarted"] is False
    r = post("/timer_control", {"action": "start", "pin": "1234"})
    assert r.status_code == 200
    assert get_state()["timerStarted"] is True


def test_timeout_control_pin_gate(clean_state):
    set_pin()
    r = post("/timeout_control", {"team": "home", "change": -1, "pin": "0000"})
    assert r.status_code == 403
    assert get_state()["homeTimeouts"] == 2
    r = post("/timeout_control", {"team": "home", "change": -1, "pin": "1234"})
    assert r.status_code == 200
    assert get_state()["homeTimeouts"] == 1


# ============================================
# EXPORTS
# ============================================

def test_export_config_roundtrip(clean_state):
    post_update({"homeName": "Ribera", "awayName": "Sciacca", "homeScore": 7, "awayScore": 5})
    r = requests.get(f"{URL}/export_config")
    assert r.status_code == 200
    data = r.json()
    assert data["homeName"] == "Ribera"
    assert data["awayName"] == "Sciacca"
    assert data["homeScore"] == 7
    assert data["awayScore"] == 5
    assert data["homeSets"] == 0
    assert len(data["previousSetScores"]) == 5


def test_export_match_json_content(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    post_update({"homeScore": 3, "awayScore": 1})
    r = requests.get(f"{URL}/export_match_json")
    assert r.status_code == 200
    data = r.json()
    assert data["homeTeam"] == "Home"
    assert data["previousSetScores"][0] == {"home": 25, "away": 20}
    assert data["finalScore"]["homeSets"] == 1
    assert len(data["scoreHistory"]) == 2
    assert data["homeTimeoutsUsed"] == 0


def test_export_match_csv_content(clean_state):
    post_update({"homeScore": 1, "awayScore": 0})
    post_update({"homeScore": 2, "awayScore": 0})
    post_update({"homeScore": 2, "awayScore": 1})
    r = requests.get(f"{URL}/export_match_csv")
    assert r.status_code == 200
    lines = r.text.strip().split("\n")
    assert lines[0] == "Point,Home Score,Away Score,Scoring Team"
    assert len(lines) == 4
    assert lines[3].startswith("3,2,1,")


def test_qrcode_image(clean_state):
    r = requests.get(f"{URL}/qrcode_image")
    assert r.status_code == 200
    assert "image" in r.headers.get("Content-Type", "")


# ============================================
# DAILY CSV (timeouts/timer all but theme, daily append)
# ============================================

def test_daily_csv_has_timeout_timer_fields(clean_state):
    post_update({"homeScore": 1})
    from conftest import get_daily_rows
    rows = get_daily_rows()
    assert len(rows) >= 1
    header = list(rows[0].keys())
    for col in ["homeTimeouts", "awayTimeouts", "homeTimeoutsUsed", "awayTimeoutsUsed",
                "currentSet", "timerStarted", "timerPaused", "timerElapsed", "accumulatedTime",
                "matchTitle", "possession"]:
        assert col in header, f"missing {col} in {header}"
    for theme_col in ["themeBgPrimary", "themeAccent"]:
        assert theme_col not in header


def test_daily_log_on_timeout_change_via_update(clean_state):
    # currentSet change via /update should log a row (covers widened guard)
    r = post_update({"homeSets": 1})
    assert r.status_code == 200
    from conftest import get_daily_rows
    rows = get_daily_rows()
    assert any(str(row.get("currentSet", "")) == "2" for row in rows)


def test_daily_log_on_timer_pause(clean_state):
    post("/timer_control", {"action": "start"})
    post("/timer_control", {"action": "pause"})
    from conftest import get_daily_rows
    rows = get_daily_rows()
    assert any(row.get("timerPaused") == "True" for row in rows)


def test_daily_log_on_timeout_use(clean_state):
    post("/timeout_control", {"team": "home", "change": -1})
    from conftest import get_daily_rows
    rows = get_daily_rows()
    assert any(row.get("homeTimeouts") == "1" for row in rows)


def test_daily_csv_appends_not_overwrites(clean_state):
    post_update({"homeScore": 1})
    from conftest import get_daily_rows
    n1 = len(get_daily_rows())
    post_update({"homeScore": 2})
    n2 = len(get_daily_rows())
    assert n2 == n1 + 1


@pytest.mark.parametrize("field,value", [
    ("homeScore", "abc"),
    ("awayScore", "1.5"),
    ("homeSets", "-1"),
    ("awaySets", "x"),
    ("currentSet", "9"),
    ("currentSet", "zero"),
])
def test_update_rejects_invalid_numbers(clean_state, field, value):
    post_update({"homeScore": 3, "awayScore": 2})
    before = get_state()
    r = post_update({field: value, "homeName": "Changed"})
    assert r.status_code == 400
    assert r.json()["status"] == "error"
    after = get_state()
    # Rejected as a whole: nothing in the request is applied
    for k in ("homeScore", "awayScore", "homeSets", "awaySets", "currentSet", "homeName"):
        assert after[k] == before[k]


def test_update_ignores_empty_numeric_fields(clean_state):
    post_update({"homeScore": 3})
    r = post_update({"homeScore": "", "awayScore": " "})
    assert r.status_code == 200
    assert get_state()["homeScore"] == 3


@pytest.mark.parametrize("data", [
    {"team": "home", "change": "x"},
    {"team": "home", "change": "1.5"},
    {"team": "nobody", "change": "-1"},
])
def test_timeout_control_rejects_invalid_input(clean_state, data):
    r = post("/timeout_control", data)
    assert r.status_code == 400
    assert r.json()["status"] == "error"
    s = get_state()
    assert (s["homeTimeouts"], s["awayTimeouts"]) == (2, 2)


def test_server_answers_on_ipv6_loopback(clean_state):
    # "localhost" resolves to ::1 first on Windows: an IPv4-only listener makes
    # every request wait for the IPv6 attempt to fail (~2s) before falling back.
    from conftest import PORT
    r = requests.get(f"http://[::1]:{PORT}/current", timeout=2)
    assert r.status_code == 200


def test_daily_csv_handles_non_latin_team_names(clean_state):
    r = post_update({"homeName": "Łódź", "homeScore": 1})
    assert r.status_code == 200
    r = post_update({"homeScore": 2})  # later updates must keep working
    assert r.status_code == 200
    from conftest import get_daily_rows
    assert get_daily_rows()[-1]["homeName"] == "Łódź"


# ============================================
# RESET EDGE CASES
# ============================================

def test_reset_game_flag_alone_clears_history(clean_state):
    post_update({"homeScore": 25, "awayScore": 20})
    assert get_state()["currentSet"] == 2
    r = post_update({"homeScore": 0, "awayScore": 0, "resetGame": "true"})
    assert r.status_code == 200
    s = get_state()
    assert s["scoreHistory"] == []
    assert s["previousSetScores"] == [None] * 5
    # currentSet is client-owned: flag alone clears state but keeps the set
    assert s["currentSet"] == 2
    # the panel sends the full reset (currentSet 1), which does move it back
    r = post_update({"homeScore": 0, "awayScore": 0, "currentSet": "1", "homeSets": 0, "awaySets": 0, "resetGame": "true"})
    assert r.status_code == 200
    assert get_state()["currentSet"] == 1


def test_current_set_clamped_at_5(clean_state):
    r = post_update({"homeSets": 4, "awaySets": 4})
    assert r.status_code == 200
    s = get_state()
    assert s["currentSet"] == 5
    r = post_update({"homeSets": 9, "awaySets": 9})
    s = get_state()
    assert s["currentSet"] == 5


def test_score_history_kept_full(clean_state):
    for i in range(1, 9):
        post_update({"homeScore": i, "awayScore": 0})
    s = get_state()
    assert len(s["scoreHistory"]) == 8


# ============================================
# THEME COLORS & OVERLAY VISIBILITY
# ============================================

def test_theme_colors_defaults_in_current(clean_state):
    s = get_state()
    assert s["themeBgPrimary"] == "#142850"
    assert s["themeBgSecondary"] == "#0a1f3c"
    assert s["themeAccent"] == "#F0A500"
    assert s["themeAccentSecondary"] == "#B87B00"
    assert s["themeBorder"] == "#2a406b"


def test_overlay_visibility_defaults_all_hidden(clean_state):
    s = get_state()
    assert s["overlayVisibility"] == {
        "scorebug_sets": False,
        "timer": False,
        "timeouts": False,
        "score_history": False,
    }


def test_update_theme_colors_persist(clean_state):
    r = post_update({
        "themeBgPrimary": "#111111", "themeBgSecondary": "#222222",
        "themeAccent": "#00FF00", "themeAccentSecondary": "#33CC33",
        "themeBorder": "#444444",
    })
    assert r.status_code == 200
    s = get_state()
    assert s["themeBgPrimary"] == "#111111"
    assert s["themeAccent"] == "#00FF00"


def test_theme_colors_survive_later_score_update(clean_state):
    post_update({"themeAccent": "#00FF00"})
    r = post_update({"homeScore": 1, "awayScore": 0})
    assert r.status_code == 200
    assert get_state()["themeAccent"] == "#00FF00"


def test_overlay_toggle_sets_flags(clean_state):
    r = post_update({"overlay_timer": "true", "overlay_timeouts": "true",
                     "overlay_history": "false", "overlay_sets": "false"})
    assert r.status_code == 200
    s = get_state()
    assert s["overlayVisibility"]["timer"] is True
    assert s["overlayVisibility"]["timeouts"] is True
    assert s["overlayVisibility"]["score_history"] is False
    assert s["overlayVisibility"]["scorebug_sets"] is False


def test_overlay_toggle_fields_absent_keeps_existing(clean_state):
    post_update({"overlay_timer": "true"})
    r = post_update({"homeScore": 2})
    assert r.status_code == 200
    assert get_state()["overlayVisibility"]["timer"] is True


# ============================================
# KEYBOARD SHORTCUTS
# ============================================

def test_keyboard_shortcuts_defaults_in_current(clean_state):
    s = get_state()
    assert s["keyboardShortcuts"]["home_point_plus"] == "1"
    assert s["keyboardShortcuts"]["away_point_plus"] == "2"
    assert s["keyboardShortcuts"]["timer_toggle"] == "t"
    assert s["keyboardShortcuts"]["overlay_sets"] == "ctrl+1"


def test_keyboard_shortcuts_saved_and_persist(clean_state):
    new_map = {
        "timer_toggle": "q",
        "home_point_plus": "",
        "tab_settings": "ctrl+shift+9",
    }
    r = post_update({"keyboardShortcuts": json.dumps(new_map)})
    assert r.status_code == 200
    s = get_state()
    assert s["keyboardShortcuts"]["timer_toggle"] == "q"
    assert s["keyboardShortcuts"]["home_point_plus"] == ""
    assert s["keyboardShortcuts"]["tab_settings"] == "ctrl+shift+9"
    # Unchanged keys keep their previous values
    assert s["keyboardShortcuts"]["away_point_plus"] == "2"


def test_keyboard_shortcuts_survive_score_update(clean_state):
    post_update({"keyboardShortcuts": json.dumps({"timer_toggle": "q"})})
    r = post_update({"homeScore": 1, "awayScore": 0})
    assert r.status_code == 200
    s = get_state()
    assert s["keyboardShortcuts"]["timer_toggle"] == "q"


def test_keyboard_shortcuts_invalid_json_ignored(clean_state):
    post_update({"keyboardShortcuts": json.dumps({"timer_toggle": "q"})})
    r = post_update({"keyboardShortcuts": "not json{{"})
    assert r.status_code == 200
    assert get_state()["keyboardShortcuts"]["timer_toggle"] == "q"


# ============================================
# SUBSTITUTION GRAPHIC
# ============================================

def post_sub(data):
    return post("/substitution_control", data)


def trigger(**overrides):
    data = {"action": "trigger", "team": "home", "type": "temporary",
            "outName": "Esposito", "inName": "De Luca", "slot": "4", "duration": "0"}
    data.update(overrides)
    return post_sub(data)


def set_lineup(team="home", names=("Rossi", "Bianchi", "Verdi", "Esposito", "Russo", "Ferrari")):
    post_update({f"{team}P{i + 1}": n for i, n in enumerate(names)})


def test_substitution_defaults(clean_state):
    s = get_state()
    assert s["substitution"]["visible"] is False
    assert s["substitution"]["id"] == 0
    assert s["substitutionLog"] == []


def test_substitution_trigger_goes_on_air_and_is_logged(clean_state):
    set_lineup()
    post_update({"homeScore": 7, "awayScore": 5})
    r = trigger()
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "id": 1}
    s = get_state()
    sub = s["substitution"]
    assert sub["visible"] is True
    assert (sub["team"], sub["type"], sub["outName"], sub["inName"], sub["slot"]) == \
        ("home", "temporary", "Esposito", "De Luca", 4)
    entry = s["substitutionLog"][0]
    assert entry["id"] == 1 and entry["set"] == 1
    assert (entry["homeScore"], entry["awayScore"]) == (7, 5)
    assert entry["returned"] is False


def test_substitution_updates_lineup_slot(clean_state):
    set_lineup()
    trigger()
    assert get_state()["homePlayers"] == ["Rossi", "Bianchi", "Verdi", "De Luca", "Russo", "Ferrari"]


def test_substitution_can_leave_lineup_alone(clean_state):
    set_lineup()
    trigger(updateLineup="false")
    assert get_state()["homePlayers"][3] == "Esposito"


def test_substitution_without_slot_does_not_touch_lineup(clean_state):
    set_lineup()
    r = trigger(slot="", outName="Someone Else")
    assert r.status_code == 200
    assert get_state()["homePlayers"] == ["Rossi", "Bianchi", "Verdi", "Esposito", "Russo", "Ferrari"]


def test_substitution_away_team_and_trimmed_names(clean_state):
    set_lineup("away")
    r = trigger(team="away", type="permanent", outName="  Esposito ", inName=" Nuovo  ")
    assert r.status_code == 200
    s = get_state()
    assert s["substitution"]["team"] == "away"
    assert s["substitution"]["inName"] == "Nuovo"
    assert s["awayPlayers"][3] == "Nuovo"
    assert s["homePlayers"] == [""] * 6


def test_substitution_ids_increase(clean_state):
    assert trigger().json()["id"] == 1
    assert trigger(inName="B").json()["id"] == 2
    assert trigger(inName="C").json()["id"] == 3
    assert [e["id"] for e in get_state()["substitutionLog"]] == [1, 2, 3]


@pytest.mark.parametrize("overrides", [
    {"team": "nobody"},
    {"team": ""},
    {"type": "forever"},
    {"type": "return"},          # server-generated only
    {"outName": ""},
    {"inName": "   "},
    {"inName": "esposito"},      # same player (case-insensitive)
    {"inName": "x" * 41},
    {"slot": "0"},
    {"slot": "7"},
    {"slot": "x"},
    {"duration": "-1"},
    {"duration": "61"},
    {"duration": "soon"},
])
def test_substitution_rejects_invalid_input(clean_state, overrides):
    set_lineup()
    r = trigger(**overrides)
    assert r.status_code == 400
    assert r.json()["status"] == "error"
    s = get_state()
    # Rejected as a whole: nothing logged, nothing on air, lineup untouched
    assert s["substitutionLog"] == []
    assert s["substitution"]["visible"] is False
    assert s["homePlayers"][3] == "Esposito"


def test_substitution_unknown_action_rejected(clean_state):
    r = post_sub({"action": "explode"})
    assert r.status_code == 400
    assert post_sub({}).status_code == 400


def test_substitution_pin_gate(clean_state):
    set_pin()
    r = trigger(pin="0000")
    assert r.status_code == 403
    assert get_state()["substitutionLog"] == []
    assert post_sub({"action": "toggle", "pin": "0000"}).status_code == 403
    r = trigger(pin="1234")
    assert r.status_code == 200
    assert len(get_state()["substitutionLog"]) == 1


def test_substitution_return_restores_player_and_logs(clean_state):
    set_lineup()
    trigger()
    r = post_sub({"action": "return", "id": "1", "duration": "0"})
    assert r.status_code == 200
    s = get_state()
    assert s["homePlayers"][3] == "Esposito"
    first, second = s["substitutionLog"]
    assert first["returned"] is True
    assert second["type"] == "return" and second["returnOf"] == 1
    # Shown with the names swapped: the original player comes IN
    assert (s["substitution"]["inName"], s["substitution"]["outName"]) == ("Esposito", "De Luca")
    assert s["substitution"]["type"] == "return" and s["substitution"]["visible"] is True


def test_substitution_return_only_once(clean_state):
    trigger()
    assert post_sub({"action": "return", "id": "1"}).status_code == 200
    r = post_sub({"action": "return", "id": "1"})
    assert r.status_code == 400
    assert len(get_state()["substitutionLog"]) == 2


def test_substitution_permanent_cannot_be_returned(clean_state):
    trigger(type="permanent")
    r = post_sub({"action": "return", "id": "1"})
    assert r.status_code == 400
    assert len(get_state()["substitutionLog"]) == 1


@pytest.mark.parametrize("bad_id", ["99", "0", "x", ""])
def test_substitution_return_unknown_id(clean_state, bad_id):
    trigger()
    assert post_sub({"action": "return", "id": bad_id}).status_code == 400


def test_substitution_return_without_lineup_update(clean_state):
    set_lineup()
    trigger()
    post_update({"homeP4": "Manual Edit"})
    post_sub({"action": "return", "id": "1", "updateLineup": "false"})
    assert get_state()["homePlayers"][3] == "Manual Edit"


def test_substitution_show_hide_toggle(clean_state):
    r = post_sub({"action": "show"})
    assert r.status_code == 400  # nothing to show yet
    trigger()
    assert post_sub({"action": "hide"}).json()["visible"] is False
    assert get_state()["substitution"]["visible"] is False
    assert post_sub({"action": "show", "duration": "0"}).json()["visible"] is True
    assert post_sub({"action": "toggle"}).json()["visible"] is False
    assert post_sub({"action": "toggle", "duration": "0"}).json()["visible"] is True
    # Hiding and re-showing never adds a log entry
    assert len(get_state()["substitutionLog"]) == 1


def test_substitution_auto_hides_after_duration(clean_state):
    trigger(duration="1")
    assert get_state()["substitution"]["visible"] is True
    time.sleep(1.6)
    s = get_state()
    assert s["substitution"]["visible"] is False
    # Hiding keeps the event, so "show last" still works
    assert s["substitution"]["inName"] == "De Luca"


def test_substitution_duration_zero_stays_on_air(clean_state):
    trigger(duration="0")
    time.sleep(1.6)
    assert get_state()["substitution"]["visible"] is True


def test_substitution_remembers_last_duration(clean_state):
    trigger(duration="5")
    assert get_state()["substitution"]["duration"] == 5
    trigger(inName="B", duration="")
    assert get_state()["substitution"]["duration"] == 5


def test_substitution_new_trigger_is_not_hidden_by_old_timer(clean_state):
    trigger(duration="1")
    time.sleep(0.6)
    trigger(inName="Second", duration="2")
    time.sleep(0.8)  # the first timer's moment has passed
    s = get_state()
    assert s["substitution"]["visible"] is True and s["substitution"]["inName"] == "Second"
    time.sleep(1.4)
    assert get_state()["substitution"]["visible"] is False


def test_substitution_manual_hide_cancels_timer(clean_state):
    trigger(duration="1")
    post_sub({"action": "hide"})
    post_sub({"action": "show", "duration": "0"})  # on air again, no timer
    time.sleep(1.6)
    assert get_state()["substitution"]["visible"] is True


def test_substitution_survives_score_updates(clean_state):
    set_lineup()
    trigger()
    post_update({"homeScore": 3, "awayScore": 1})
    s = get_state()
    assert s["substitution"]["visible"] is True
    assert len(s["substitutionLog"]) == 1
    assert s["homePlayers"][3] == "De Luca"


def test_substitution_game_reset_clears_log_and_takes_it_off_air(clean_state):
    trigger()
    post_update({"resetGame": "true", "homeScore": 0, "awayScore": 0})
    s = get_state()
    assert s["substitutionLog"] == []
    assert s["substitution"]["visible"] is False
    # The last substitution is gone too: "Show last" must not replay the
    # previous match's names, which no longer match the cleared lineup
    assert (s["substitution"]["inName"], s["substitution"]["outName"]) == ("", "")
    assert s["substitution"]["id"] == 0
    assert post_sub({"action": "show"}).status_code == 400


def test_substitution_reset_config_clears_everything(clean_state):
    trigger()
    post("/reset_config")
    s = get_state()
    assert s["substitutionLog"] == []
    assert s["substitution"]["visible"] is False
    assert s["substitution"]["id"] == 0


def test_substitution_set_completion_keeps_log(clean_state):
    trigger()
    post_update({"homeScore": 25, "awayScore": 20})
    s = get_state()
    assert s["currentSet"] == 2
    assert len(s["substitutionLog"]) == 1 and s["substitutionLog"][0]["set"] == 1
    trigger(inName="Set two")
    assert get_state()["substitutionLog"][1]["set"] == 2


def test_substitution_in_match_export(clean_state):
    trigger()
    data = requests.get(f"{URL}/export_match_json").json()
    assert len(data["substitutions"]) == 1
    assert data["substitutions"][0]["inName"] == "De Luca"


def test_substitution_overlay_page_served(clean_state):
    r = requests.get(f"{URL}/substitution")
    assert r.status_code == 200
    assert "SUBSTITUTION" in r.text


def test_substitution_shortcut_default_present_even_for_old_configs(clean_state):
    # clean_state imports a baseline written before this shortcut existed
    s = get_state()
    assert s["keyboardShortcuts"]["overlay_substitution"] == "ctrl+5"
    assert s["keyboardShortcuts"]["home_point_plus"] == "1"


def test_import_keeps_unbound_shortcuts_and_adds_new_default(clean_state):
    cfg = {"homeName": "X", "awayName": "Y",
           "keyboardShortcuts": {"timer_toggle": "q", "overlay_sets": ""}}
    r = requests.post(f"{URL}/import_config",
                      files={"configFile": ("c.json", json.dumps(cfg).encode(), "application/json")})
    assert r.status_code == 200
    ks = get_state()["keyboardShortcuts"]
    assert ks["timer_toggle"] == "q"
    assert ks["overlay_sets"] == ""            # deliberately unbound stays unbound
    assert ks["overlay_substitution"] == "ctrl+5"


def test_import_never_comes_back_on_air(clean_state):
    cfg = {"homeName": "X", "awayName": "Y",
           "substitution": {"id": 4, "visible": True, "team": "away", "type": "permanent",
                            "outName": "A", "inName": "B", "slot": 2},
           "substitutionLog": [{"id": 4, "team": "away", "type": "permanent",
                                "outName": "A", "inName": "B"}, "junk"]}
    r = requests.post(f"{URL}/import_config",
                      files={"configFile": ("c.json", json.dumps(cfg).encode(), "application/json")})
    assert r.status_code == 200
    s = get_state()
    assert s["substitution"]["visible"] is False
    assert s["substitution"]["inName"] == "B"          # the event itself is kept
    assert s["substitution"]["duration"] == 8           # missing keys get defaults
    assert len(s["substitutionLog"]) == 1               # non-dict junk dropped
    # ...and the next substitution continues the numbering
    assert trigger().json()["id"] == 5


def test_substitution_does_not_change_overlay_visibility_flags(clean_state):
    trigger()
    assert get_state()["overlayVisibility"] == {
        "scorebug_sets": False, "timer": False, "timeouts": False, "score_history": False,
    }
