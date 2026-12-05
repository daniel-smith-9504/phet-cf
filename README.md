# PhET 离线模拟库

![导航页预览](preview.png)

PhET（University of Colorado Boulder）官方 **HTML5 互动模拟** 的完整离线镜像，含 128 个模拟动画和一个统一的中文导航页。下载后不需要联网，双击启动即可在浏览器里给学生演示或自己操作。

## 快速开始

```bash
python start.py
```

脚本会启动一个本地静态服务器并自动打开浏览器（默认 <http://127.0.0.1:8000/index.html>，端口被占用时自动顺延）。

- Windows：双击 `启动.bat`
- macOS / Linux：`./start.sh`，或直接运行 `python3 start.py`
- 指定端口：`python start.py -p 9000`
- 不自动开浏览器：`python start.py --no-browser`

> 直接双击 `index.html` 也能浏览导航页（数据已内嵌），但用 `start.py` 启动更稳妥，浏览器对本地文件的限制更少。

## 目录结构

```
phet-offline/
├── index.html            # 统一导航页（搜索 / 学科 / 学段 / 收藏 / 随机打开）
├── start.py              # 本地静态服务启动器
├── 启动.bat / start.sh   # 双击启动脚本
├── manifest.json         # 128 个模拟的标题、简介、学科、学段等元数据
├── download.py           # 重新下载 / 补下载（支持断点续传）
├── build_manifest.py     # 从 PhET 元数据接口重建清单
├── build_index.py        # 把清单注入模板生成 index.html
├── ui/index.template.html
├── assets/thumbs/        # 600px 缩略图
└── sims/<名称>/           # 每个模拟一个单文件 HTML，内含全部图片与音效
```

## 收录范围

| 学科 | 数量 |
|---|---|
| 物理 | 73 |
| 数学与统计 | 51 |
| 化学 | 43 |
| 地球与空间 | 19 |
| 生物 | 8 |

合计 **128 个 HTML5 模拟**，约 **370 MB**（一个模拟一文件，图片、声音、字符串全部内嵌，因此可以单文件拷走）。

## 语言说明

- 106 个模拟自带官方简体中文界面（`*_zh_CN.html`）
- 22 个模拟 PhET 官方尚未提供中文版，本站已对其**界面文案**做了汉化（见下节），导航页卡片标「界面汉化」

不含旧版 Java 模拟（`*.jar` 与需 CheerpJ 的条目），这些在离线环境下需要额外运行时，不稳定。

## 22 个模拟的界面汉化

这 22 个模拟原本只有英文界面。汉化方式是在每个 `*_en.html` 中、PhET 字符串表赋值语句之前注入一小段 JS：用 `Object.defineProperty` 拦截 `phet.chipper.strings`，在字符串表写入时按键名替换为中文，因此模拟启动即为中文界面，不改动任何图形、物理模型和交互逻辑。

- 词条来源：优先采用 PhET 官方 106 个中文模拟里已有的译法（键名或英文原文匹配，约 1 800 条），其余为人工/机器辅助翻译后人工校正
- 专有名词保持与官方中文版一致，如「势阱」「叠加态」「本征态」「布洛赫球」「逸出功」；单位符号（N、kg、L、eV、fs、nm 等）与元素符号保留原文
- 菜单、帮助与无障碍朗读文本未全部翻译，个别系统级提示仍为英文
- 若日后 PhET 发布官方中文版，删除对应注入段落即可恢复英文原版（也可从仓库历史或官网重新下载原始文件）

## 导航页功能

- 中文/英文关键词即时搜索（支持多词，如 `电路 直流`）
- 按学科、学段（小学 / 初中 / 高中 / 大学）筛选
- 收藏夹（保存在浏览器 localStorage），只看收藏
- 随机打开一个模拟，适合课堂抽题
- 快捷键 `/` 聚焦搜索、`Esc` 清空

## 更新或补齐

```bash
python build_manifest.py   # 拉取最新的 PhET 元数据（需要联网）
python download.py         # 只下载缺失的文件
python build_index.py      # 重新生成导航页
```

翻译文案存放在 `translations.json`，改完执行 `python apply_translations.py && python build_index.py` 即可生效。

`download.py 某个名称` 可只下载单个模拟，例如 `python download.py pendulum-lab`。

## 版权

模拟内容版权归 [PhET Interactive Simulations](https://phet.colorado.edu)、University of Colorado Boulder 所有，依据 CC BY 4.0 / CC BY-NC 4.0 许可免费用于教学，**请勿用于商业用途**。本离线包仅做镜像与整理，未修改模拟内容。
