# Virtual Star Director｜虚拟明星导演

一个面向 AI 虚拟明星音乐视频创作的 Agent Skill，兼容 OpenAI Codex 和 Claude Code。输入歌词与人物/场景参考图，输出可执行的逐镜头分镜和图片、视频生成提示词。

## Skill 能力

### 三种创作模式

- **A｜世界巡回演唱会**：舞台、观众、灯光、舞美、演唱与现场互动。
- **B｜MV（一首歌一个故事）**：根据歌词建立人物、事件、情绪转折和结尾，融合剧情、演唱与空镜。
- **C｜深情演唱**：不以完整剧情或大型舞台为核心，专注歌手的沉浸式演唱。人物全程固定在同一位置并保持基本站姿/坐姿，不走动、不换位、不做大幅动作；只通过呼吸、眼神、眉眼、口型、轻微头部和手指动作表达情绪。
  - 电影化叙事：明确人物目标、阻碍、关键事件、转折、高潮和结尾；歌词与剧情因果融合，避免逐句配图和无意义镜头堆叠。
  - 情绪曲线设计：根据剧情与音乐安排克制、期待、冲突、失落、转折、高潮和释放，避免整首 MV 情绪平铺；逐镜标明情绪状态、强度及变化原因。

### 两种分镜输出模式

- **完整提示词模式**：逐镜输出完整图片生成提示词、视频生成提示词及导演细节。
- **精简导演脚本模式**：只输出镜头编号、时间码/时长、对应歌词、是否演唱、人物动作、表情与情绪、镜头设计（景别/机位/摄影机运动）。
- **独自深情演唱（单图图生视频）**：可作为轻量方案；只需提供一张图片，人物保持原有姿势和位置，以眼神、呼吸、微表情和自然口型呈现克制深情，不安排走动或大幅度动作。

### 核心硬规则

- 每个独立分镜必须为 **4–15 秒**，默认建议 6–10 秒。
- 人物不能全程站桩；每镜应设计有目的的动态动作，并交代起始状态、动作过程和结束状态。
- **第一个分镜 S01 只能使用中景或近景，严禁远景、大全景和全景。** 首镜必须快速建立人物视觉钩子，不得用纯空镜或无人环境铺垫。
- 每个分镜都必须明确标注“是否演唱：是/否”；演唱镜头需匹配歌词/音频口型，非演唱镜头不得无意义张嘴。
- MV 必须有符合剧情的情绪起伏：高潮前有累积，高潮后有释放或回落；每镜情绪变化须有触发原因，不能全片保持同一情绪强度。
- 深情演唱模式必须设计演唱情绪曲线与表演层次，避免全程同一表情、同一力度或机械对口型；但情绪变化只能通过微表情、呼吸、眼神、自然口型、轻微头部和手指动作表现，不得通过走位或大幅身体动作表现。
- 有音频时按实际音频校准时间码；只有歌词时明确标记为估算。

## 安装

### OpenAI Codex（推荐）

Codex 支持用户级和项目级 Skill。将 Skill 目录放入对应的 `.agents/skills/` 即可被发现。

**方式一：安装到当前用户（所有项目可用）**

Linux/macOS 终端执行：

```bash
git clone --depth 1 --filter=blob:none --sparse \
  --branch main \
  https://github.com/TheSongg/virtual-star-director.git

cd virtual-star-director
git sparse-checkout set skills/virtual-star-director

mkdir -p ~/.agents/skills/virtual-star-director
cp -a skills/virtual-star-director/. ~/.agents/skills/virtual-star-director/
```

**方式二：安装到指定项目（仅该项目可用）**

在目标项目的根目录执行，将 `/path/to/virtual-star-director` 替换为本仓库的本地路径：

```bash
mkdir -p .agents/skills/virtual-star-director
cp -a /path/to/virtual-star-director/skills/virtual-star-director/. \
  .agents/skills/virtual-star-director/
```

安装后，在 Codex CLI 或 IDE 扩展中输入 `/skills` 查看可用技能，也可以在任务中通过 `$virtual-star-director` 显式调用。Codex 通常会自动发现技能；如果列表未更新，请重启 Codex。

### Claude Code

在 Linux/macOS 终端执行：

```bash
git clone --depth 1 --filter=blob:none --sparse \
  --branch main \
  https://github.com/TheSongg/virtual-star-director.git

cd virtual-star-director
git sparse-checkout set skills/virtual-star-director

mkdir -p ~/.claude/skills/virtual-star-director
cp -a skills/virtual-star-director/. ~/.claude/skills/virtual-star-director/
```

也可以直接将 `skills/virtual-star-director/` 复制到目标项目的 `.claude/skills/virtual-star-director/`，作为项目级 Skill。安装后重新启动 Claude Code 或开启新会话。


## 更新 Skill

如果已经克隆过本仓库，无需重新安装。先进入本地仓库，拉取 `main` 分支的最新版本：

```bash
cd /path/to/virtual-star-director
git pull --ff-only origin main
```

将 `/path/to/virtual-star-director` 替换为本地仓库实际路径。拉取完成后，根据安装位置将新版 Skill 文件复制到对应目录。

### 更新 Codex 用户级 Skill

```bash
mkdir -p ~/.agents/skills/virtual-star-director
cp -a /path/to/virtual-star-director/skills/virtual-star-director/. \
  ~/.agents/skills/virtual-star-director/
```

### 更新 Claude Code 用户级 Skill

```bash
mkdir -p ~/.claude/skills/virtual-star-director
cp -a /path/to/virtual-star-director/skills/virtual-star-director/. \
  ~/.claude/skills/virtual-star-director/
```

### 更新项目级 Skill

如果安装在某个项目中，将目标路径替换为该项目对应的 Skill 目录：

- Codex：`.agents/skills/virtual-star-director/`
- Claude Code：`.claude/skills/virtual-star-director/`

例如，更新 Codex 项目级 Skill：

```bash
cp -a /path/to/virtual-star-director/skills/virtual-star-director/. \
  /path/to/your-project/.agents/skills/virtual-star-director/
```

更新后，重新启动 Codex 或 Claude Code，或开启新会话，以加载最新版本。以上命令只更新 Skill 安装目录，不会删除本地仓库中的其他文件。

## 使用流程

1. 激活 Skill 后先选择创作模式：世界巡回演唱会、MV 或深情演唱。
2. 选择完整提示词模式或精简导演脚本模式。
3. 提供完整歌词。
4. 上传虚拟明星人物参考照片（推荐）；可选上传舞台/场景参考图。
5. Skill 分析歌词和情绪结构，按歌曲内容拆分分镜并执行质量检查。

**音频不是必需项。** 没有音频时可先根据歌词创作，但时间码必须标注为估算；有音频时再按实际时长、节拍和歌词入点校准。 **但音频总时长必须在分镜规划前确认**；没有音频文件时询问用户预计时长。\n\n### 长视频 workflow 与 OOM 防护\n\n当前 H3/ComfyUI workflow 将项目内全部分镜写入同一时间轴。单镜 4–15 秒不代表整首长视频可一次生成；总时长过长可能导致显存 OOM。生成前必须确认目标机器、模型、分辨率和帧率配置下实测通过的单次 workflow 安全总时长，不得编造统一分钟数。超过实测上限时必须拆分为多个连续批次，分别生成后再拼接。当前 `build_h3_workflow.py` 尚未实现自动批次拆分，因此在批次导出能力完成前，不得用它导出并运行超出已验证安全时长的整首 workflow。

## 目录结构

```text
skills/virtual-star-director/
├── SKILL.md
├── references/
│   ├── hard-rules.md
│   ├── relay.md
│   └── prompt-standards/
│       ├── world-tour-concert.md
│       ├── music-video.md
│       └── emotional-vocal-performance.md
├── scripts/
│   ├── gen_mv_prompts.py
│   └── build_h3_workflow.py
└── assets/
    ├── mv_prompt_template.txt
    └── workflow_project_manifest.example.json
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


## Mode-specific English prompt standards

Each creative mode uses a dedicated prompt-generation specification; the three modes must not share a generic prompt template with only scene wording swapped. **All image-generation and video-generation prompts are English-only**, including section labels, subject definitions, shot descriptions, camera instructions, audio-sync instructions, and negative constraints. User interaction and creative discussion remain Chinese by default. Chinese lyrics and scene directions are interpreted first, then expressed as natural, precise English prompt instructions; source lyrics may remain in their original language when explicitly required for audio alignment.

Dedicated standards:

- [World Tour Concert](skills/virtual-star-director/references/prompt-standards/world-tour-concert.md)
- [Music Video / One Song One Story](skills/virtual-star-director/references/prompt-standards/music-video.md)
- [Emotional Vocal Performance](skills/virtual-star-director/references/prompt-standards/emotional-vocal-performance.md)

The selected mode's specification governs directing logic, shot construction, performance, camera language, environment, and negative constraints. Shared hard rules remain in `references/hard-rules.md`.


## ComfyUI H3 workflow templates

The repository provides two independent templates. The standard `mv.json` template uses the original finite-segment sampler. Its TimelinePlanner output resolution is set to **1088 × 1920**. The additional `mv_low_vram.json` template keeps the same model selections, LoRAs, timeline planner, and generation settings, but replaces the sampler/output path with `MiniMaxH3FiniteSegmentVideoSampler`, which decodes and archives one segment at a time before assembling the final video. It also uses **1088 × 1920**.

Use the standard template by default. To export a project with the low-memory graph, pass `--template ./mv_low_vram.json` to `build_h3_workflow.py`. The low-memory sampler reduces decoded-frame memory pressure; it does not guarantee that every resolution, duration, model combination, or GPU configuration will avoid OOM. Validate on the target machine before long renders. Both templates remain separate; changes to the low-memory template do not overwrite the standard template.

## Automatic H3 workflow export

After the storyboard is finalized, the Skill can package each music-video project into its own directory containing every shot document and a complete ComfyUI workflow:

```text
projects/<project-slug>/
├── README.md
├── project_manifest.json
├── workflow.json
└── shots/
    ├── S01.md
    ├── S02.md
    └── ...
```

The builder uses the root `mv.json` as the ComfyUI graph template. It preserves the nodes, links, model settings, sampler configuration, and LoRAs, then writes each final shot prompt into the matching MiniMaxH3TimelinePlanner segment in order.

### Generate a project

1. Prepare a manifest using [workflow_project_manifest.example.json](skills/virtual-star-director/assets/workflow_project_manifest.example.json).
2. Include the exact media metadata from the TimelineDirector upload library. Media file paths must be relative to ComfyUI/input and point to files that already exist there.
3. Add one shot entry per approved storyboard shot, including its final English prompt and continuous start/end timecodes.
4. Run:

```bash
python skills/virtual-star-director/scripts/build_h3_workflow.py \
  --manifest project_manifest.json \
  --out-root ./projects
```

By default, all images and audio supplied at project start are associated with every shot. A shot may override this by specifying `image_ids` or `audio_ids`; omitted means all media, while an explicit empty array means none. TimelineDirector currently allows up to 9 images and 3 audio references per segment. The builder validates this limit, timecode continuity, and the 4–15 second shot duration rule.

The generated workflow is a full ComfyUI graph, not just the nested timeline JSON. Each shot's final prompt is also saved as `shots/Sxx.md`. Existing project folders are not overwritten unless `--force` is explicitly supplied.

