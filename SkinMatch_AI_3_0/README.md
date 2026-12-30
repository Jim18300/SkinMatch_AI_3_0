# SkinMatch AI 5.1 · 肌肤追踪
Python 3.11 or 3.12 recommended / 建议使用 Python 3.11 或 3.12。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## 使用 / Walkthrough
1. 取昵称，选择照片或 Pro 演示。收藏带 profile 的私人链接。/ Pick a nickname and mode. Bookmark your personal link privately.
2. 上传单张或多张，文件名如 2026-12-01_front.jpg、2026-12-01_left.jpg、2026-12-02_front.jpg。核对日期与角度。/ Upload one or more images. Check dates and views. Use front, left or right in filenames.
3. 单张正面照可即时预览。选填产品与刺痛部位。同意存档后点保存并查看分析。批量时症状关联最近的正面照日期。/ Preview a single front image. Confirm storage and save. Optional symptoms apply to the latest front date in the batch.
4. 报告默认与最早的有效记录比较，可自选两天。最后一张有效正面照代表当天。侧面仅归档。/ Compare dates. The last valid front image represents each day. Side photos are archived only.
5. 历史页可回看，个人档案可更换模式、导出和删除。/ Revisit history. Change mode, export or delete via Profile.

## 演示边界 / Demo limits
仅使用获准的非敏感演示照片。档案由链接识别，昵称不验证身份。服务器保存去除原始元数据的压缩照片、SQLite 记录和问卷，未提供应用层加密。公开链接不要包含 ?profile=。云端本地磁盘可能重置。正式开放真实用户前需要安全登录、访问控制和持久化存储。
Use consented non-sensitive demo images only. Anyone with the profile URL can access or delete that profile. Local JPEG files and SQLite are not encrypted by this app. Hosting storage may reset. Share only the base URL. Add authentication, access control and durable storage before real use.
SKINMATCH_DATA_DIR 可指定独立数据目录 / sets a custom storage directory.
V5.0 的旧照片可在同一存储中查看，建立新指标需新拍照片。/ Older images remain visible if storage persists. Start a new baseline for 5.1.
