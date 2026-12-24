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
3. Translate emotion into visible behavior: eye focus, eyelid movement, brow tension, jaw and lip articulation, breathing, posture, hand gestures, and subtle weight shifts.
4. Natural singing takes priority over exaggerated acting. Avoid theatrical crying, constant smiling, repeated head turns, or mechanical lip movement.
5. Give each shot a distinct performance intention and a clear beginning, movement progression, and ending state. Movement may be restrained; it must still feel alive and purposeful.
6. Choose an environment that supports the vocal mood: a quiet interior, window-side setting, intimate stage, rehearsal room, studio, or understated outdoor location. Do not add a full concert production unless requested.
7. Use medium shots, close-ups, and facial details as the primary visual language. The first shot must be medium or close-up under the global retention rule.
8. Camera movement should support the emotion: a gentle push-in for intimacy, a restrained pullback for release, subtle lateral tracking for spatial transition, or a stable frame for a deliberate emotional pause.
9. Props and performance equipment are optional and scene-dependent. Preserve what is visible in the reference; do not introduce new handheld objects or force a microphone into a scene where it is absent.
10. For a single-image performance variant, preserve the reference pose, framing, identity, wardrobe, and environment. Limit motion to breathing, blinking, eye movement, subtle head movement, natural lip-sync, and minimal finger movement. Avoid walking, turning, standing up, dancing, or large gestures unless explicitly requested.

## Audio and lip-sync
- Use the supplied vocal audio as the authority for identifiable vocal articulation, phrasing, pauses, and breaths.
- Synchronize mouth and jaw movement only where vocals are audible and identifiable.
- During pauses and instrumental sections, let the lips rest naturally closed or relaxed; do not invent singing.
- Do not add lyrics, subtitles, captions, or transcribed background writing.

## Negative constraints
No forced microphone, no unrequested handheld props, no unnecessary additional characters, no sudden wardrobe or environment changes, no exaggerated crying, no continuous meaningless mouth movement, no subtitles, captions, watermarks, logos, or graphic overlays.

## Output quality gate
Confirm that the performer remains visually consistent; actions are physically plausible; emotion changes are motivated by lyrics or music; lip-sync follows the supplied audio; the single-image variant preserves the source pose; and every generation instruction is written in English.