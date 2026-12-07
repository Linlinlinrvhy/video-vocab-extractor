#!/usr/bin/env python3
"""Render verified CET-4 word lists into 7 printable long images (one per day).
Per-character font switching: CJK/fullwidth -> Noto Sans CJK, else DejaVu Sans (full IPA)."""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser('~/workspace/cet4-video')
OUT = os.path.join(BASE, 'images')
os.makedirs(OUT, exist_ok=True)

CJK_REG = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
CJK_BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
LAT_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
LAT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

W = 1080
MARGIN = 48
CONTENT_W = W - 2 * MARGIN
BG = (255, 255, 255)
INK = (26, 26, 26)
TITLE_INK = (17, 17, 17)
SEC_INK = (31, 78, 121)
GREY = (110, 110, 110)

TITLE_SIZE = 50
SEC_SIZE = 34
ENTRY_SIZE = 28
ENTRY_LH = 42          # line height within one entry
ENTRY_GAP = 12         # extra space after each entry
SEC_GAP_BEFORE = 34
SEC_GAP_AFTER = 16

_fonts = {}
def get_font(cjk, bold, size):
    key = (cjk, bold, size)
    if key not in _fonts:
        path = (CJK_BOLD if bold else CJK_REG) if cjk else (LAT_BOLD if bold else LAT_REG)
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]

def is_cjk(ch):
    o = ord(ch)
    return (0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or
            0xFF00 <= o <= 0xFF60 or 0x3000 <= o <= 0x303F or
            0x2018 <= o <= 0x201D or o in (0x2014, 0x2026, 0x00B7))

def char_w(draw, ch, bold, size):
    f = get_font(is_cjk(ch), bold, size)
    return draw.textlength(ch, font=f)

def wrap(draw, segments, max_w, size):
    """segments: list of (text, bold). Returns list of lines, each a list of (text, bold) runs."""
    # flatten to (ch, bold)
    chars = [(ch, b) for text, b in segments for ch in text]
    lines, cur, cur_w = [], [], 0.0
    for ch, b in chars:
        w = char_w(draw, ch, b, size)
        if cur and cur_w + w > max_w:
            lines.append(cur)
            cur, cur_w = [], 0.0
            if ch == ' ':
                continue
        cur.append((ch, b))
        cur_w += w
    if cur:
        lines.append(cur)
    # merge consecutive same-bold chars into runs
    out = []
    for line in lines:
        runs = []
        for ch, b in line:
            if runs and runs[-1][1] == b:
                runs[-1][0] += ch
            else:
                runs.append([ch, b])
        out.append([(t, b) for t, b in runs])
    return out

def draw_runs(draw, x, y, runs, size, color=INK):
    for text, bold in runs:
        f = None
        # draw char-by-char with per-char font, grouping same font
        buf, buf_key = '', None
        for ch in text:
            key = is_cjk(ch)
            if buf and key != buf_key:
                ff = get_font(buf_key, bold, size)
                draw.text((x, y), buf, font=ff, fill=color)
                x += draw.textlength(buf, font=ff)
                buf = ''
            buf_key = key
            buf += ch
        if buf:
            ff = get_font(buf_key, bold, size)
            draw.text((x, y), buf, font=ff, fill=color)
            x += draw.textlength(buf, font=ff)
    return x

def text_w(draw, segments, size):
    return sum(char_w(draw, ch, b, size) for text, b in segments for ch in text)

CN_NUM = ['一', '二', '三', '四', '五', '六', '七']
SEC_NUM = ['一', '二', '三']

def load_section(day, sec):
    name = f'Day{day}-第{SEC_NUM[sec]}节-词表.md'
    path = os.path.join(BASE, name) if (day, sec) == (1, 0) else os.path.join(BASE, 'verified', name)
    entries = []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.rstrip('\n')
            m = re.match(r'^(\d+)\.\s+(.*)$', line)
            if m:
                entries.append((int(m.group(1)), m.group(2)))
    return entries

def entry_segments(num, rest):
    """Bold the head word (text before the first ' /')."""
    m = re.match(r'^(.*?)\s+(/.*)$', rest)
    if m:
        head, tail = m.group(1), ' ' + m.group(2)
    else:
        head, tail = rest, ''
    return [(f'{num}. ', False), (head, True), (tail, False)]

def render_day(day):
    sections = [load_section(day, s) for s in range(3)]
    total = sum(len(s) for s in sections)
    title = f'四级核心1260词 · 第{CN_NUM[day-1]}天'
    subtitle = f'共 {total} 词 · 按视频出现顺序 · 无例句版'

    probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    # layout pass
    y = MARGIN
    y += 74                      # title
    y += 46                      # subtitle
    y += 26                      # gap after header
    layout = []                  # (kind, payload, height)
    for s, entries in enumerate(sections):
        y += SEC_GAP_BEFORE
        layout.append(('sec', f'第{SEC_NUM[s]}节（{len(entries)} 词）', SEC_SIZE + SEC_GAP_AFTER))
        y += SEC_SIZE + SEC_GAP_AFTER
        for num, rest in entries:
            segs = entry_segments(num, rest)
            lines = wrap(probe, segs, CONTENT_W, ENTRY_SIZE)
            h = len(lines) * ENTRY_LH + ENTRY_GAP
            layout.append(('entry', lines, h))
            y += h
    height = int(y + MARGIN - ENTRY_GAP)

    img = Image.new('RGB', (W, height), BG)
    draw = ImageDraw.Draw(img)
    y = MARGIN
    # title centered
    tw = text_w(draw, [(title, True)], TITLE_SIZE)
    draw_runs(draw, (W - tw) / 2, y, [(title, True)], TITLE_SIZE, TITLE_INK)
    y += 74
    sw = text_w(draw, [(subtitle, False)], 26)
    draw_runs(draw, (W - sw) / 2, y, [(subtitle, False)], 26, GREY)
    y += 46 + 26
    for kind, payload, h in layout:
        if kind == 'sec':
            y += SEC_GAP_BEFORE
            draw_runs(draw, MARGIN, y, [(payload, True)], SEC_SIZE, SEC_INK)
            y += SEC_SIZE + SEC_GAP_AFTER
        else:
            for line in payload:
                draw_runs(draw, MARGIN, y, line, ENTRY_SIZE, INK)
                y += ENTRY_LH
            y += ENTRY_GAP
    out_path = os.path.join(OUT, f'Day{day}.png')
    img.save(out_path)
    return out_path, total, height

if __name__ == '__main__':
    for d in range(1, 8):
        p, n, h = render_day(d)
        print(f'{p}  words={n}  size=1080x{h}')
