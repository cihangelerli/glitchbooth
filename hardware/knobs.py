import logging

import state as shared_state
from ops.logging_setup import log_throttled
from state import hw_state_lock

logger = logging.getLogger("glitchbooth.hardware.knobs")

class ControlPacket:
    # Immutable data record representing a single, frozen control plane epoch.

    def __init__(self, frozen_knobs, frozen_button, frozen_mode):
        self.knobs = frozen_knobs
        self.button = frozen_button
        self.mode = frozen_mode


_serial_rx = bytearray()  # received bytes that do not yet form a complete line
_serial_synced = (
    False  # False until the first (possibly cut-off) line after a connect is dropped
)
_serial_bad_packets = 0


def reset_serial_input():
    # Called after every (re)connect: forget half-received data.
    global _serial_synced
    _serial_rx.clear()
    _serial_synced = False


def _parse_knob_packet(line):
    # A packet is seven integers: six knobs (0-1023) and the button (0 or 1).
    parts = line.split(",")
    if len(parts) != 7:
        return None
    try:
        values = [int(p) for p in parts]
    except ValueError:
        return None
    if any(not 0 <= v <= 1023 for v in values[:6]) or values[6] not in (0, 1):
        return None
    return tuple(values[:6]), values[6]


def update_knobs(ser):
    # Takes everything that has arrived without waiting for a line to finish, and uses the
    # newest valid packet, so the knobs never lag behind. A button press that arrived in an
    # older packet of the same batch is kept, so a short press is not lost.
    # Read errors propagate: the caller logs them and reconnects.
    global _serial_synced, _serial_bad_packets
    waiting = ser.in_waiting
    if waiting <= 0:
        return
    _serial_rx.extend(ser.read(waiting))
    *complete, rest = _serial_rx.split(b"\n")
    _serial_rx[:] = rest[-256:]  # a "line" this long is noise: keep only its tail
    if not _serial_synced:
        if not complete:
            return
        complete = complete[1:]  # the first line after a connect may be cut off
        _serial_synced = True

    newest = None
    pressed = False
    for raw in complete:
        line = raw.decode("utf-8", errors="ignore").strip()
        if not line:
            continue
        parsed = _parse_knob_packet(line)
        if parsed is None:
            _serial_bad_packets += 1
            log_throttled(
                logger,
                logging.WARNING,
                "serial-bad-packet",
                60.0,
                "[SERIAL] Rejected a damaged packet: %r (%d rejected since start)",
                line[:40],
                _serial_bad_packets,
            )
            continue
        newest = parsed
        pressed = pressed or parsed[1] == 0

    if newest is not None:
        with hw_state_lock:
            shared_state.GLOBAL_KNOBS = newest[0]
            shared_state.GLOBAL_BUTTON = 0 if pressed else newest[1]
