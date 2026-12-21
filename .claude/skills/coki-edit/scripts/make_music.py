#!/usr/bin/env python3
"""Tạo nhạc nền không bản quyền, nhịp nhanh, năng lượng (pop/EDM nhẹ) + hiệu ứng âm thanh.

Dùng:  python make_music.py OUT.wav SECONDS [--bpm 122] [--seed 7] [--mood bright|chill]
       python make_music.py --sfx OUT_DIR      (tạo whoosh.wav, pop.wav, ding.wav, ting.wav, water.wav)
"""
import argparse, os, wave
import numpy as np

SR = 44100


def _write(path, st):
    st = np.asarray(st, dtype=float)
    if st.ndim == 1:
        st = np.stack([st, st], 1)
    st = st / (np.max(np.abs(st)) + 1e-9) * 0.9
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def music(seconds, bpm=122, seed=7, mood="bright"):
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    beat = 60 / bpm

    def put(buf, start, sig):
        s0 = int(start * SR)
        if s0 >= len(buf):
            return
        e = min(len(buf), s0 + len(sig))
        buf[s0:e] += sig[:e - s0]

    def kick():
        t = np.arange(int(0.35 * SR)) / SR
        f = 50 + 110 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

    def clap():
        t = np.arange(int(0.22 * SR)) / SR
        nz = rng.standard_normal(len(t))
        nz = nz - np.convolve(nz, np.ones(6) / 6, "same")
        return nz * np.exp(-t * 22) * 0.6

    def hat(open_=False):
        t = np.arange(int((0.18 if open_ else 0.05) * SR)) / SR
        nz = np.diff(np.concatenate([[0], rng.standard_normal(len(t))]))
        return nz * np.exp(-t * (18 if open_ else 70)) * 0.22

    def tone(m, length, dec, kind="saw", amp=1.0):
        t = np.arange(int(length * SR)) / SR
        f = hz(m)
        if kind == "saw":
            sig = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 7))
        elif kind == "sq":
            sig = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5))
        else:
            sig = np.sin(2 * np.pi * f * t)
        return amp * sig * np.minimum(1, t / 0.005) * np.exp(-t * dec)

    progs = {
        "bright": [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]],  # C G Am F
        "chill": [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]],   # Am F C G
        "tet": [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]],     # C Am F G + giai điệu ngũ cung
    }
    prog = progs.get(mood, progs["bright"])
    drums, bass, keys, lead = (np.zeros(n) for _ in range(4))
    K, C, H, HO = kick(), clap(), hat(), hat(True)
    for bi in range(int(seconds / (4 * beat)) + 1):
        b0 = bi * 4 * beat
        ch = prog[bi % 4]
        for q in range(4):
            tq = b0 + q * beat
            if bi > 0 or q >= 2:
                put(drums, tq, K)
            if q in (1, 3):
                put(drums, tq, C)
            put(drums, tq + beat / 2, HO if q == 3 else H)
            for s16 in (0.25, 0.75):
                put(drums, tq + s16 * beat, H * 0.6)
        for e in range(8):
            put(bass, b0 + e * beat / 2, tone(ch[0] - 24 + (12 if e % 2 else 0), beat / 2 * 0.95, 6, "sq", 0.55))
        for st in (0, 1.5, 2.5, 3.5):
            for m in ch:
                put(keys, b0 + st * beat, tone(m, 0.35, 9, "saw", 0.13))
        if bi >= 1 and mood == "tet":
            # nhạc Tết hiện đại: câu nhạc ngũ cung (C D E G A) kiểu tiếng đàn tranh, đổi câu mỗi 2 ô nhịp
            penta = [72, 74, 76, 79, 81, 84]
            phrases = [[5, 4, 3, 4, 2, 3, 1, 2], [3, 2, 1, 2, 0, 1, 0, 2], [2, 3, 4, 5, 4, 3, 2, 3], [4, 3, 2, 0, 1, 2, 0, 0]]
            ph = phrases[bi % 4]
            for k, idx in enumerate(ph):
                m = penta[idx]
                note = tone(m, 0.5, 7, "tri", 0.16)
                note[:int(0.25 * SR)] += tone(m + 12, 0.25, 14, "tri", 0.05)  # tiếng gảy sáng
                put(lead, b0 + k * beat / 2, note)
                if k % 2 == 0:
                    put(lead, b0 + k * beat / 2 + beat / 4, tone(m, 0.12, 22, "tri", 0.05))  # tiếng láy
        elif bi >= 1:
            arp = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0] + 12, ch[2]]
            for k in range(16):
                put(lead, b0 + k * beat / 4, tone(arp[k % 8] + 12, 0.18, 16, "tri", 0.10))
    mix = drums * 0.9 + bass + keys + lead
    fo = int(1.2 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix * 1.2)
    wide = keys + lead
    return np.stack([mix + 0.15 * np.roll(wide, int(0.011 * SR)), mix + 0.15 * np.roll(wide, int(0.017 * SR))], 1)


def sfx(out_dir):
    rng = np.random.default_rng(3)
    os.makedirs(out_dir, exist_ok=True)
    # whoosh: noise through a rising/falling band
    L = int(0.6 * SR); t = np.arange(L) / SR
    nz = rng.standard_normal(L)
    env = np.sin(np.pi * t / t[-1]) ** 2
    sweep = np.zeros(L)
    for f in np.linspace(300, 4000, 12):
        ph = 2 * np.pi * f * (0.6 + 0.8 * t / t[-1]) * t
        sweep += np.sin(ph + rng.uniform(0, 6))
    w = (np.convolve(nz, np.ones(8) / 8, "same") * 0.7 + 0.05 * sweep) * env
    _write(f"{out_dir}/whoosh.wav", w)
    # pop
    L = int(0.12 * SR); t = np.arange(L) / SR
    f = 900 * np.exp(-t * 25) + 300
    _write(f"{out_dir}/pop.wav", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35))
    # ding
    L = int(0.9 * SR); t = np.arange(L) / SR
    d = sum(np.sin(2 * np.pi * hz(88) * k * t) / k ** 1.5 for k in (1, 2, 3)) * np.exp(-t * 5)
    _write(f"{out_dir}/ding.wav", d)
    # ting: tiếng chuông ngắn, cao (cảnh báo / nảy thông số)
    L = int(0.45 * SR); t = np.arange(L) / SR
    tg = (np.sin(2 * np.pi * 2093 * t) + 0.5 * np.sin(2 * np.pi * 3136 * t) + 0.25 * np.sin(2 * np.pi * 4186 * t)) * np.exp(-t * 9)
    _write(f"{out_dir}/ting.wav", tg * np.minimum(1, t / 0.002))
    # water: tiếng nước trôi mượt (tiếng róc rách + bọt nước)
    L = int(1.4 * SR); t = np.arange(L) / SR
    nz = rng.standard_normal(L)
    flow = np.convolve(nz, np.ones(40) / 40, "same") * 3.0
    env = np.abs(np.sin(np.pi * t / t[-1])) ** 1.5
    bub = np.zeros(L)
    for _ in range(18):
        t0 = rng.uniform(0, 1.25); f0 = rng.uniform(500, 1400); n0 = int(t0 * SR); tb = np.arange(int(0.08 * SR)) / SR
        b = np.sin(2 * np.pi * (f0 + 3000 * tb) * tb) * np.exp(-tb * 60)
        bub[n0:n0 + len(b)] += b[:max(0, L - n0)] * 0.35
    _write(f"{out_dir}/water.wav", (flow + bub) * env)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("seconds", nargs="?", type=float)
    ap.add_argument("--bpm", type=float, default=122)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--mood", default="bright")
    ap.add_argument("--sfx", action="store_true")
    a = ap.parse_args()
    if a.sfx:
        sfx(a.out)
    else:
        _write(a.out, music(a.seconds, a.bpm, a.seed, a.mood))
