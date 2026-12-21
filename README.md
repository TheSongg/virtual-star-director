# Virtual Star Director｜虚拟明星导演

一个面向 AI 虚拟明星音乐视频创作的 Skill。输入歌词与人物/场景参考图，输出可执行的逐镜头分镜和图片、视频生成提示词。

## 两种创作模式

- **A｜世界巡回演唱会**：舞台、观众、灯光、舞美、演唱与现场互动。
- **B｜MV（一首歌一个故事）**：根据歌词建立人物、事件、情绪转折和结尾，融合剧情、演唱与空镜。

## 使用流程

1. 激活 Skill 后先选择模式。
2. 提供完整歌词。
3. 上传虚拟明星人物参考照片；可选上传舞台/场景参考图。
4. 分析歌词和情绪结构，按歌曲内容拆分分镜。
5. 输出分镜表及每镜图片生成提示词、视频生成提示词。

## 分镜时长

每个独立分镜必须为 **4–15 秒**，默认建议 6–10 秒。时间码以音频实际时长为准；只有歌词时需明确标注估算时间，待音频校准。

## 目录

- `mv-prompt-generate/SKILL.md`：Skill 主说明与交互工作流
- `mv-prompt-generate/references/hard-rules.md`：两种模式的分镜与生成约束
- `mv-prompt-generate/references/relay.md`：连续片段接力生成说明
- `mv-prompt-generate/scripts/gen_mv_prompts.py`：可选 MiniMax H3 提示词导出脚本
- `mv-prompt-generate/assets/`：提示词模板与示例素材

## H3 提示词导出脚本

世界巡回演唱会模式完成并确认分镜后，可将分镜整理为 cast/beats JSON，再使用当前 MiniMax H3 演唱会模板导出：

```bash
python mv-prompt-generate/scripts/gen_mv_prompts.py \
  --cast cast.json --beats beats.json --out ./prompts
```

脚本现在会校验每个生成片段的时长必须在 4–15 秒之间。它目前仍使用演唱会导出模板，不负责理解歌词或自动创作分镜；MV 故事模式的逐镜提示词由 Skill 直接生成，后续可再增加独立的故事 MV 导出模板。
