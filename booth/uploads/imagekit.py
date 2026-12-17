"""The ImageKit upload call and how its answer is read.

Moved from server.py unchanged (S8).
"""

import logging
import os

from config.settings import IK_AUTH_STRING, IK_UPLOAD_URL, UPLOAD_VALIDATE_RESPONSE
from ops.logging_setup import log_throttled

logger = logging.getLogger("glitchbooth.booth.uploads.imagekit")


def interpret_upload_response(response, remote_filename):
    # ("ok", fileId) | ("retry", why) | ("auth", why) | ("rejected", why)
    code = response.status_code
    if code == 200:
        if not UPLOAD_VALIDATE_RESPONSE:
            return "ok", "(answer not checked)"
        try:
            data = response.json()
        except Exception:
            return (
                "retry",
                "HTTP 200 but the body is not JSON (captive portal or proxy?)",
            )
        if not isinstance(data, dict):
            return "retry", "HTTP 200 but the JSON is not an object"
        file_id = data.get("fileId")
        if not isinstance(file_id, str) or not file_id.strip():
            return "retry", "HTTP 200 but the answer has no fileId"
        path = data.get("filePath")
        if not isinstance(path, str) or not path.endswith("/" + remote_filename):
            return (
                "retry",
                f"HTTP 200 but filePath {path!r} does not end with /{remote_filename}",
            )
        return "ok", file_id
    if code in (401, 403):
        return "auth", f"HTTP {code}: ImageKit refused the key"
    if code in (408, 429) or code >= 500:
        return "retry", f"HTTP {code}"
    return "rejected", f"HTTP {code}"


def ik_upload(http, local_path, remote_filename, folder, timeout):
    # The one upload function (processed photo, clean photo, idle sync).
    # Returns (result, detail) with result "ok", "retry", "auth" or "rejected".
    try:
        with open(local_path, "rb") as f:
            files = {
                "file": (remote_filename, f, "image/jpeg"),
                "fileName": (None, remote_filename),
                "useUniqueFileName": (None, "false"),
                "folder": (None, folder),
            }
            headers = {"Authorization": f"Basic {IK_AUTH_STRING}"}
            response = http.post(
                IK_UPLOAD_URL, headers=headers, files=files, timeout=timeout
            )
    except Exception as exc:
        return "retry", f"{type(exc).__name__}: {exc}"
    result, detail = interpret_upload_response(response, remote_filename)
    if result == "retry" and response.status_code == 200:
        log_throttled(
            logger,
            logging.WARNING,
            "upload-bad-answer",
            300.0,
            "[UPLOAD] Unexpected answer from ImageKit (%s). Body starts: %r",
            detail,
            response.text[:200],
        )
    elif result == "ok" and UPLOAD_VALIDATE_RESPONSE:
        try:
            returned = response.json().get("filePath", "")
        except Exception:
            returned = ""
        if returned != f"{folder}/{remote_filename}":
            log_throttled(
                logger,
                logging.WARNING,
                "upload-path-differs",
                300.0,
                "[UPLOAD] ImageKit stored %r but %r was expected",
                returned,
                f"{folder}/{remote_filename}",
            )
    return result, detail


def jpeg_file_usable(path):
    # Exists, is not empty and starts with the JPEG marker (a file that was not fsynced may not
    # have survived a power cut intact).
    try:
        if os.path.getsize(path) <= 0:
            return False
        with open(path, "rb") as f:
            return f.read(2) == b"\xff\xd8"
    except OSError:
        return False
