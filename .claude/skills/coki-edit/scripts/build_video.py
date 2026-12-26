#!/usr/bin/env python3
"""COKI EDIT – dựng video dọc 9:16 hoàn chỉnh từ một file kế hoạch JSON.

Dùng:  python build_video.py plan.json

plan.json (xem references/plan-example.json):
{
  "sources_dir": "/đường/dẫn/source",        # chứa clip gốc
  "work_dir": "/đường/dẫn/work",             # file tạm
  "output": "/đường/dẫn/COKI_ten_video.mp4",
  "voice": {"name": "vi-VN-HoaiMyNeural", "rate": "+25%", "gap": 0.3},   # hoặc {"files": [...]} hoặc null
  "music": {"mode": "auto", "bpm": 122, "mood": "bright", "volume": 0.75},  # mode: auto | file | none ; "file": path
  "titles": true,               # bật chữ tiêu đề (hỏi người dùng trước)
  "grade": false,               # false = giữ nguyên màu gốc của source (mặc định, người dùng yêu cầu)
  "captions": true,             # phụ đề chạy theo lời đọc
  "hook_flash": true,           # chớp trắng + whoosh ở 0,4s đầu
  "cta": {"text": "GHÉ COKI TRẢI NGHIỆM NGAY", "color": "4c9efd"},       # nút CTA ở đoạn cuối, hoặc null
  "outro": "default",           # "default" = assets/outro_coki_2026.mp4 ; đường dẫn khác ; hoặc null
  "logo": {"file": "default", "width_ratio": 0.2, "y": 150, "opacity": 1.0},  # logo ở mép trên (tâm Y=150) suốt phần nội dung, null = tắt
  "end_card": null,             # thẻ chữ thay outro (chỉ dùng khi không có outro)
  "brand": {"blue": "4c9efd", "pink": "fa25b2", "navy": "01287b"},       # màu thương hiệu COKI
  # Trong title/subtitle/caption: bọc từ khóa bằng *dấu sao* để tô màu hồng nhấn.
  "segments": [
    {"say": "lời đọc (số viết bằng chữ)",
     "caption": "phụ đề hiển thị (số viết bằng chữ số); bỏ trống = dùng say",
     "title": "CHỮ LỚN", "subtitle": "dòng phụ nhỏ", "title_style": "plain|product|caps",   # caps = in hoa trắng viền đen; xuống dòng bằng \n; dòng mở đầu bằng ^ = xanh viền trắng; với plain: dòng mở đầu bằng ~ = trắng viền đen nhỏ hơn
     "min_seconds": 0,         # dùng khi không có lời đọc
     "reveal": false,          # true = các ý hiện dồn lần lượt; "replace" = giữ tiêu đề, mỗi ý mới thay ý cũ
     "reveal_at": [0, 4, 7],   # (tuỳ chọn) ý thứ k hiện khi giọng đọc tới cụm phụ đề số reveal_at[k] (đếm từ 0, chia bằng "|")
     "sfx": [{"name": "whoosh", "at": 0.0, "gain": 0.6}],   # hiệu ứng âm thanh thêm trong đoạn
     "clips": [{"file": "IMG_1.MOV", "start": 0.0, "share": 0.5, "zoom": true}]}
  ]
}
"""
import json, os, re, shutil, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 25


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def hdr_filter(path):
    """Clip HDR (iPhone HLG / PQ) -> SDR BT.709 đúng màu, tránh hình bị nhạt. SDR thì giữ nguyên."""
    try:
        trc = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=color_transfer", "-of", "default=nw=1:nk=1", path], text=True).split()[0].strip(", ")
    except Exception:
        return ""
    if trc == "arib-std-b67":
        # HLG (iPhone, kể cả Dolby Vision 8.4): giữ độ sáng gốc, chỉ đổi dải màu BT.2020 -> BT.709,
        # thêm chút tương phản để giống màu xem trên điện thoại (người dùng chọn "bản I").
        return ("colorspace=all=bt709:iprimaries=bt2020:ispace=bt2020ncl:itrc=bt709:irange=tv:range=tv:fast=0:format=yuv420p,"
                "eq=contrast=1.06:gamma=0.97,")
    if trc == "smpte2084":  # HDR10/PQ: cần tone-map
        return ("zscale=tin=smpte2084:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,"
                "zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
    return ""


def pick_font(cands):
    try:
        fams = subprocess.check_output(["fc-list", ":", "family"], text=True)
    except Exception:
        return cands[-1]
    for c in cands:
        if c.lower() in fams.lower():
            return c
    return cands[-1]


def ts(x):
    x = max(0.0, x)
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass_color(hexrgb, alpha="00"):
    r, g, b = hexrgb[0:2], hexrgb[2:4], hexrgb[4:6]
    return f"&H{alpha}{b}{g}{r}"


def tts(seg_texts, vcfg, W):
    """Return list of wav paths (silence-trimmed)."""
    out = []
    if vcfg.get("files"):
        for i, f in enumerate(vcfg["files"]):
            p = f"{W}/t{i}.wav"
            run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ar", "44100", "-ac", "1", p])
            out.append(p)
        return out
    exe = shutil.which("edge-tts")
    if not exe:
        run([sys.executable, "-m", "pip", "install", "-q", "edge-tts"])
        exe = shutil.which("edge-tts") or "edge-tts"
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    for i, text in enumerate(seg_texts):
        if not text:
            out.append(None); continue
        text = re.sub(r"\bCOKI\b", "Cô Ki", text, flags=re.I)  # đọc "COKI" thành "Cô Ki"
        mp3 = f"{W}/s{i}.mp3"
        cmd = [exe, "--voice", vcfg.get("name", "vi-VN-HoaiMyNeural"), f"--rate={vcfg.get('rate', '+25%')}",
               "--text", text, "--write-media", mp3]
        if proxy:
            cmd[1:1] = ["--proxy", proxy]
        for attempt in range(4):  # dịch vụ giọng đọc đôi khi lỗi mạng tạm thời: thử lại
            try:
                run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); break
            except subprocess.CalledProcessError:
                if attempt == 3:
                    raise
                import time; time.sleep(3 * (attempt + 1))
        p = f"{W}/t{i}.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af",
             "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
             "silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", "44100", "-ac", "1", p])
        out.append(p)
    return out


def split_caption(text):
    if "|" in text:  # người viết tự chia cụm phụ đề theo nhịp đọc
        return [c.strip().rstrip(",:;") for c in text.split("|") if c.strip()]
    parts = [p.strip() for p in re.split(r"(?<=[,:;.!?])\s+|\.\.\.\s*|\s+[–-]\s+", text) if p.strip()]
    merged = []
    for p in parts:
        if merged and (len(merged[-1]) < 14 or len(p) < 8):
            merged[-1] += " " + p
        else:
            merged.append(p)
    final = []
    for p in merged:  # keep chunks short (≈ 2 lines)
        words = p.split()
        while len(words) > 11:
            final.append(" ".join(words[:7])); words = words[7:]
        final.append(" ".join(words))
    return [f.rstrip(",:;") for f in final]


def main(plan_path):
    P = json.load(open(plan_path, encoding="utf-8"))
    SRC, W, OUT = P["sources_dir"], P["work_dir"], P["output"]
    os.makedirs(W, exist_ok=True); os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    segs = P["segments"]
    vcfg = P.get("voice") or {}
    gap = vcfg.get("gap", 0.3) if vcfg else 0.0
    brand = {"blue": "4c9efd", "pink": "fa25b2", "navy": "01287b"}
    brand.update(P.get("brand") or {})
    accent = P.get("accent", brand["blue"])
    ASSETS = os.path.join(os.path.dirname(HERE), "assets")
    outro = P.get("outro", "default")
    if outro == "default":
        outro = os.path.join(ASSETS, "outro_coki_2026.mp4")
    if outro and not os.path.exists(outro):
        print("Không thấy outro:", outro); outro = None

    def hl(t, base):
        """*từ khóa* -> tô hồng, rồi trả về màu gốc."""
        return re.sub(r"\*(.+?)\*", lambda m: "{\\c" + ass_color(brand["pink"]) + "&}" + m.group(1) + "{\\c" + base + "&}", t)

    # 1) voice
    voices = tts([s.get("say", "") for s in segs], vcfg, W) if vcfg else [None] * len(segs)
    vd = [dur(v) if v else 0.0 for v in voices]
    end_card = None if outro else P.get("end_card")
    ec = float(end_card.get("seconds", 0.9)) if end_card else 0.0
    if outro:
        ec = dur(outro)
    segdur = [max(d + gap, s.get("min_seconds", 0) or 0, 1.2) for d, s in zip(vd, segs)]
    segdur[-1] += 0.6  # let CTA breathe
    starts = np.concatenate([[0], np.cumsum(segdur)])
    body = float(starts[-1])
    total = body + ec

    # 2) video pieces
    pieces = []
    for si, s in enumerate(segs):
        clips = s["clips"]
        shares = np.array([c.get("share", 1.0) for c in clips], float); shares /= shares.sum()
        for ci, (c, sh) in enumerate(zip(clips, shares)):
            d = segdur[si] * sh
            zoom = c.get("zoom", True)
            z = (f"scale=w='trunc(1080*(1+0.07*t/{d:.3f})/2)*2':h='trunc(1920*(1+0.07*t/{d:.3f})/2)*2':eval=frame,"
                 f"crop=1080:1920" if zoom else "null")
            vf = hdr_filter(f"{SRC}/{c['file']}") + f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{z},fps={FPS},setsar=1"
            vf += ",setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"  # nhãn màu chuẩn SDR
            if P.get("grade", False):  # mặc định giữ nguyên màu gốc của source
                vf += ",eq=saturation=1.08:contrast=1.04:brightness=0.015"
            if si == 0 and ci == 0 and P.get("hook_flash", True):
                vf += ",fade=t=in:st=0:d=0.35:color=white"
            p = f"{W}/p{si}_{ci}.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(c.get("start", 0)), "-i", f"{SRC}/{c['file']}", "-t", f"{d:.3f}",
                 "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", p])
            pieces.append(p)
    font_b = pick_font(["Inter ExtraBold", "Montserrat ExtraBold", "DejaVu Sans"])
    font_m = pick_font(["Inter SemiBold", "Montserrat SemiBold", "DejaVu Sans"])
    if end_card:
        p = f"{W}/endcard.mp4"
        txt = end_card.get("text", "KÍNH MẮT COKI").replace(":", "\\:").replace("'", "")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=white:s=1080x1920:r={FPS}:d={ec}",
             "-vf", f"drawtext=font='{font_b}':text='{txt}':fontcolor=0x{accent}:fontsize=88:x=(w-tw)/2:y=(h-th)/2,"
                    f"fade=t=in:st=0:d=0.2:color=white",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", p])
        pieces.append(p)
    if outro:
        p = f"{W}/outro.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-i", outro, "-an", "-vf",
             f"scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:white,fps={FPS},setsar=1",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", p])
        pieces.append(p)
    with open(f"{W}/list.txt", "w") as f:
        f.writelines(f"file '{p}'\n" for p in pieces)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy", f"{W}/video.mp4"])

    # 3) audio beds
    inputs, flt, labels = [], [], []
    for i, v in enumerate(voices):
        if not v:
            continue
        k = len(inputs) // 2
        inputs += ["-i", v]; ms = int(starts[i] * 1000)
        flt.append(f"[{k}:a]adelay={ms}|{ms}[a{k}]"); labels.append(f"[a{k}]")
    voice_wav = None
    if labels:
        voice_wav = f"{W}/voice.wav"
        flt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{total:.3f}[v]")
        run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", "[v]", "-ar", "44100", "-ac", "2", voice_wav])
    mcfg = P.get("music") or {"mode": "none"}
    music_wav = None
    if mcfg.get("mode") == "auto":
        music_wav = f"{W}/music.wav"
        run([sys.executable, f"{HERE}/make_music.py", music_wav, f"{total:.2f}", "--bpm", str(mcfg.get("bpm", 122)),
             "--mood", mcfg.get("mood", "bright"), "--seed", str(mcfg.get("seed", 7))])
    elif mcfg.get("mode") == "file":
        music_wav = f"{W}/music.wav"
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", mcfg["file"], "-t", f"{total:.3f}",
             "-af", f"afade=t=out:st={max(0, total-1.2):.2f}:d=1.2", "-ar", "44100", "-ac", "2", music_wav])
    run([sys.executable, f"{HERE}/make_music.py", f"{W}/sfx", "--sfx"])

    # 4) subtitles (ASS) – mỗi dòng chữ là một event riêng có toạ độ, để giãn dòng đều, không đè nhau
    def vis(t):
        return len(t.replace("*", ""))

    def wrap(t, maxc):
        """Chia 1–2 (tối đa 3) dòng cân đối, không để 1 chữ lẻ loi."""
        if "\n" in t:
            return [x.strip() for x in t.split("\n") if x.strip()]
        words = t.split()
        if vis(t) <= maxc or len(words) < 2:
            return [t]
        nlines = 2 if vis(t) <= maxc * 2 else 3
        target = vis(t) / nlines
        lines, cur = [], []
        for w in words:
            if cur and vis(" ".join(cur + [w])) > target + 3 and len(lines) < nlines - 1:
                lines.append(" ".join(cur)); cur = [w]
            else:
                cur.append(w)
        lines.append(" ".join(cur))
        fixed, carry = [], False  # giữ cặp *...* trong cùng một dòng
        for ln in lines:
            if carry:
                ln = "*" + ln
            carry = ln.count("*") % 2 == 1
            fixed.append(ln + ("*" if carry else ""))
        return fixed

    def block(start, end, rows, anchor_y, bottom=False, layer=1, anim=True):
        """rows: [(text, style, fontsize, base_colour)] -> events, line gap = 1.32 × cỡ chữ."""
        hs = [fs * 1.32 for _, _, fs, _ in rows]
        y = anchor_y - sum(hs[1:]) if bottom else anchor_y
        out = []
        for (text, style, fs, base), h in zip(rows, hs):
            an = 2 if bottom else 8
            fx = "\\fad(120,100)\\t(0,180,\\fscx108\\fscy108)\\t(180,320,\\fscx100\\fscy100)" if anim else ""
            out.append(f"Dialogue: {layer},{ts(start)},{ts(end)},{style},,0,0,0,,{{\\an{an}\\pos(540,{int(y)}){fx}}}{hl(text, base)}")
            y += h
        return out

    BLUE = ass_color(brand["blue"]); WHITE = "&H00FFFFFF"
    TITLE_Y, CAP_Y = int(P.get("title_y", 330)), int(P.get("caption_y", 1360))
    ev = []
    sfx_events = []  # (time, file, gain)
    prev_end = 0.0
    for i, s in enumerate(segs):
        a, b = starts[i], starts[i + 1]
        if P.get("titles") and s.get("title"):
            prod = s.get("title_style") == "product"
            caps = s.get("title_style") == "caps"  # chữ in hoa trắng viền đen, nhỏ hơn chữ lớn
            fs, maxc = (92, 16) if prod else ((58, 24) if caps else (78, 19))
            if not caps and "\n" not in s["title"] and vis(s["title"]) > 2 * maxc:  # tiêu đề dài: thu nhỏ chữ để gọn trong 2 dòng
                k = max(0.72, 2 * maxc / vis(s["title"])); fs = int(fs * k); maxc = vis(s["title"]) // 2 + 2
            tag = "{\\fs%d}" % fs
            if caps:
                rows = [((ln[1:].upper(), "CapsBlue", 58, BLUE) if ln.startswith("^") else (ln.upper(), "Caps", 58, WHITE))
                        for ln in wrap(s["title"], maxc)]  # dòng bắt đầu bằng ^ = chữ xanh viền trắng
            else:
                small = int(fs * 0.8)  # dòng mở đầu bằng ~ = chữ trắng viền đen, nhỏ hơn, để làm nổi dòng chữ xanh
                rows = [(("{\\fs%d}" % small) + ln[1:], "Caps", small, WHITE) if ln.startswith("~")
                        else (tag + ln, "Product" if prod else "Title", fs, BLUE) for ln in wrap(s["title"], maxc)]
            if s.get("subtitle"):
                rows += [(ln, "Sub", 46, BLUE) for ln in wrap(s["subtitle"], 30)]
            if s.get("reveal"):  # các ý hiện lần lượt theo lời đọc; dòng ngắt đôi của cùng một ý hiện cùng lúc
                def core(t):
                    return re.sub(r"^\{[^}]*\}", "", t).lstrip("^")
                has_bullets = any(core(r[0]).startswith("•") for r in rows)
                groups = []
                for k, r in enumerate(rows):
                    c = core(r[0])
                    cont = c.startswith("+") or (has_bullets and k > 0 and not c.startswith("•")
                                                 and core(groups[-1][0][0]).startswith("•"))
                    if c.startswith("+"):
                        r = (r[0].replace("+", "", 1), r[1], r[2], r[3])
                    if cont and groups:
                        groups[-1].append(r)
                    else:
                        groups.append([r])
                n = len(groups)
                span = max(0.5, (vd[i] or (b - a)) * 0.85)
                # mốc hiện chữ: theo cụm phụ đề (reveal_at = số thứ tự cụm "|" mà giọng đọc nhắc tới ý đó), không thì chia đều
                chs = split_caption(s.get("caption") or s.get("say", ""))
                lens = [vis(c) for c in chs]; tot_ = max(1, sum(lens))
                ch_t = [a + (vd[i] or (b - a)) * sum(lens[:j]) / tot_ for j in range(len(chs))]
                ra = s.get("reveal_at")
                times = [ch_t[min(ra[k], len(ch_t) - 1)] if ra and k < len(ra) else a + 0.03 + span * k / n for k in range(n)]
                times[0] = max(times[0], a + 0.03)
                replace = s.get("reveal") == "replace"
                header = 1 if replace and not core(groups[0][0][0]).startswith("•") else 0
                y = TITLE_Y
                for k, g in enumerate(groups):
                    t0 = times[k]
                    t1 = (times[k + 1] if k + 1 < n else b) if (replace and k >= header) else b
                    if replace and k >= header:  # thay chỗ ý trước: luôn đặt ngay dưới tiêu đề
                        y = TITLE_Y + sum(r[2] * 1.32 for gg in groups[:header] for r in gg)
                    for row in g:
                        ev += block(t0, t1 - 0.03, [row], y)
                        y += row[2] * 1.32
                    sfx_events.append((t0, s.get("reveal_sfx", "ting"), 0.4))
            else:
                ev += block(a + 0.03, b - 0.03, rows, TITLE_Y)
                sfx_events.append((a + 0.03, "pop", 0.35))
        for fx in s.get("sfx", []):  # hiệu ứng âm thanh thêm: {"name": "ting|whoosh|pop|ding", "at": giây_trong_đoạn, "gain": 0.5}
            sfx_events.append((a + float(fx.get("at", 0)), fx["name"], float(fx.get("gain", 0.5))))
        if P.get("captions", True) and vd[i] > 0:
            chunks = split_caption(s.get("caption") or s.get("say", ""))
            tot = sum(vis(c) for c in chunks)
            cur = a
            for c in chunks:
                d = vd[i] * vis(c) / tot
                c0 = max(cur, prev_end)
                ev += block(c0, cur + d, [(ln, "Cap", 60, WHITE) for ln in wrap(c, 33)], CAP_Y, bottom=True, layer=0, anim=False)
                prev_end = cur + d; cur += d
    cta = P.get("cta")
    if cta:
        a = starts[-2] + 0.2
        ev.append(f"Dialogue: 2,{ts(a)},{ts(body)},CTA,,0,0,0,,{{\\an2\\pos(540,1150)\\fad(150,0)\\t(0,160,\\fscx112\\fscy112)\\t(160,300,\\fscx100\\fscy100)}}"
                  f"{cta['text']}  ➜")
        sfx_events += [(a, "pop", 0.5), (a + 0.35, "ding", 0.35)]
    if P.get("hook_flash", True):
        sfx_events.append((0.0, "whoosh", 0.8))
    cta_col = (cta or {}).get("color", brand["blue"])
    navy = ass_color(brand["navy"], "60")
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{font_b},78,{BLUE},&H00FFFFFF,&H00FFFFFF,{navy},1,0,0,0,100,100,0,0,1,6,3,8,40,40,0,1
Style: Product,{font_b},92,{BLUE},&H00FFFFFF,&H00FFFFFF,{navy},1,0,0,0,100,100,1,0,1,7,3,8,30,30,0,1
Style: CapsBlue,{font_b},58,{BLUE},&H00FFFFFF,&H00FFFFFF,{navy},1,0,0,0,100,100,0,0,1,5,2,8,40,40,0,1
Style: Caps,{font_b},58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,1,8,40,40,0,1
Style: Sub,{font_b},46,{BLUE},&H00FFFFFF,&H00FFFFFF,{navy},1,0,0,0,100,100,0,0,1,4,2,8,40,40,0,1
Style: Cap,{font_m},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,1,2,40,40,0,1
Style: CTA,{font_b},46,&H00FFFFFF,&H00FFFFFF,{ass_color(cta_col)},{ass_color(cta_col)},1,0,0,0,100,100,0,0,3,26,0,2,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
    open(f"{W}/subs.ass", "w", encoding="utf-8").write(ass)

    # 5) final mix + render
    ins = ["-i", f"{W}/video.mp4"]
    fc = [f"[0:v]ass={W}/subs.ass[vv]"]
    amix = []
    idx = 1
    if voice_wav:
        ins += ["-i", voice_wav]; fc.append(f"[{idx}:a]volume=1.6,asplit=2[vo][sc]"); amix.append("[vo]"); vidx = idx; idx += 1
    if music_wav:
        ins += ["-i", music_wav]
        vol = mcfg.get("volume", 0.75)
        if voice_wav:
            fc.append(f"[{idx}:a]volume={vol}[mu];[mu][sc]sidechaincompress=threshold=0.05:ratio=2.5:attack=30:release=300[md]")
        else:
            fc.append(f"[{idx}:a]volume={max(vol, 1.0)}[md]")
        amix.append("[md]"); idx += 1
    elif voice_wav:
        fc.append("[sc]anullsink")
    for k, (t0, name, g) in enumerate(sfx_events):
        ins += ["-i", f"{W}/sfx/{name}.wav"]; ms = int(t0 * 1000)
        fc.append(f"[{idx}:a]volume={g},adelay={ms}|{ms}[x{k}]"); amix.append(f"[x{k}]"); idx += 1
    if amix:
        fc.append("".join(amix) + f"amix=inputs={len(amix)}:normalize=0,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[aa]")
        amap = ["-map", "[aa]", "-c:a", "aac", "-b:a", "192k", "-ar", "44100"]
    else:
        amap = ["-an"]
    lg = P.get("logo", {"file": "default"})
    if lg:
        lf = lg.get("file", "default")
        lf = os.path.join(ASSETS, "logo_coki.png") if lf == "default" else lf
        if os.path.exists(lf):
            fc[0] = fc[0].replace("[vv]", "[vv0]")
            ins += ["-loop", "1", "-i", lf]
            lw = int(1080 * float(lg.get("width_ratio", 0.2))) // 2 * 2
            fc.insert(1, f"[{idx}:v]scale={lw}:-1,format=rgba,colorchannelmixer=aa={lg.get('opacity', 1.0)}[lg];"
                         f"[vv0][lg]overlay=x=(W-w)/2:y={int(lg.get('y', 150))}-h/2:enable='lt(t,{body:.3f})'[vv]")
            idx += 1
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[vv]", *amap,
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-t", f"{total:.3f}", OUT])
    print(json.dumps({"output": OUT, "seconds": round(total, 2), "segments": [round(x, 2) for x in segdur]}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
