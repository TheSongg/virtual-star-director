# Emotional Vocal Performance — English Prompt Generation Standard

## Purpose
Generate English prompts centered on an emotionally convincing vocal performance. The performer and the act of singing are the primary subject. A complete plot, large concert stage, audience, dancers, or elaborate production design is not required.

## Required prompt sections
Use these English section labels for structured video prompts:
- `subject_definitions`: define the performer, the performance environment, the visual reference, and the supplied vocal reference.
- `summary`: describe the emotional intention, shot duration, opening and ending composition, performance progression, and camera movement.
- `retention_analysis`: lock facial identity, body proportions, hairstyle, wardrobe, accessories, environment geometry, lighting, and spatial relationships.
- `detailed_description`: describe natural singing articulation, breath, eye focus, facial micro-expression, gestures, body movement, and camera behavior as a continuous performance.
- `overall_soundscape`: use only when meaningful environmental sound is required; otherwise state `N/A`.
- `non_diegetic_music`: use the supplied song/audio as the timing reference; do not add an unrelated music layer.

## Performance directing rules
1. Define the singer's emotional point of view: whom or what the song is addressed to, what the performer is feeling, and what changes during the passage.
2. Build a performance curve with restrained, deepening, releasing, and settling phases as appropriate to the song. Avoid a uniform expression or intensity throughout.
3. Translate emotion into visible behavior through restrained micro-actions: eye focus, eyelid movement, brow tension, jaw and lip articulation, breathing, tiny head movements, and minimal finger or hand movements. Keep the performer's position and basic pose fixed.
4. Natural singing takes priority over exaggerated acting. Avoid theatrical crying, constant smiling, repeated head turns, or mechanical lip movement.
5. Give each shot a distinct emotional intention and a clear beginning, subtle progression, and ending state. The singer must remain anchored to the exact same spot and maintain the same seated or standing pose across every shot. Do not use body translation or repositioning to create variation.
6. Choose an environment that supports the vocal mood: a quiet interior, window-side setting, intimate stage, rehearsal room, studio, or understated outdoor location. Do not add a full concert production unless requested.
7. Maintain one uninterrupted close-up for the entire Emotional Vocal Performance sequence. Keep the singer's face as the dominant subject in identical close-up framing from the first frame to the last. No cuts, shot changes, angle changes, camera-position changes, insert shots, hand/microphone details, environmental cutaways, medium shots, wide shots, or long shots. Storyboard shot boundaries are timing labels only and must not become visual edits.
8. Keep the camera locked in the same position and angle. At most, allow an extremely slow, subtle push-in that never changes the close-up into a wider or different shot. Never pull back, widen the framing, zoom out, or reframe. Express all visual variation through subtle facial expressions, eye focus, breathing, natural lip-sync, and tiny head movements.
9. Props and performance equipment are optional and scene-dependent. Preserve what is visible in the reference; do not introduce new handheld objects or force a microphone into a scene where it is absent.
10. Fixed-position rule applies to the entire Emotional Vocal Performance mode, not only the single-image variant. Preserve the same spatial anchor and basic seated/standing pose throughout all shots. Absolutely no walking, steps, approaching/receding, lateral movement, position changes, sitting down/standing up, body turns, dancing, pronounced leaning, swaying, or large gestures. Allow only subtle emotion-driven breathing, blinking, eye movement, micro-expressions, natural lip-sync, tiny head movements, and minimal finger/hand movements. For a single-image variant, additionally preserve the source framing and composition.

## Audio and lip-sync
- Use the supplied vocal audio as the authority for identifiable vocal articulation, phrasing, pauses, and breaths.
- Synchronize mouth and jaw movement only where vocals are audible and identifiable.
- During pauses and instrumental sections, let the lips rest naturally closed or relaxed; do not invent singing.
- Do not add lyrics, subtitles, captions, or transcribed background writing.

## Negative constraints
No cuts, no shot changes, no angle changes, no camera-position changes, no insert shots, no environmental cutaways, no medium shots, no wide shots, no long shots, no zooming out, no pulling back, no widening the frame, no walking, no steps, no position changes, no body translation, no sitting down or standing up, no turning away, no dancing, no pronounced leaning or swaying, no large gestures, no forced microphone, no unrequested handheld props, no unnecessary additional characters, no sudden wardrobe or environment changes, no exaggerated crying, no continuous meaningless mouth movement, no subtitles, captions, watermarks, logos, or graphic overlays.

## Output quality gate
Confirm that the performer remains visually consistent and anchored to the same position and basic pose across all shots; only subtle emotion-driven micro-actions occur; no walking or body repositioning is present; emotion changes are motivated by lyrics or music; lip-sync follows the supplied audio; the single-image variant preserves the source composition; and every generation instruction is written in English.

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
