# Virtual Star Director｜虚拟明星导演

面向 AI 虚拟歌手的 Agent Skill，兼容 **OpenAI Codex** 和 **Claude Code**。根据歌词、人物参考图和场景素材，设计可执行的音乐视频分镜，并生成英文视频生成提示词。

## 创作模式

- **世界巡回演唱会**：舞台、灯光、观众、现场互动与演唱表演。
- **MV（一首歌一个故事）**：围绕歌词构建完整叙事、人物行动、情绪转折与结尾。
- **深情演唱**：人物固定站位或坐姿，以眼神、呼吸、微表情和细微动作表达情绪；不走动、不换位、不做大幅动作。支持单图图生视频。

分镜支持两种输出方式：**完整视频提示词**，或**精简导演脚本**（动作、表情、情绪与镜头设计）。

## 核心规则

- 每个生成分镜 **4–15 秒（含重叠区）**，相邻分镜必须重叠 **5 帧（24 FPS 下约 0.2083 秒）**。
- 全项目帧率固定 **24 FPS**；相邻分镜共享 5 帧（24 FPS 下约 0.2083 秒）源时间区间。
- H3 原生 continuation 不支持任意帧数 overlap，因此使用 TimelineDirector 的分镜时间轴组织全部分镜。**Skill 只输出一个包含全部分镜的 `workflow.json`，不拆分逐镜 workflow，也不参与 ComfyUI 执行。最终裁帧数量、每段保留范围和成片合并由 ComfyUI H3 Long Video / H3LVUnified 控制器决定**。H3 生成长度按 `5 + 17*n` 帧对齐。
- 首镜 S01 必须是中景或近景，不得以远景、空镜开场。
- 每镜标注“是否演唱：是/否”；演唱镜头匹配歌词和口型。
- 人物表演应有目的和变化，避免重复僵硬姿势；深情演唱模式遵循固定位置与小幅动作规则。
- MV 和深情演唱都要设计合理的情绪曲线，避免全程情绪平铺。
- 所有视频生成提示词均使用英文；不生成图片生成提示词。
- 三种模式分别使用独立导演模板，但最终提示词严格采用 MiniMax H3 官方 Ref2VA 六段结构：`subject_definitions`、`summary`、`retention_analysis`、`detailed_description`、`overall_soundscape`、`non_diegetic_music`。
- 参考标签使用官方 `<Subject N>`、`<Picture N>`、`<Video N>`、`<Audio N>` 规则；图片身份参考不得误当作首帧，歌词/对白按 `<d>` 规范保留原文。
- 官方规范：[Full-Reference / Ref2VA](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md) · [Base T2VA / I2VA / FL2VA / L2VA](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md)
- 正式规划前确认音频总时长；没有音频文件时询问预计时长，并将时间码标记为估算。

## 安装

### OpenAI Codex

用户级安装：

```bash
git clone --depth 1 --filter=blob:none --sparse --branch main \
  https://github.com/TheSongg/virtual-star-director.git
cd virtual-star-director
git sparse-checkout set skills/virtual-star-director
mkdir -p ~/.agents/skills/virtual-star-director
cp -a skills/virtual-star-director/. ~/.agents/skills/virtual-star-director/
```

项目级安装：将整个 `skills/virtual-star-director/` 目录复制到目标项目的 `.agents/skills/virtual-star-director/`。

在 Codex 中输入 `/skills` 查看技能，使用 `$virtual-star-director` 显式调用。

### Claude Code

用户级安装：

```bash
git clone --depth 1 --filter=blob:none --sparse --branch main \
  https://github.com/TheSongg/virtual-star-director.git
cd virtual-star-director
git sparse-checkout set skills/virtual-star-director
mkdir -p ~/.claude/skills/virtual-star-director
cp -a skills/virtual-star-director/. ~/.claude/skills/virtual-star-director/
```

项目级安装：将整个 `skills/virtual-star-director/` 目录复制到目标项目的 `.claude/skills/virtual-star-director/`。

**H3 模板和打包脚本已包含在 Skill 目录中**，安装 Skill 时会一并复制，无需单独下载仓库根目录的 `mv.json` 或 `mv_low_vram.json`。安装或更新后，重启工具或开启新会话。

## 更新 Skill

在本地仓库目录执行：

```bash
git pull --ff-only origin main
```

将新版目录覆盖复制到实际安装位置：

```bash
# Codex 用户级
cp -a skills/virtual-star-director/. ~/.agents/skills/virtual-star-director/

# Claude Code 用户级
cp -a skills/virtual-star-director/. ~/.claude/skills/virtual-star-director/
```

项目级安装同样将目标路径替换为项目中的 `.agents/skills/virtual-star-director/` 或 `.claude/skills/virtual-star-director/`。

## MiniMax H3 / ComfyUI

Skill 内置两个独立工作流模板，均使用 **1088 × 1920** 分辨率：

- `assets/templates/mv.json`：标准模板，默认使用。
- `assets/templates/mv_low_vram.json`：低显存模板，使用 `MiniMaxH3FiniteSegmentVideoSampler` 逐段解码和输出，降低解码帧缓存压力。

低显存模板不保证消除所有 OOM；模型加载和采样阶段仍可能超出显存。请先在目标 GPU、模型和参数配置下验证。

### 长视频与显存限制

自动打包器将整首歌曲的所有分镜写入**一个** ComfyUI workflow 的 TimelineDirector 时间轴，不导出逐镜 JSON 或多个 workflow 批次。所有分镜按批准的 S01、S02……顺序写入 `segmentConfig.segments`，保留各自的提示词、素材引用和绝对源时间帧范围。Skill 不改变模板节点依赖或执行顺序，也不提交、启动、监控或调度 ComfyUI 任务。

单镜仍受 GPU 显存、模型、分辨率和采样参数影响；整条 workflow 的显存占用必须在目标机器上实测，不能保证任意长度歌曲都能一次生成。H3 片段长度必须符合 `5 + 17*n` 帧网格；在 4–15 秒范围内可用长度为 107–345 帧（约 4.458–14.375 秒）。打包器会向上对齐请求时长，并确保生成窗口覆盖确认的歌曲总时长；它不计算最终裁帧数。最终 `edit_start_frame`、`edit_frames`、每段保留范围和成片合并由 ComfyUI H3 Long Video / H3LVUnified 控制器负责。共享重叠区只保证时间/动作描述对应，不保证独立采样结果像素逐帧一致；最终剪辑前必须在 ComfyUI 中检查接缝。

### 自动生成单一 ComfyUI workflow

准备项目清单，参考 `skills/virtual-star-director/assets/workflow_project_manifest.example.json`。在仓库根目录执行：

```bash
python skills/virtual-star-director/scripts/build_h3_workflow.py \
  --manifest project_manifest.json \
  --out-root ./projects
```

默认自动使用 Skill 内置的标准模板。选择低显存模板：

```bash
python skills/virtual-star-director/scripts/build_h3_workflow.py \
  --manifest project_manifest.json \
  --out-root ./projects \
  --template low-vram
```

也可以通过 `--template /path/to/custom.json` 指定自定义工作流模板。

脚本只生成一个 `workflow.json`，其中包含全部分镜的 TimelineDirector segment 配置，分镜顺序与输入清单一致。项目目录只包含 README 和这一个 workflow JSON，不会额外导出 `workflows/Sxx.json`、`project_manifest.json` 或 `comfyui_handoff.json`。相邻分镜生成窗口严格共享 5 帧（约 0.2083 秒），脚本按 H3 的 `5 + 17*n` 帧规则向上对齐每个生成片段。素材路径必须是 ComfyUI `input/` 下已存在文件的相对路径，并使用 TimelineDirector 素材库中的准确 ID；默认不覆盖已有项目，需覆盖时显式添加 `--force`。每条完整提示词必须且只能包含一次 `{{OVERLAP_HANDLE_INSTRUCTION}}`；打包器会在 H3 帧数对齐后自动替换为该镜头准确的共享源时间码与帧范围，不生成裁帧命令。

### ComfyUI 最终裁帧与合并

将唯一的 `workflow.json` 导入 ComfyUI，执行完整时间轴后，使用 ComfyUI 的 H3 Long Video / `H3LVUnified` 项目控制器完成最终编辑和合并。控制器负责设置或计算 `edit_start_frame`、`edit_frames`，决定每段视频的保留范围、实际裁帧数量和最终输出帧数，并完成拼接与原曲音频合成。Skill 不生成 `merge_plan.json`，不提供独立 FFmpeg 合并脚本，也不把 12 帧共享区间当作固定删除数量。

ComfyUI 项目控制器：[ComfyUI-H3-LongVideo](https://github.com/Zzz1phyrf/ComfyUI-H3-LongVideo)。最终合并前需在 ComfyUI 预览并检查相邻分镜接缝。

运行打包器单元测试：

```bash
python -m unittest discover -s skills/virtual-star-director/scripts -p 'test_*.py' -v
```

测试覆盖 H3 帧数对齐、相邻镜头 5 帧 H3 对齐共享区间、错误重叠拒绝、单一 workflow 的分镜顺序与完整性、提示词占位符替换及 ComfyUI 裁帧职责边界。

## 项目结构

```text
skills/virtual-star-director/
├── SKILL.md
├── assets/
│   ├── templates/
│   │   ├── mv.json
│   │   └── mv_low_vram.json
│   ├── concert_prompt_template.txt
│   ├── mv_prompt_template.txt
│   ├── emotional_vocal_prompt_template.txt
│   └── workflow_project_manifest.example.json
├── references/
│   ├── hard-rules.md
│   ├── relay.md
│   └── prompt-standards/
└── scripts/
    ├── gen_mv_prompts.py
    └── build_h3_workflow.py
```

`scripts/gen_mv_prompts.py` 仍是旧版数据结构工具，尚未迁移 Ref2VA；为防止生成不完整提示词，当前会对未填充占位符报错，不应用于导出新模板。请使用 Skill 的逐镜提示词流程。

具体交互流程、各模式提示词规范和硬性约束以 `SKILL.md` 及其 references 为准。安装时请复制整个 `skills/virtual-star-director/` 目录，不要只复制 `SKILL.md`。
