#!/usr/bin/env python3
"""Record the work done in the private repository without revealing it.

The private repository (collectors, deployment, part of the AI core) cannot be
published, but the amount of work in it can.  This script reads its git
history and writes docs/PRIVATE_ACTIVITY.md: per day and per area, how many
commits, files and lines changed.  No file names, commit messages or code are
written, only the area (AI回答 / データ収集 / デプロイ・サーバー管理).

    python scripts/private_activity.py write <private repo> [docs/PRIVATE_ACTIVITY.md]
    python scripts/private_activity.py summary <public repo> <public range> <private repo> <private range>

``summary`` prints the two lines added to a public commit message, e.g.
"公開リポジトリ：7ファイル　+242 / -4".
"""

from __future__ import annotations

import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

AREAS = {
    "ai_core": "AI回答",
    "collector": "データ収集",
    "deploy": "デプロイ・サーバー管理",
}
OTHER_AREA = "その他"
AREA_ORDER = [*AREAS.values(), OTHER_AREA]
TIMEZONE = "Asia/Tokyo"
CODE_SUFFIXES = (".py", ".ts", ".tsx", ".sh", ".yml", ".yaml", ".json", ".conf", ".service", ".timer", ".md", ".html")


def area_of(path: str) -> str:
    return AREAS.get(path.split("/", 1)[0], OTHER_AREA)


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True,
                          env={"TZ": TIMEZONE, "PATH": "/usr/bin:/bin"}).stdout


@dataclass
class DayArea:
    commits: set[str] = field(default_factory=set)
    files: set[str] = field(default_factory=set)
    added: int = 0
    deleted: int = 0


def parse_numstat(log: str) -> dict[tuple[str, str], DayArea]:
    """``git log --numstat --format=@%H %ad --date=short`` -> (day, area) -> totals."""
    days: dict[tuple[str, str], DayArea] = defaultdict(DayArea)
    commit = day = ""
    for line in log.splitlines():
        if line.startswith("@"):
            commit, day = line[1:].split(" ", 1)
            continue
        parts = line.split("\t")
        if len(parts) != 3 or not commit:
            continue
        added, deleted, path = parts
        entry = days[(day, area_of(path))]
        entry.commits.add(commit)
        entry.files.add(path)
        entry.added += int(added) if added.isdigit() else 0  # "-" for binary files
        entry.deleted += int(deleted) if deleted.isdigit() else 0
    return days


def line_counts(repo: str) -> dict[str, tuple[int, int]]:
    """area -> (files, lines) of the current tree (test fixtures excluded)."""
    totals: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for path in git(repo, "ls-files").splitlines():
        if "/fixtures/" in path or not path.endswith(CODE_SUFFIXES):
            continue
        try:
            lines = (Path(repo) / path).read_text(encoding="utf-8", errors="ignore").count("\n")
        except OSError:
            continue
        totals[area_of(path)][0] += 1
        totals[area_of(path)][1] += lines
    return {area: (files, lines) for area, (files, lines) in totals.items()}


def render(days: dict[tuple[str, str], DayArea], counts: dict[str, tuple[int, int]]) -> str:
    out = [
        "# 非公開リポジトリの作業記録",
        "",
        "価格の収集方法、サーバーの設定、契約にかかわるデータは公開できないため、非公開リポジトリで管理しています。",
        "ここでは、その作業量だけを日付と領域ごとに記録します（ファイル名・コードは載せません）。",
        "この表は `scripts/private_activity.py` が git の履歴から自動で作成します。",
        "",
        "## 構成（現在）",
        "",
        "| 領域 | 内容 | ファイル数 | 行数 |",
        "|---|---|---:|---:|",
    ]
    descriptions = {
        "AI回答": "AI のモデル呼び出しと回答の組み立て",
        "データ収集": "日本・アメリカ・香港の買取価格の自動収集とチェック",
        "デプロイ・サーバー管理": "本番環境の構成、バックアップ、セキュリティ設定",
        OTHER_AREA: "説明文書など",
    }
    for area in AREA_ORDER:
        if area in counts:
            files, lines = counts[area]
            out.append(f"| {area} | {descriptions[area]} | {files} | {lines:,} |")
    total_files = sum(files for files, _ in counts.values())
    total_lines = sum(lines for _, lines in counts.values())
    out += [f"| **合計** | | **{total_files}** | **{total_lines:,}** |", "", "## 日別の変更", "",
            "| 日付 | 領域 | コミット | 変更ファイル数 | 追加行 | 削除行 |", "|---|---|---:|---:|---:|---:|"]
    for (day, area), entry in sorted(days.items(), key=lambda item: (item[0][0], AREA_ORDER.index(item[0][1])),
                                     reverse=True):
        out.append(f"| {day} | {area} | {len(entry.commits)} | {len(entry.files)} | +{entry.added:,} | -{entry.deleted:,} |")
    return "\n".join(out) + "\n"


def write(private_repo: str, target: str) -> None:
    log = git(private_repo, "log", "--numstat", "--no-merges", "--format=@%H %ad", "--date=short")
    Path(target).write_text(render(parse_numstat(log), line_counts(private_repo)), encoding="utf-8")


def diff_summary(repo: str, rev_range: str) -> tuple[int, int, int]:
    """(files, added, deleted) over a commit range, merges excluded."""
    files: set[str] = set()
    added = deleted = 0
    for line in git(repo, "log", "--numstat", "--no-merges", "--format=", rev_range).splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            files.add(parts[2])
            added += int(parts[0]) if parts[0].isdigit() else 0
            deleted += int(parts[1]) if parts[1].isdigit() else 0
    return len(files), added, deleted


def summary_lines(public: tuple[int, int, int], private: tuple[int, int, int]) -> list[str]:
    def line(label: str, numbers: tuple[int, int, int]) -> str:
        files, added, deleted = numbers
        return f"{label}：{files}ファイル　+{added:,} / -{deleted:,}"
    return [line("公開リポジトリ", public), line("非公開リポジトリ", private)]


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "write":
        write(argv[1], argv[2] if len(argv) > 2 else "docs/PRIVATE_ACTIVITY.md")
        return 0
    if len(argv) == 5 and argv[0] == "summary":
        print("\n".join(summary_lines(diff_summary(argv[1], argv[2]), diff_summary(argv[3], argv[4]))))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
