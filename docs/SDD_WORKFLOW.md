# SDD 家族怪物開發流程（作者 2026-12-16 定）

- 本聊天室的家族怪物開發一律用 SDD 方式，以家族為單位開發（特別要求除外）。
- 一個家族有多種怪物；一種怪物一個 Phase；一個 Phase 內多個動作，一個動作一個 Task。
- 基本動作 Tasks：
  - 靜態 8 格
  - 移動 8 格：一個 Phase 內設計三種移動方式，一種移動方式一個 Task，供作者後續挑選
  - 攻擊 8 格（標接觸／釋放格）
  - 死亡 12 格（亡靈家族的種族技能「復活」12 格為其特例）
- 專屬動作：作者之後說明，一個動作一個 Task。
- 流程：作者給需求與資訊後，助理先列出全部 Tasks 讓作者確認；作者確認無誤，助理才按照 Tasks 設計、開發連續圖動畫。
- 動作挑選等全部家族完成後再統一進行；之前保留全部候選。
- 每完成一隻本地 commit 一次，不 push；push 等作者指示批次執行（圖集先量化壓縮、拆批約 3.4MB）。
- Push 方式（2026-12-16 起）：用作者的 GitHub PAT（Secure Vault，custom.github-pat）經 Git Data API 直接 push，不用連接器拆批、不跳同意卡；指令 `python3 ~/workspace/custom-connectors/custom.github-pat/bin/github_pat.py push ~/workspace/skill_show psplover16 skill_show main`。SSH 在本機網路被代理擋住，不可用。
- Push 前先唯讀驗證 `python3 ~/workspace/custom-connectors/custom.github-pat/bin/github_pat.py verify psplover16 skill_show main ~/workspace/skill_show`，並可用 `push ... --dry-run` 先看變更檔案清單；未經作者指示不 push。
