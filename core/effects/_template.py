"""Minimal in-place effect example; this underscore-prefixed file is never loaded."""

import numpy as np

from state import MUTABLE_PROCESSING_BUFFER


def _acts_template(raw_knob):
    # Keep this threshold aligned with the early return in apply_template().
    return raw_knob > 0


def apply_template(raw_knob, current_time):
    if raw_knob <= 0:
        return
    # np.bitwise_not writes directly into the shared frame buffer.
    np.bitwise_not(MUTABLE_PROCESSING_BUFFER, out=MUTABLE_PROCESSING_BUFFER)
