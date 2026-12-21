---
name: mv-prompt-generator
description: 把人物设定、场地设定与音频分段（或接力分段时长）套成可直接喂给 MiniMax H3 的英文演唱会 MV 提示词，输出 subject_definitions / summary / reference_usage / retention_analysis / band_locking / detailed_description / overall_soundscape / non_diegetic_music 八段结构，自动计算逐拍时间码、自动注入 no_vocal、MIC LAW 与接力 CONTINUITY 条款。用于：演唱会/乐队 MV 的分段提示词批量生成、按参考图（主唱人设图 + 乐队合影 + 舞台实拍）+ 音频出片、把一首歌拆成 12/13/12/10 秒的接力续拍、改某一拍后重算时间码、检查提示词是否违反九条硬规则。
---

# 演唱会 MV 提示词生成器（H3）

一次把「人 + 场 + 音频」变成 N 段英文提示词，每段可直接投喂 MiniMax H3。产出不是文案，是能过人工验收的结构化指令。

## 输入三件

1. **人物**：主唱 + 1–3 位乐手 + 场地。有参考图就写清每张图「只取什么、禁抄什么」。
2. **场景**：舞台结构、光束来向与色温、雾、背景材质（大屏只允许抽象纹理）。
3. **音频**：分段 json（段号、起止秒、时长），或接力模式下的各段目标时长；以及哪几秒有人声。

缺人设就先按「女声摇滚现场」出占位版并明说，等图再替换；缺音频就用 beats 里的 `dur`，别自己编段长。

## 三步用法

第 1 步，写 cast.json：`lead`、`band[]`、`venue` 三项必填。人物 `desc` 按参考图逐项写实物（发型、妆容、首饰、上衣材质与纹样、袖子、腰带、裙剪裁与开叉、腿环、靴型），不写「华丽/性感」这类形容词；`venue.desc` 只写结构+光+雾，并声明大屏无可读内容。可选顶层字段：`screen_object`、`subject_in_frame`、`first_frame`、`mic_law`（默认 true，无手持麦设 false）。

第 2 步，写 beats.json：每段 `index`（与 segments.json 的 clips index 对齐）、`type`、`vocals`、`duration`、`summary`、`beats[]`。每拍 2–3 秒，只写「机位 + 景别 + 主体动作 + 背景光」。机位与运镜按用户自己的写法填，不要套模板句。

第 3 步，生成：

```bash
python scripts/gen_mv_prompts.py --cast cast.json --beats beats.json --out ../prompts
python scripts/gen_mv_prompts.py --cast cast.json --beats beats.json \
    --segments segments.json --prefix mv_prompt
python scripts/gen_mv_prompts.py --cast cast.json --beats beats.json \
    --relay-part 3 --relay-total 4 --out ../prompts/relay
```

| 参数 | 说明 |
|---|---|
| `--cast` / `--beats` | 必填，人物场景 / 分段节拍 |
| `--segments` | 可选，音频分段 json；给了就用真实段长，覆盖 beats 的 `duration` |
| `--template` | 默认 `assets/mv_prompt_template.txt` |
| `--out` / `--prefix` | 输出目录 / 文件名前缀，产物为 `<prefix>_NN.txt` |
| `--relay-part` / `--relay-total` | 接力模式：注入 CONTINUITY 条款，详见 `references/relay.md` |

脚本行为：段长优先 `duration` → `segments.json` 真实时长 → 各拍 `dur` 之和；拍长之和与段长不符时按比例缩放，最后一拍精确收在段长；第 2 拍起自动加 `HARD CUT.`；`vocals:false` 自动注入 `no_vocal` 并关闭 MIC LAW；`mic_law:true` 自动注入 MIC LAW；没有 `references` 时自动删掉 `reference_usage` 空段（`retention_analysis` 由人物描述兜底生成，保留）。

## 九条硬规则

只有主唱张嘴；只准近景特写（最宽到锁骨、永不后拉）；每拍一个人（同框一近一远、远者全虚）；不许空镜；禁一切文字；额头干净；不做嘴部微距；乐器镜只出一只手、琴颈笔直；每拍硬切换机位换光型。

完整清单、三种段型写法、参考图脏东西对照表和交付自查表在 `references/hard-rules.md`，写或改 `summary`、`vocals`、参考图条款前先读。

## 段型与开关

- `LEAD VOCAL SEGMENT`：允许眼唇、呼吸、气口、肩线起伏，嘴唇可微张到口型但不做微距。
- `INSTRUMENTAL OUTRO SEGMENT`：`vocals` 设 false，脚本注入闭嘴条款；收场也只允许她在暗处，不切空台。
- `BAND ROLL-CALL SEGMENT`：每条交代都是特写（鼓棒压鼓皮、单指拨弦、乐手脸），结尾硬切到主唱开口。

## 接力续拍

把一段演唱拆成多段依次生成时，每段只在 beats 里写自己的 `duration`，脚本按 `--relay-part` 注入「首帧接上一段末帧、同一服化道与光束、无重置」。拆法、时间分配和音画对齐方法见 `references/relay.md`。

## 交付前自查

1. 时间码逐拍累加、末拍等于段长；拍内没有形容词堆砌。
2. 伴奏段 `vocals` 为 false 且文中出现 `no_vocal`。
3. 没有空镜、全身、舞台全景，没有第二个人进入主体位置。
4. 没有任何可读文字；大屏只留抽象纹理；额头无汗无湿发。
5. 乐器段只有一只手，琴颈笔直；参考图禁抄清单逐条点名。

## 常见返工点

- 不点名参考图里的字样与道具，模型会把 "NOVA"、"DIVA"、皇冠、观众原样抄进画面。
- `subject_in_frame` 写成 the band，会诱发全景；必须写 `<S1>` 或 the singer。
- 段长写成向上取整（11.98 → 12），越往后音画越飘；用真实时长。
- 无唱段忘了 `vocals:false`，嘴还在动。
