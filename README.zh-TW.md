# 梅花易數確定性演算引擎與自架工作台 (`meihua-yishu`)

[English](README.md) | **繁體中文**

`meihua-yishu` 是一套結合 **純 Python 確定性易數演算套件**、**CLI 命令列工具**、**零外部依賴 MCP Server**，以及 **可自架 Django 問卦工作台** 的開源專案。

本專案的核心設計原則非常明確：**「起卦演算與曆法轉換 100% deterministic（確定性與可稽核），AI 僅能作為唯讀解讀助手，絕對不可修改任何卦象事實。」**

---

## 為什麼需要這個專案？

大型語言模型（LLM）在進行傳統易數與東亞曆法運算時，常出現三類結構性幻覺：
1. **無零餘數模運算錯誤**：將除以 8 或 6 的整除餘數誤算為 0（正確應為 8 或 6）。
2. **六爻衍生卦象翻轉錯位**：在推算變卦、互卦（含乾坤無互取變卦特例）、錯卦（陰陽反轉）與綜卦（上下顛倒）時頻繁出錯。
3. **跨日與交年曆法混淆**：混用「子時 23:00 換日」與「民用午夜 00:00」，或混用「農曆正月初一」與「立春交節」作為年支分界。

`meihua-yishu` 將所有數學推導、曆法政策與五行體用規則封裝於可獨立驗證的 Python 核心庫，並為每個結果附上完整的 `rule_trace` 稽核軌跡；若接入 Ollama 或 OpenAI 相容模型輔助說明，還會透過 **`verify_narrator_output()` 護欄**強制鎖定 `facts` 與 `rule_trace` 不被模型篡改。

---

## 核心功能

- **獨立純 Python SDK（無 Django 相依）**：
  - 完整收錄文王六十四卦中英雙語中繼資料（卦名、拼音、英文標題、Unicode 卦符 `䷀`–`䷿`、六爻位元陣列），支援自動往返校驗（`validate_hexagram_catalog`）。
  - 支援時間起卦、數值／物數／聲音／字占起卦、失物空間象意分析、生命靈數（1–9 原型）推算。
- **明確可選的曆法政策（`CalendarPolicy`）**：
  - 支援 IANA 時區（`Asia/Taipei` 等）、夏令時間 `fold` 消歧與閏秒拒收（`:60`）。
  - 支援 `day_boundary_mode`：`civil_midnight`（00:00 換日）與 `zi_hour_rollover`（23:00 晚子時換日）。
  - 支援 `year_boundary_mode`：`lunar_new_year`（農曆正月初一）與 `lichun`（立春交年）。
- **命令列工具 `meihua` 與 MCP Server (`meihua mcp`)**：
  - 提供終端機六爻圖示與 `--json` 管線輸出。
  - 內建 JSON-RPC 2.0 標準輸入輸出 MCP Server，可直接串接 Codex CLI、Claude Code、Cursor、Antigravity 等 AI 工具，杜絕算錯卦象。
- **自架 Django 5.2 問卦工作台與 API**：
  - 提供「請卦 → 看結果 → 讀建議」簡潔工作台、Bearer `ApiKey` 權限控管、後驗追蹤（`CaseOutcome`）、SQLite / PostgreSQL 與 Docker Compose 部署。

---

## 快速開始

### 1. 安裝核心套件與 CLI

```bash
# 直接安裝 GitHub Release v1.0.0 封裝檔：
pip install "https://github.com/endfew-ai/meihua-yishu/releases/download/v1.0.0/meihua_yishu-1.0.0-py3-none-any.whl"

# 或從 GitHub 原始碼安裝：
pip install "git+https://github.com/endfew-ai/meihua-yishu.git"

# 或本地開發模式安裝：
pip install -e ".[dev]"
```

執行自我驗證與命令列起卦：

```bash
meihua verify
meihua time --timestamp "2026-05-11T22:30:00+08:00" --tzid Asia/Taipei --rule
meihua number --upper 17 --lower 23 --moving 40 --json
meihua hexagram 49
meihua lost-item --item "藍牙耳機" --method one_number --numbers 14 --last-seen "客廳桌上"
```

### 2. 啟動自架 Django 工作台

```bash
pip install -e ".[server,dev]"
python manage.py migrate
python manage.py seed_hexagrams
python manage.py seed_interpretation_data
python manage.py runserver
```

或使用 Docker Compose 部署（請先設定 `.env` 中的 `DJANGO_SECRET_KEY` 與資料庫密碼）：

```bash
cp .env.example .env
docker compose up -d --build
```

---

## 測試與品質驗證

```bash
pytest -v
ruff check src apps config tests
mypy src/meihua_yishu
```

---

## 延伸閱讀與文件

- [系統架構與確定性護欄設計 (`docs/architecture.md`)](docs/architecture.md)
- [REST API 介面說明 (`docs/api.md`)](docs/api.md)
- [MCP Server 整合指南 (`docs/mcp.md`)](docs/mcp.md)
- [CI / 安全掃描 / 發布工作流程規格 (`docs/workflows/`)](docs/workflows/)
- [反向代理與安全對外連線指南 (`deploy/EXTERNAL_ACCESS.md`)](deploy/EXTERNAL_ACCESS.md)
- [AI 協作與維護規範 (`AGENTS.md`)](AGENTS.md)
- [安全政策 (`SECURITY.md`)](SECURITY.md)
- [貢獻指南 (`CONTRIBUTING.md`)](CONTRIBUTING.md)

## 授權條款

本專案採用 [MIT License](LICENSE) 開源授權。
