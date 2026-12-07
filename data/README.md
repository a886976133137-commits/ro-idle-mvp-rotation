# RO 放置仙境 冒險資料庫

## 目錄結構

```
data/
└── adventure/
    ├── monsters.json          # 完整怪物資料（含地圖關聯）
    ├── monsters.md            # MVP/Boss 可讀表格
    ├── items.json             # 道具資料
    ├── monsters_added.json    # 增量同步後的新增清單
    ├── monsters_changed.json  # 增量同步後的變更清單
    └── monsters_sync_report.md
```

## 資料來源

- 怪物基礎屬性：從既有 rAthena / RO Idle 資料整理
- 地圖關聯與 kind（mvp/boss/normal）：從 mark09012003/ro-idle-mvp-config-generator 的嵌入式 catalog 提取
- 道具：從既有資料庫整理

## 增量同步用法

當有新版資料時：

```bash
python3 scripts/sync_adventure_db.py \
  --new data/adventure/monsters_new.json \
  --old data/adventure/monsters.json \
  --out data/adventure/ \
  --name monsters
```

腳本會：
1. 以 `id` 為唯一鍵比對
2. 輸出新增清單（`*_added.json`）
3. 輸出變更清單（`*_changed.json`，含 old/new）
4. 合併後覆蓋主檔
5. 產生 `*_sync_report.md` 摘要

## 注意

- 目前 monsters.json 約 2675 筆，items.json 約 16374 筆。
- 若未來需要從 https://ro-idle.app/info/database 抓取最新中文資料，因該站為動態 SPA，建議使用瀏覽器開發者工具匯出 API 回應後，再以本腳本比對合併。
