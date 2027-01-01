"""TCP bridge: newline-delimited JSON -> CharMorph.agent_api.

Two modes:
  * serve(...)        — blocking loop for headless Blender (`blender -b --python
                        tools/charmorph_bridge_headless.py`); calls come on the main thread.
  * start_bridge(...) — background thread + bpy.app.timers queue for the GUI session;
                        dispatch runs on the main thread between events.

Request:  {"id": 1, "token": "...", "tool": "set_controls", "args": {...}}
Response: {"id": 1, "ok": true, "result": {...}}  or  {"id": 1, "ok": false, "error": "..."}
"""

import json
import queue
import socket
import threading
import traceback

import bpy  # pylint: disable=import-error

DEFAULT_PORT = 9765

_gui = {"sock": None, "thread": None, "timer": None, "queue": None, "token": None,
        "running": False}


def dispatch(req):
    """Run one request on the calling (main) thread. Never raises."""
    from . import agent_api as A

    rid = req.get("id")
    if not isinstance(req, dict):
        return {"id": rid, "ok": False, "error": "request must be a JSON object"}
    tool = req.get("tool")
    fn = getattr(A, tool, None) if isinstance(tool, str) and not tool.startswith("_") else None
    if fn is None or not callable(fn):
        return {"id": rid, "ok": False, "error": "unknown tool %r" % (tool,)}
    args = req.get("args") or {}
    if not isinstance(args, dict):
        return {"id": rid, "ok": False, "error": "args must be an object"}
    try:
        return {"id": rid, "ok": True, "result": fn(**args)}
    except A.AgentError as e:
        return {"id": rid, "ok": False, "error": str(e)}
    except TypeError as e:
        return {"id": rid, "ok": False, "error": "bad arguments for %s: %s" % (tool, e)}
    except Exception as e:  # noqa: BLE001
        return {"id": rid, "ok": False, "error": "%s: %s" % (type(e).__name__, e),
                "trace": traceback.format_exc(limit=6)}


def _read_lines(conn):
    f = conn.makefile("rb")
    try:
        for line in f:
            if not line.strip():
                continue
            yield line
    finally:
        try:
            f.close()
        except Exception:  # noqa: BLE001
            pass


# --------------------------------------------------------------------- headless (blocking)

def serve(host="127.0.0.1", port=DEFAULT_PORT, token=None, ready_path=None, once=False):
    """Blocking server for `blender -b`. Each connection is handled in turn."""
    if token is None:
        token = ""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen(4)
    info = {"host": host, "port": srv.getsockname()[1], "token": token}
    if ready_path:
        with open(ready_path, "w") as f:
            json.dump(info, f)
    print("BRIDGE READY port=%d" % info["port"], flush=True)

    try:
        while True:
            conn, _addr = srv.accept()
            conn.settimeout(None)
            with conn:
                for raw in _read_lines(conn):
                    try:
                        req = json.loads(raw.decode("utf-8"))
                    except Exception as e:  # noqa: BLE001
                        resp = {"id": None, "ok": False, "error": "bad json: %s" % e}
                    else:
                        if token and req.get("token") != token:
                            resp = {"id": req.get("id"), "ok": False, "error": "bad token"}
                        elif req.get("tool") == "ping":
                            resp = {"id": req.get("id"), "ok": True,
                                    "result": {"pong": True, "mode": "headless"}}
                        else:
                            resp = dispatch(req)
                    conn.sendall((json.dumps(resp, default=str) + "\n").encode("utf-8"))
                    if once:
                        return
    finally:
        srv.close()


# --------------------------------------------------------------------- GUI (thread + timer)

def _tick():
    q = _gui.get("queue")
    if q is None or not _gui.get("running"):
        return None
    try:
        while True:
            req, box = q.get_nowait()
            box["resp"] = dispatch(req)
            box["ev"].set()
    except queue.Empty:
        pass
    return 0.05


def start_bridge(port=DEFAULT_PORT, token=None, host="127.0.0.1"):
    """Start the threaded bridge for a GUI Blender session. Returns info dict."""
    if _gui.get("running"):
        return {"running": True, "port": _gui["port"]}

    if token is None:
        token = ""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.listen(4)
    _gui.update({"sock": sock, "queue": queue.Queue(), "token": token,
                 "running": True, "port": sock.getsockname()[1]})

    def _client(conn):
        with conn:
            for raw in _read_lines(conn):
                try:
                    req = json.loads(raw.decode("utf-8"))
                except Exception as e:  # noqa: BLE001
                    resp = {"id": None, "ok": False, "error": "bad json: %s" % e}
                else:
                    if token and req.get("token") != token:
                        resp = {"id": req.get("id"), "ok": False, "error": "bad token"}
                    elif req.get("tool") == "ping":
                        resp = {"id": req.get("id"), "ok": True,
                                "result": {"pong": True, "mode": "gui"}}
                    else:
                        box = {"ev": threading.Event(), "resp": None}
                        _gui["queue"].put((req, box))
                        if not box["ev"].wait(600):
                            resp = {"id": req.get("id"), "ok": False, "error": "timeout"}
                        else:
                            resp = box["resp"]
                conn.sendall((json.dumps(resp, default=str) + "\n").encode("utf-8"))

    def _accept_loop():
        srv = _gui["sock"]
        while _gui.get("running"):
            try:
                conn, _addr = srv.accept()
            except OSError:
                break
            threading.Thread(target=_client, args=(conn,), daemon=True).start()

    _gui["thread"] = threading.Thread(target=_accept_loop, daemon=True)
    _gui["thread"].start()
    _gui["timer"] = bpy.app.timers.register(_tick, persistent=True, first_interval=0.05)
    print("BRIDGE READY port=%d mode=gui" % _gui["port"], flush=True)
    return {"running": True, "port": _gui["port"], "host": host}


def stop_bridge():
    _gui["running"] = False
    if _gui.get("timer"):
        try:
            bpy.app.timers.unregister(_gui["timer"])
        except Exception:  # noqa: BLE001
            pass
    if _gui.get("sock"):
        try:
            _gui["sock"].close()
        except Exception:  # noqa: BLE001
            pass
    _gui.update({"sock": None, "thread": None, "timer": None, "queue": None, "running": False})
    return {"running": False}


def bridge_status():
    return {"running": bool(_gui.get("running")), "port": _gui.get("port")}
