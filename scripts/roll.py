#!/usr/bin/env python3
"""6137 世界骰点工具：掷骰并追加记录到日志。

用法:
  python3 roll.py d20
  python3 roll.py 4d6k3 d12+8 d100
  python3 roll.py d50 --label 强制事件
  python3 roll.py --log work/roll-log.md d20

支持骰式: NdM、NdMkX（保留最高 X 个）、可加 +N/-N 修正。
"""

import argparse
import datetime
import random
import re
import sys
from pathlib import Path


def parse_dice(expr):
    m = re.fullmatch(r"(\d*)d(\d+)(?:k(\d+))?([+-]\d+)?", expr.lower().strip())
    if not m:
        raise ValueError(f"无法解析骰式: {expr}")
    n = int(m.group(1) or 1)
    sides = int(m.group(2))
    keep = int(m.group(3)) if m.group(3) else n
    mod = int(m.group(4) or 0)
    if n < 1 or sides < 2 or keep < 1 or keep > n:
        raise ValueError(f"非法骰式: {expr}")
    return n, sides, keep, mod


def roll_one(expr):
    n, sides, keep, mod = parse_dice(expr)
    r = random.SystemRandom()
    rolls = sorted((r.randint(1, sides) for _ in range(n)), reverse=True)
    kept = rolls[:keep]
    dropped = rolls[keep:]
    total = sum(kept) + mod
    detail = f"{n}d{sides}"
    if keep != n:
        detail += f"k{keep}"
    if mod:
        detail += f"{mod:+d}"
    return {
        "expr": expr,
        "detail": detail,
        "rolls": rolls,
        "kept": kept,
        "dropped": dropped,
        "mod": mod,
        "total": total,
    }


def main():
    ap = argparse.ArgumentParser(description="6137 世界骰点工具")
    ap.add_argument("dice", nargs="+", help="骰式，如 d20 / 4d6k3 / d12+8")
    ap.add_argument("--label", default="", help="本次掷骰的用途标注")
    ap.add_argument("--log", default="work/roll-log.md", help="日志文件路径（默认 work/roll-log.md）")
    args = ap.parse_args()

    results = []
    for expr in args.dice:
        try:
            results.append(roll_one(expr))
        except ValueError as e:
            print(f"[错误] {e}", file=sys.stderr)
            sys.exit(1)

    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    header = f"### {ts}" + (f" · {args.label}" if args.label else "")
    out_lines = []
    for r in results:
        dropped = f" 舍 {r['dropped']}" if r["dropped"] else ""
        line = (
            f"{r['expr']} → {r['total']}  "
            f"[{r['detail']} 掷出 {r['rolls']} 取 {r['kept']}{dropped} 修正 {r['mod']:+d}]"
        )
        out_lines.append(line)
    print(header)
    print("\n".join(out_lines))

    log = Path(args.log)
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write("\n" + header + "\n" + "\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
