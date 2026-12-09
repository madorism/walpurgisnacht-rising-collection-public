# 《瓦尔普吉斯的回天》资料集

本公开资料集收录官方发布及媒体刊载的主创、声优、制作团队等一手材料，提供可追溯的原文与简体中文译稿。项目由爱好者独立整理，与片方和媒体无隶属关系。

## 阅读入口

- [简中阅览文件夹](简中阅览/README.md) · 按记录逐篇直接打开中文译文。
- [资料索引](catalog/README.md) · 按来源和人物查找，查看待补材料及旧编号。

## 参与维护

可以在 GitHub 提交 [译文纠错](https://github.com/madorism/walpurgisnacht-rising-collection-public/issues/new?template=translation-correction.yml) 或 [补充资料线索](https://github.com/madorism/walpurgisnacht-rising-collection-public/issues/new?template=source-lead.yml)。填写篇名或编号、具体问题和可核对的出处即可。直接修改文件的方法见 [贡献指南](CONTRIBUTING.md)。

[数据规范](docs/数据规范.md) · [翻译规范](docs/翻译规范.md)

## 目录

`publications/` 保存具体刊物元信息及篇目引用；`web/` 保存媒体元信息及文章引用；`records/` 统一保存文章正文、译文、出处与当前状态。多人对谈保持完整，不按受访者拆分。

`research/` 保存目录、商品页、节目入口等待补线索；`catalog/` 提供自动生成索引；`scripts/` 提供生成与校验工具。

## 当前范围与局限

初次迁入 33 篇网络采访／报道／后记和 6 份仅有中文转载的纸本材料，共 39 条正文记录。另有 11 条刊物记录、16 条媒体记录及 15 条来源线索。编号沿用旧文章数字，存在空号，不代表文件丢失。

材料继承自 2026-12-06 校订版，正文与译文不因迁移而改写。25 篇为 AI 重译校订，其余沿用旧译或作局部修订。未取得的纸本原文及广播转写明确标缺；GameSource 恢复文本缺原站证据。未对全部原站真实性、当前版本或采访全集完整性重新审定。

## 本地维护

安装 Python 3.10+，执行：

```sh
python -m pip install -r requirements.txt
python scripts/catalog.py
python scripts/validate.py
```

请编辑各来源及文章的 YAML／Markdown 文件，再生成索引。不要直接修改自动生成的索引。

运行 `python scripts/serve.py`，然后打开 [本机资料阅览室](http://127.0.0.1:8765/)。网页支持全文搜索、筛选、切换原文和译文，以及浏览待补清单。按 Ctrl+C 停止服务。

## 引用与权利

引用具体发言时注明原媒体、标题、原刊页码或 URL，并附本库 WRI 编号及 Git 提交版本。仅有中文转载的材料应说明缺原文。第三方原文、译文及图像的权利归各自权利人，保存不代表获得再发布许可；见 [RIGHTS.md](RIGHTS.md)。
