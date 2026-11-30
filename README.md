# 吗喽游戏

运行：`npm start`，打开 http://127.0.0.1:4173 。测试：`npm test`。

无需外部依赖。包含首页、15 道基础题、最多 4 道条件追问、推荐结果、推荐方法、本机进度与反馈保存。

## 当前游戏库

收录 200 款真实游戏：150 款 PC 游戏与 50 款手游。已取得来源的版本覆盖 Windows 150 款、Mac 67 款、iOS 50 款、Android 25 款；平台数量重叠。未列出平台表示尚未补入来源，不代表没有该版本。

商店身份、版本和价格来自 Steam、App Store、应用宝及游戏官网，采集日期为 2026-11-30。每条保留来源 URL 与日期。价格是快照，不是实时报价；中国区预算按同一平台的人民币报价筛选。Android 未核实的金额保持未知，免费游玩标签为编辑分类。

玩法、难度、风险标签与建议时长是初版编辑评估，保留对应 profile，不代表官方结论。仅 3 款游戏补入了可用于严格暂停筛选的来源，其余保持未知。电脑情况仅作配置核对提醒，不保证运行；禁止组队筛选保守地保留已确认单人模式。

## 数据维护

- `data/*-seeds.txt`：候选条目与编辑分类。
- `data/*-snapshot.json`：精简商店资料快照；Android 官方链接证据另存于 `android-evidence.json`。
- `scripts/fetch-catalog.py`、`fetch-mobile.py`、`fetch-android.py`：联网更新来源。
- `python scripts/build-catalog.py`：从本地快照生成 `dist/catalog.js` 和 `data/catalog-report.json`。

重新采集时同步调整采集日期并复核身份、平台、价格及标签；构建不会自动提升资料可信度。候选中的错配 ID、旧版本和无有效报价条目不会用于凑数。下一阶段可逐款细化编辑标签与暂停、联网、配置资料。

## 验收

14 项自动检查覆盖总数与唯一性、来源字段、中英文和别名搜索、同平台付费预算、未知及外币价格排除、Android 独立来源、暂停与组队限制、玩过和隐藏条目排除、偏好排序及条件追问。

结果显示真实商店入口、推荐依据及取舍。符合条件不足时不凑数量。反馈仅存当前浏览器，没有上传服务器。GitHub Pages 由 main 分支的部署工作流发布。

推荐卡片图片：PC 使用 Steam 商店封面，手游使用 App Store 游戏图标。200 款图片按游戏 ID 对应，来源保存于 catalog 的 image.source；版权归对应权利人。运行 `python scripts/fetch-images.py` 可缓存到 `dist/assets/games`。

## GitHub Pages

工作流：`.github/workflows/pages.yml`。在 GitHub 仓库 Settings → Pages 中选择 GitHub Actions 作为发布来源，推送 main 或手动触发 Deploy GitHub Pages。

Actions 从本地资料快照生成 catalog，再下载 200 款商店配图、运行测试并发布 dist。生成目录和 catalog 不提交到 Git；手工维护的 HTML、CSS、JS 与截图资源作为源码提交。运行不需要后端，使用相对资源地址，兼容 /仓库名/ 路径。线上测试结果仍只保存在访客自己的浏览器。
