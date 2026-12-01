import subprocess, time, random, shutil, sys, signal, re

# Pass any CLI arguments from the user directly to fastfetch (e.g., --logo arch)
cmd = ["fastfetch", "--pipe", "false", "--structure", "none"] + sys.argv[1:]

try:
    raw_lines = subprocess.check_output(cmd, text=True).splitlines()
except subprocess.CalledProcessError:
    sys.exit(1)

# Parse each visible character along with its original ANSI color code
ansi_token = re.compile(r'(\x1B\[[0-?]*[ -/]*[@-~])|(.)')
sprite = []
max_w = 0

for dy, line in enumerate(raw_lines):
    current_color = ""
    dx = 0
    has_chars = False
    for match in ansi_token.finditer(line):
        esc, ch = match.groups()
        if esc:
            if esc == "\x1b[0m" or esc == "\x1b[m":
                current_color = ""
            else:
                current_color += esc
        elif ch:
            if ch != " ":
                sprite.append((dx, dy, f"{current_color}{ch}\x1b[0m"))
                has_chars = True
            dx += 1
    if has_chars and dx > max_w:
        max_w = dx

if not sprite:
    print("No logo output found. Try running: fastfetch --list-logos")
    sys.exit(1)

logo_h = max((dy for _, dy, _ in sprite), default=0) + 1
logo_w = max_w + 3

def cleanup(sig, frame):
    sys.stdout.write("\033[?25h\033[2J\033[H")
    sys.stdout.flush()
    sys.exit(0)

signal.signal(signal.SIGINT, cleanup)
sys.stdout.write("\033[?25l\033[2J")
sys.stdout.flush()

def init_streams(cols, rows):
    num_cols = max(1, cols // logo_w)
    streams = []
    for c in range(num_cols):
        streams.append({
            "x": 1 + c * logo_w,
            "y": random.randint(-rows * 2, 0),
            "length": random.randint(2, 4),
            "speed_div": random.choice((1, 1, 2)),
            "tick": 0
        })
    return streams

cols, rows = shutil.get_terminal_size()
streams = init_streams(cols, rows)
prev_canvas = {}
last_size = (cols, rows)

while True:
    cols, rows = shutil.get_terminal_size()
    if (cols, rows) != last_size:
        sys.stdout.write("\033[2J")
        prev_canvas.clear()
        streams = init_streams(cols, rows)
        last_size = (cols, rows)

    canvas = {}
    for s in streams:
        for idx in range(s["length"]):
            logo_y = s["y"] - (idx * (logo_h + 2))
            for dx, dy, colored_ch in sprite:
                draw_x = s["x"] + dx
                draw_y = logo_y + dy
                if 1 <= draw_y <= rows and 1 <= draw_x <= cols:
                    canvas[(draw_y, draw_x)] = colored_ch

        s["tick"] += 1
        if s["tick"] >= s["speed_div"]:
            s["y"] += 1
            s["tick"] = 0

        total_train_height = s["length"] * (logo_h + 2)
        if s["y"] - total_train_height > rows:
            s["y"] = random.randint(-rows // 2, -2)
            s["length"] = random.randint(2, 4)
            s["speed_div"] = random.choice((1, 1, 2))

    frame = []
    for pos in prev_canvas:
        if pos not in canvas:
            frame.append(f"\033[{pos[0]};{pos[1]}H ")
    for pos, colored_ch in canvas.items():
        if prev_canvas.get(pos) != colored_ch:
            frame.append(f"\033[{pos[0]};{pos[1]}H{colored_ch}")

    if frame:
        sys.stdout.write("".join(frame))
        sys.stdout.flush()

    prev_canvas = canvas
    time.sleep(0.05)
