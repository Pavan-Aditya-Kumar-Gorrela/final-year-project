import time
import numpy as np
from typing import Optional

# Per-IP session cache for computing real-time network features
_session_cache: dict = {}

FEATURE_NAMES = [
    "dur", "proto", "service", "ct_state_ttl",
    "spkts", "dpkts",
    "sbytes", "dbytes",
    "rate", "sttl", "dttl",
    "sload", "dload",
    "sinpkt", "dinpkt",
    "sjit", "djit",
    "swin", "dwin",
    "tcprtt", "synack", "ackdat",
    "smean", "dmean", "ct_srv_dst"
]

NUM_FEATURES = 25


class FeatureExtractor:
    """
    Extracts a 25-feature UNSW-NB15-compatible feature vector from live HTTP
    request data.  Order must match the training-time column order.
    """

    @staticmethod
    def extract(request_data: dict) -> list:
        """
        Parameters
        ----------
        request_data : dict
            Keys used:
              - ip_address  (str)
              - body_length (int)
              - path        (str)
              - method      (str)
              - scheme      (str, 'http' or 'https')
              - timestamp   (float, unix epoch — optional, defaults to now)

        Returns
        -------
        list of 25 floats matching FEATURE_NAMES order
        """
        ip: str = request_data.get("ip_address", "0.0.0.0")
        size: int = int(request_data.get("body_length", 0))
        path: str = request_data.get("path", "/")
        scheme: str = request_data.get("scheme", "https")
        now: float = request_data.get("timestamp", time.time())

        # --- Session tracking ---
        if ip not in _session_cache:
            _session_cache[ip] = {"start": now, "bytes": 0, "count": 0}

        sess = _session_cache[ip]
        sess["bytes"] += size
        sess["count"] += 1

        dur = max(now - sess["start"], 1e-6)
        rate = sess["count"] / dur

        # --- Derived features ---
        sbytes = size if size > 0 else 40
        dbytes = sbytes * 0.3

        smean = sess["bytes"] / sess["count"]
        dmean = dbytes

        sload = (sbytes * 8) / dur
        dload = (dbytes * 8) / dur

        proto = 1 if scheme == "http" else 2          # 1=http 2=https
        service = len(path)                            # proxy for destination port/service

        ct_srv_dst = sess["count"]
        ct_state_ttl = 1                               # TCP established approximation
        ct_dst_sport_ltm = sess["count"]               # (not used directly in vector below)

        sttl = 64
        dttl = 64

        spkts = 1
        dpkts = 1

        sinpkt = dur
        dinpkt = dur

        sjit = 0.0
        djit = 0.0

        swin = 255
        dwin = 255

        tcprtt = 10.0
        synack = 5.0
        ackdat = 5.0

        feature_vector = [
            dur, proto, service, ct_state_ttl,
            spkts, dpkts,
            sbytes, dbytes,
            rate, sttl, dttl,
            sload, dload,
            sinpkt, dinpkt,
            sjit, djit,
            swin, dwin,
            tcprtt, synack, ackdat,
            smean, dmean, ct_srv_dst
        ]

        return feature_vector
