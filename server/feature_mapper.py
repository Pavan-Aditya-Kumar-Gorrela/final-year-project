import time
import numpy as np

session_cache = {}

def build_feature_vector(request, body):

    ip = request.client.host
    now = time.time()
    size = len(body)

    if ip not in session_cache:
        session_cache[ip] = {"start": now, "bytes": 0, "count": 0}

    session_cache[ip]["bytes"] += size
    session_cache[ip]["count"] += 1

    dur = now - session_cache[ip]["start"]
    rate = session_cache[ip]["count"] / (dur + 1)

    # -------------------------
    # Existing Features
    # -------------------------
    sbytes = size
    dbytes = size * 0.3

    smean = session_cache[ip]["bytes"] / session_cache[ip]["count"]
    dmean = dbytes

    sload = sbytes / (dur + 1)
    dload = dbytes / (dur + 1)

    proto = 1 if request.url.scheme == "http" else 2
    service = len(request.url.path)

    ct_srv_dst = session_cache[ip]["count"]
    ct_state_ttl = 1
    ct_dst_sport_ltm = session_cache[ip]["count"]

    dttl = 64
    id_f = session_cache[ip]["count"]

    # -------------------------
    # 🔥 Reconstructed UNSW Features
    # (these were missing before)
    # -------------------------

    spkts = 1
    dpkts = 1

    sttl = 64

    sinpkt = dur
    dinpkt = dur

    sjit = 0
    djit = 0

    swin = 255
    dwin = 255

    tcprtt = 10
    synack = 5
    ackdat = 5

    # -------------------------
    # FINAL 25-Feature Vector
    # ORDER MUST MATCH TRAINING
    # -------------------------

    feature_vector = np.array([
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
    ])

    return feature_vector.reshape(1, 25)