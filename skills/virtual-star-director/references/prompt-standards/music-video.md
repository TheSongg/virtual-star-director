# Music Video — One Song One Story — English Prompt Generation Standard

## Purpose
Generate English prompts for a cinematic music video built around one coherent story. The video must function as a short film with causality, character intention, emotional development, and a resolved or intentionally open ending—not as a sequence of literal lyric illustrations.

## Required prompt sections
Use these English section labels for structured video prompts:
- `subject_definitions`: define the protagonist, supporting characters, locations, key objects, visual references, and audio reference.
- `summary`: summarize the story beat, character objective, conflict, emotional state, and visual approach of the shot.
- `retention_analysis`: preserve character identity, wardrobe, props, geography, time of day, lighting direction, and continuity with adjacent shots.
- `detailed_description`: describe the shot's dramatic action with a clear beginning, development, and ending; specify blocking, expression, camera framing, and camera movement.
- `overall_soundscape`: describe relevant environmental and diegetic sound only when needed.
- `non_diegetic_music`: refer to the supplied song as the timing and emotional reference; do not invent an additional score unless requested.

## Story-first directing rules
1. Establish the protagonist's concrete objective, inner need, obstacle, triggering event, key choice, and outcome before writing shot prompts.
2. Map lyric sections to dramatic functions. Lyrics may be expressed through metaphor, contrast, action, or visual motifs; do not illustrate every line literally.
3. Every narrative shot must advance action, reveal information, alter a relationship, show a choice or consequence, or deepen a motivated emotional beat.
4. Give important props a clear origin, purpose, and continuity. Do not introduce symbolic objects without a story function.
5. Distinguish diegetic singing from non-diegetic performance. A character should sing on camera only when the story or emotional design calls for it.
6. Build a visible emotional curve: restraint, anticipation, pressure, setback, revelation or decision, climax, and release/aftermath as appropriate. Every major emotional change needs a trigger.
7. Repeated choruses may echo visual motifs, but must show a changed consequence, relationship, action, or emotional intensity.
8. Use establishing wides and empty environments only when they serve the story. The first shot must be medium or close-up under the global retention rule.
9. Maintain screen direction, geography, wardrobe, prop state, weather, and time continuity across adjacent shots. Explain intentional time shifts through visual language.
10. Describe actions as executable movement with clear start state, path, interaction, and end state. Avoid teleportation, unexplained pose changes, and unrelated action stacking.

## Camera and visual language
Choose framing and camera movement according to dramatic purpose: locked framing for tension, slow push-in for realization, lateral tracking for pursuit or transition, handheld movement only when motivated, and wide compositions when spatial context matters. Each shot must have one dominant visual idea.

## Audio and lip-sync
State explicitly whether the protagonist is singing in each shot. When singing, synchronize natural mouth and jaw movement to the supplied vocal. During non-singing story action, instrumental passages, or pauses, avoid meaningless mouth movement. Preserve exact source lyrics only when needed for alignment; all prompt instructions remain English.

## Negative constraints
No disconnected montage, arbitrary scene changes, unexplained supporting characters, random symbolic props, inconsistent wardrobe or geography, melodramatic expressions without motivation, subtitles, captions, watermarks, logos, or decorative text. Do not force every chorus into the same repeated shot.

## Output quality gate
Confirm that the story is understandable without explanatory captions; every shot has a narrative or emotional purpose; emotional changes are motivated; continuity is preserved; and the entire generation prompt is English apart from exact source lyrics explicitly retained for synchronization.

## Mandatory MiniMax H3 Ref2VA structure

This document defines mode-specific directing content, not an alternative prompt schema. Every complete H3 generation prompt must use exactly these six top-level sections, in this order:

1. `subject_definitions`
2. `summary`
3. `retention_analysis`
4. `detailed_description`
5. `overall_soundscape`
6. `non_diegetic_music`

Do not add mode-specific top-level sections. Place all concert, narrative, singing, emotion, blocking, continuity and negative constraints inside the relevant official section. Use only the official `<Subject N>`, `<Picture N>`, `<Video N>`, and `<Audio N>` labels and the relationship markers defined by MiniMax. `summary` must begin with the applicable bracketed task-type prefix. `detailed_description` must describe the visible and audible timeline shot by shot; lyrics/dialogue use `<d>[Language] ...</d>` and preserve their exact source language. Keep ambience in `overall_soundscape` and audience-only score in `non_diegetic_music`.

The mode-specific rules in this file remain mandatory, but they must be expressed inside the six official sections rather than by inventing additional fields. See the [official Full-Reference / Ref2VA guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md) and [base T2VA / I2VA / FL2VA / L2VA guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md).
