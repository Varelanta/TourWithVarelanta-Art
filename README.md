# Tour with Varelanta · 美术制作手记

**《和瓦列朗塔一起旅行！》　策划与美术方向　[Varelanta](https://github.com/Varelanta)**

一张塔罗牌缩到手机手牌那么大，闪电和王冠还能不能分清？站上在亚的悬崖，风吹过草地的时候，石桥该不该跟着亮起来？

这两篇手记记录画面为什么改、改了哪里，以及怎样在 Godot 中实现。图版来自静态素材和矢量绘图定义，保留各自的构图。完整原图、游戏工程和制作记录由项目留存。

## 01　塔罗牌

[从高塔到整副牌](Tarot/Process.md)　·　[逐牌索引](Tarot/Index.csv)

每组左侧是 Gemini 协作阶段的内置矢量图案，右侧是后续绘画试稿。图版序号按阅读顺序排列，与牌上的罗马数字分开计算。

[![36 组塔罗牌图案对照，依次为大阿卡纳、衍生牌、变化和牌背](Tarot/Plates.jpg)](Tarot/Plates.jpg)

## 02　在亚的风

[从两幅原画到一处悬崖](Zeya/Process.md)　·　[崖缘、河道与桥位坐标](Zeya/Geometry.json)

左图留下旅人脚下的岩石和头顶的云，右图提供 Gemini 协作阶段绘制的河谷。圆环标出三座石桥。游戏里天色变了，河面、林海、草尖、衣角和村里的灯也跟着变。

[![午后悬崖和河谷两幅静态原画缩印，三座桥由远及近](Zeya/Layers.jpg)](Zeya/Layers.jpg)

## 制作与核对

Varelanta 提出世界设定、牌面题材和演出需求，选稿并决定修改方向。[Gemini](https://gemini.google.com/) 协助矢量牌画、河谷原画、分层和悬崖原型。[ChatGPT](https://chatgpt.com/) 与 [Codex](https://openai.com/codex/) 协助绘画试稿、版式试验、动态合成、核对及手记整理。实时画面由 [Godot](https://godotengine.org/) 驱动。分工按制作阶段记录，单个文件可能经过多轮协作。

[源文件清单](Evidence/Sources.csv) 记录 67 份设定、原画、牌框与工程文件的相对路径、字节数和 SHA-256。另有 36 组图案、提示词及 34 份调色试稿的摘要收在逐牌索引。公开图版经过缩印排版，各自的校验值见 [SHA256SUMS](Evidence/SHA256SUMS)。

下载这一版本后，可在仓库根目录用 Python 3.9 或更新版本运行下列命令。只用标准库，无需安装游戏。

```sh
python Evidence/Verify.py
```

[核对脚本](Evidence/Verify.py) 会检查公开文件、逐牌索引和三座桥的遮罩样点。持有对应工程的人可追加 `--project "工程根目录"`，对照原始文件、试绘提示词与内嵌调色图。矢量字符串的复算方法见[塔罗牌手记](Tarot/Process.md#如何核对)。

© 2026 Varelanta　·　[权利声明与公开范围](RIGHTS.md)
