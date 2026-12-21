# Virtual Star Director｜虚拟明星导演

一个面向 AI 虚拟明星音乐视频创作的 Claude Agent Skill。输入歌词与人物/场景参考图，输出可执行的逐镜头分镜和图片、视频生成提示词。

## Skill 能力

### 两种创作模式

- **A｜世界巡回演唱会**：舞台、观众、灯光、舞美、演唱与现场互动。
- **B｜MV（一首歌一个故事）**：根据歌词建立人物、事件、情绪转折和结尾，融合剧情、演唱与空镜。

### 两种分镜输出模式

- **完整提示词模式**：逐镜输出完整图片生成提示词、视频生成提示词及导演细节。
- **精简导演脚本模式**：只输出镜头编号、时间码/时长、对应歌词、人物动作、表情与情绪、镜头设计（景别/机位/摄影机运动）。

### 核心硬规则

- 每个独立分镜必须为 **4–15 秒**，默认建议 6–10 秒。
- 人物不能全程站桩；每镜应设计有目的的动态动作，并交代起始状态、动作过程和结束状态。
- **第一个分镜 S01 只能使用中景或近景，严禁远景、大全景和全景。** 首镜必须快速建立人物视觉钩子，不得用纯空镜或无人环境铺垫。
- 有音频时按实际音频校准时间码；只有歌词时明确标记为估算。

## 安装

### Claude Code（推荐）

在 Linux/macOS 终端执行：

```bash
git clone --depth 1 --filter=blob:none --sparse \
  --branch feature/virtual-star-workflow \
  https://github.com/TheSongg/virtual-star-director.git

cd virtual-star-director
git sparse-checkout set skills/virtual-star-director

mkdir -p ~/.claude/skills/virtual-star-director
cp -a skills/virtual-star-director/. ~/.claude/skills/virtual-star-director/
```

也可以直接将 `skills/virtual-star-director/` 复制到目标项目的 `.claude/skills/virtual-star-director/`，作为项目级 Skill。

安装后重新启动 Claude Code 或开启新会话。可通过“使用 Virtual Star Director 技能”触发。

### Claude 网页版

1. 下载本仓库对应分支的 ZIP：
   [下载 Skill 源码 ZIP](https://github.com/TheSongg/virtual-star-director/archive/refs/heads/feature/virtual-star-workflow.zip)
2. 解压后，进入 `skills/virtual-star-director/`。
3. 将该目录单独压缩为 ZIP，确保 ZIP 内第一层就是 `virtual-star-director/`，其下直接包含 `SKILL.md`、`references/`、`scripts/` 和 `assets/`。
4. 在 Claude 的 Skills/Plugins 管理界面上传该 ZIP，并按界面提示启用 Skill。

## 使用流程

1. 激活 Skill 后先选择创作模式：世界巡回演唱会或 MV。
2. 选择完整提示词模式或精简导演脚本模式。
3. 提供完整歌词。
4. 上传虚拟明星人物参考照片（推荐）；可选上传舞台/场景参考图。
5. Skill 分析歌词和情绪结构，按歌曲内容拆分分镜并执行质量检查。

**音频不是必需项。** 没有音频时可先根据歌词创作，但时间码必须标注为估算；有音频时再按实际时长、节拍和歌词入点校准。

## 目录结构

```text
skills/virtual-star-director/
├── SKILL.md
├── references/
│   ├── hard-rules.md
│   └── relay.md
├── scripts/
│   └── gen_mv_prompts.py
└── assets/
    └── mv_prompt_template.txt
```

- `SKILL.md`：Skill 主说明、交互流程、创作模式和输出规范。
- `references/hard-rules.md`：两种模式通用的分镜与生成约束。
- `references/relay.md`：多段连续长镜的接力生成说明。
- `scripts/gen_mv_prompts.py`：可选 MiniMax H3 提示词导出脚本。
- `assets/mv_prompt_template.txt`：H3 演唱会提示词模板。

## H3 提示词导出脚本

世界巡回演唱会模式完成并确认分镜后，可将分镜整理为 cast/beats JSON，再使用 H3 模板导出：

```bash
cd skills/virtual-star-director

python scripts/gen_mv_prompts.py \
  --cast cast.json --beats beats.json --out ./prompts
```

脚本会校验每个生成片段的时长必须在 4–15 秒之间。它目前仍使用演唱会导出模板，不负责理解歌词或自动创作分镜；MV 故事模式的逐镜提示词由 Skill 直接生成。

## 版本与目录约定

本仓库采用标准 Agent Skill 包布局：每个 Skill 使用独立目录，且 `SKILL.md` 必须位于该目录根部。安装时复制整个 `skills/virtual-star-director/` 目录，不要只复制 `SKILL.md`。
