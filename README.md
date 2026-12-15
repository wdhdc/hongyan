# 红岩记忆

《红岩》阅读成果的可维护版本：24 页可交互演示、23 页 PPT、15 页纪念册、讲解稿，以及一套口令加密的分发工具。

演示页打开需要口令：`bilibili444.mc`

## 目录

- `build/` 构建脚本，内容源在 `model.py`，其余脚本从它生成各格式
  - `make_html.py` 生成单文件演示页（正文 + 图片 base64 + 内嵌 AES-256-GCM 密文）
  - `make_pptx.py` / `make_docx.py` 生成幻灯片与文档
  - `seal.py` 把成品目录打包成加密压缩包，输出 `data.enc` 与 `meta.json`
- `html_assets/` 图片素材（`c_*` 为压缩后实际使用，`raw_*` 为原图）
- `红岩记忆/` 成品：演示 HTML、PPTX、纪念册 DOCX、讲解稿 DOCX、封面 PNG
- `deploy/` 已部署到 GitHub Pages 的文件（下载页 + 密文）

## 重新生成

```bash
python3 build/make_html.py 红岩记忆
python3 build/seal.py 红岩记忆 "bilibili444.mc" deploy/hongyan
```

`make_pptx.py` 依赖原始 PPTX 中解出的图片素材（`/tmp/hy/pptx_x/ppt/media/`），素材缺失时先从原始附件解压。

## 加密参数

- 外层压缩包：AES-256-GCM，PBKDF2-HMAC-SHA256 310000 次，salt 16 字节 / iv 12 字节，AAD `hongyan5`
- 演示页内嵌正文：同样的算法，AAD `hongyan-demo`；两套 AAD 不可混用
- `meta.json` 记录明文大小、SHA-256、salt、iv，供下载后校验

解密：

```bash
python3 deploy/hongyan/decrypt.py deploy/hongyan/data.enc 输出.zip
```

## 部署

主站 `wdhdc/wdhdc.github.io` 的 `hongyan/` 目录与本仓库 `deploy/hongyan/` 保持一致；下载入口是主站根目录的 `download.html`。

## 说明

图片取自公开资料（渣滓洞、白公馆、红岩村、歌乐山烈士群雕、江竹筠与许晓轩历史照片、小萝卜头塑像、狱中五星红旗、《红岩》初版封面），仅用于阅读成果展示。