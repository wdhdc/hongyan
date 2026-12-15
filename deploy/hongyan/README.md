# 红岩记忆（加密传输包）

《红岩》阅读序列化成果（五部分：红岩之魂、章回脉络、群英档案、遗物与现场、封面与精神），其中章节细读只取原著前五章。整包使用 **AES-256-GCM** 加密，密码由制作者另发。

## 文件

- `data.enc` —— 密文（内含 6 个文件：交互演示 HTML、PPT、纪念册 DOCX、讲解稿 DOCX、封面 PNG、说明 README）
- `meta.json` —— 算法参数：PBKDF2-HMAC-SHA256、310000 次迭代、salt、iv、明文 SHA-256
- `decrypt.py` —— 本地解密脚本

## 解密

在线：打开 `https://wdhdc.github.io/download.html`，输入密码，浏览器内解密并下载 zip（密码不上传）。

离线：

```bash
pip install cryptography
python decrypt.py data.enc "密码"
```

约束：附加认证数据（AAD）为 `hongyan5`，密钥长度 32 字节，nonce 12 字节，GCM tag 128 位。
