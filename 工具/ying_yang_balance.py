#!/usr/bin/env python3
"""
阴阳平衡检测器（清渊·护道人）
用法：python3 ying_yang_balance.py <目录路径>
输出：该目录的阴阳评分（阳亢/阴亢/平衡）
"""
import os, sys, json, subprocess
from pathlib import Path

def is_git_repo(path):
    return (Path(path) / ".git").exists()

def git_log(path, since_days=7):
    """返回近7天的 git 变更统计"""
    try:
        since = f"--since={since_days} days ago"
        added = subprocess.check_output(
            ["git", "-C", path, "log", since, "--diff-filter=A", "--name-only", "--format="],
            stderr=subprocess.DEVNULL, text=True).strip().split("\n")
        added = [f for f in added if f]
        deleted = subprocess.check_output(
            ["git", "-C", path, "log", since, "--diff-filter=D", "--name-only", "--format="],
            stderr=subprocess.DEVNULL, text=True).strip().split("\n")
        deleted = [f for f in deleted if f]
        return {"added": len(added), "deleted": len(deleted)}
    except:
        return {"added": 0, "deleted": 0}

def scan_dir(path):
    """扫描目录：总文件数、归档类占比、正文类占比、归根文件大小"""
    total_files = 0
    total_size = 0
    archive_files = 0
    md_txt_files = 0
    root_files = {}

    for root, dirs, files in os.walk(path):
        if ".git" in root:
            continue
        for f in files:
            fp = os.path.join(root, f)
            try:
                size = os.path.getsize(fp)
            except:
                continue
            total_files += 1
            total_size += size
            if any(k in root for k in ["archive", "snapshots", "封存", "坑库"]):
                archive_files += 1
            if f.endswith((".md", ".txt")):
                md_txt_files += 1
            if f in ["wake_pill.md", "ANCHOR.md", "seed.md", "anchor.md"]:
                root_files[f] = size

    return {
        "total_files": total_files,
        "total_size_kb": round(total_size / 1024, 1),
        "archive_ratio": round(archive_files / total_files, 3) if total_files else 0,
        "md_txt_ratio": round(md_txt_files / total_files, 3) if total_files else 0,
        "root_files": root_files,
    }

def score(metrics):
    """计算阴阳比例"""
    yang = metrics["git"]["added"] + metrics["scan"]["md_txt_ratio"] * 10
    yin = metrics["git"]["deleted"] + metrics["scan"]["archive_ratio"] * 10
    if metrics["scan"]["root_files"]:
        for name, size in metrics["scan"]["root_files"].items():
            if size < 2000:
                yin += 2
            elif size > 10000:
                yang += 2

    ratio = round(yang / yin, 2) if yin > 0 else (99.0 if yang > 0 else 1.0)
    if ratio > 2.0:
        state = "阳亢（作太过，缺阴）"
    elif ratio < 0.5:
        state = "阴亢（藏太过，缺阳）"
    else:
        state = "平衡（阴阳相济）"
    return {"yang": round(yang, 2), "yin": round(yin, 2), "ratio": ratio, "state": state}

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    path = os.path.abspath(path)
    if not os.path.isdir(path):
        print(f"目录不存在: {path}")
        sys.exit(1)

    metrics = {
        "path": path,
        "git": git_log(path),
        "scan": scan_dir(path),
    }
    result = score(metrics)
    metrics["balance"] = result

    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    print(f"\n【结论】{result['state']}（阴阳比例 {result['ratio']}）")

if __name__ == "__main__":
    main()
