#!/usr/bin/env python3
"""
RO 放置仙境 冒險資料庫增量同步腳本

用法：
  python3 scripts/sync_adventure_db.py --new data/adventure/monsters.json --old data/adventure/monsters.json --out data/adventure/

會比對 new 與 old，輸出：
  - monsters.json（合併後）
  - monsters_added.json
  - monsters_changed.json
  - sync_report.md
"""

import json
import argparse
from pathlib import Path
from datetime import datetime
from copy import deepcopy

def load_json(path):
    p = Path(path)
    if not p.exists():
        return []
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else list(data.values())

def get_key(item, key_fields):
    for k in key_fields:
        if k in item and item[k] is not None:
            return str(item[k])
    return None

def diff_items(old_list, new_list, key_fields=["id"]):
    old_map = {}
    for item in old_list:
        k = get_key(item, key_fields)
        if k:
            old_map[k] = item

    added = []
    changed = []
    unchanged = []

    for item in new_list:
        k = get_key(item, key_fields)
        if not k:
            continue
        if k not in old_map:
            added.append(item)
        else:
            old_item = old_map[k]
            # Simple field comparison (ignore maps for stability)
            ignore = {"maps"}
            old_cmp = {kk: vv for kk, vv in old_item.items() if kk not in ignore}
            new_cmp = {kk: vv for kk, vv in item.items() if kk not in ignore}
            if old_cmp != new_cmp:
                changed.append({
                    "key": k,
                    "old": old_item,
                    "new": item
                })
            else:
                unchanged.append(item)

    return added, changed, unchanged

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--new", required=True, help="新資料 JSON 路徑")
    parser.add_argument("--old", required=True, help="舊資料 JSON 路徑")
    parser.add_argument("--out", required=True, help="輸出目錄")
    parser.add_argument("--key", default="id", help="唯一鍵欄位（預設 id）")
    parser.add_argument("--name", default="monsters", help="資料名稱（用於檔名）")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    old_data = load_json(args.old)
    new_data = load_json(args.new)

    key_fields = [args.key]
    added, changed, unchanged = diff_items(old_data, new_data, key_fields)

    # Merge: keep unchanged + updated + added
    merged_map = {get_key(x, key_fields): x for x in old_data if get_key(x, key_fields)}
    for item in new_data:
        k = get_key(item, key_fields)
        if k:
            merged_map[k] = item
    merged = list(merged_map.values())

    # Write outputs
    with open(out_dir / f"{args.name}.json", "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

    with open(out_dir / f"{args.name}_added.json", "w", encoding="utf-8") as f:
        json.dump(added, f, ensure_ascii=False, indent=2)

    with open(out_dir / f"{args.name}_changed.json", "w", encoding="utf-8") as f:
        json.dump(changed, f, ensure_ascii=False, indent=2)

    # Report
    report = f"""# 資料同步報告 - {args.name}

執行時間：{datetime.now().isoformat()}

## 統計
- 舊資料筆數：{len(old_data)}
- 新資料筆數：{len(new_data)}
- 新增筆數：{len(added)}
- 變更筆數：{len(changed)}
- 未變動筆數：{len(unchanged)}
- 合併後總筆數：{len(merged)}

## 新增項目（前 20 筆）
"""
    for item in added[:20]:
        report += f"- {get_key(item, key_fields)}: {item.get('name', '')}\n"
    if len(added) > 20:
        report += f"... 其餘 {len(added)-20} 筆見 {args.name}_added.json\n"

    report += "\n## 變更項目（前 10 筆）\n"
    for c in changed[:10]:
        report += f"- {c['key']}: 欄位有差異\n"

    with open(out_dir / f"{args.name}_sync_report.md", "w", encoding="utf-8") as f:
        f.write(report)

    print(report)

if __name__ == "__main__":
    main()
