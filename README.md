# Life-Quest｜生命探索系統

Life-Quest 是以 Python、Tkinter 與 SQLite 製作的生活任務遊戲化系統介面專題。

## 介面風格
- Pastel 粉彩色系
- 左側 Sidebar 導覽
- Q 版太空冒險角色
- 卡片式 Dashboard 版面

## 功能
1. 首頁 Dashboard：今日任務、完成率、經驗值與角色資訊
2. 任務管理：新增任務、分類、設定 XP、完成任務
3. 角色成長：等級、稱號、升級進度
4. 成就徽章：依累積完成任務數解鎖徽章
5. 統計分析：任務數量與完成率

## 執行方式

### 1. 安裝 Python
建議使用 Python 3.10 或更新版本。Tkinter 通常隨 Python 一起安裝。

### 2. 下載專案
在 GitHub 專案頁面選擇 Code → Download ZIP，解壓縮；或使用：

```bash
git clone <你的 GitHub Repository URL>
cd Life-Quest
```

### 3. 執行程式

```bash
python main.py
```

第一次執行會自動建立 `life_quest.db`，並建立示範任務。

## 專案檔案

```text
Life-Quest/
├── main.py
├── README.md
├── requirements.txt
└── .gitignore
```

## 小組分工建議
- UI 介面組：調整 `main.py` 中的頁面排版、顏色、按鈕與元件
- 資料庫組：擴充 `LifeQuestDB` 的資料表與查詢
- 功能組：新增任務提醒、每日簽到、角色自訂等功能
- 測試組：測試新增任務、完成任務、XP 累積與徽章解鎖

## 注意事項
- 本專案使用 Python 標準函式庫，不需要額外安裝第三方套件。
- `life_quest.db` 是執行時自動產生的本機資料庫，不必上傳到 GitHub。
