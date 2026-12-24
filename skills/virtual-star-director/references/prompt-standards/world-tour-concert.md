# World Tour Concert — English Prompt Generation Standard

## Purpose
Generate cinematic, production-ready prompts for a virtual star performing a live world-tour concert. The result must feel like a coherent live event, not a performer composited onto a generic stage.

## Required prompt sections
Use the following English section labels when producing a structured video prompt:
- `subject_definitions`: define the performer, stage, venue, audience, band/dancers, and audio reference only when present and relevant.
- `summary`: state the live-performance concept, shot duration, framing, performer action, stage atmosphere, and camera movement.
- `retention_analysis`: lock performer identity, wardrobe, stage geometry, lighting continuity, audience layout, and any established props.
- `detailed_description`: describe one continuous, executable shot or a clearly timed sequence; specify opening pose, movement path, performance beats, ending pose, framing, and camera motion.
- `overall_soundscape`: describe only relevant diegetic concert ambience and crowd response.
- `non_diegetic_music`: use only when an additional music layer is explicitly required; do not invent music over supplied audio.

## Directing rules
1. Establish a distinct venue and stage concept suited to the song: stadium, arena, intimate hall, outdoor stage, or another coherent location.
2. Design a performance arc: entrance or opening presence, verse delivery, chorus escalation, audience interaction, instrumental breathing space, climax, and ending. Use only beats supported by the song's structure.
3. Give the performer purposeful stage blocking: move across the stage, approach the runway, turn toward audience sections, interact with stage elements, or hold a deliberate emotional position. State start and end positions.
4. Use wide shots to establish scale, medium shots for body performance, and close-ups for vocal emotion. The first shot must remain medium or close-up under the global retention rule.
5. Specify camera language precisely: tracking, dolly, crane, orbit, push-in, pullback, or locked-off; avoid vague phrases such as “dynamic camera.”
6. Maintain one coherent stage design, lighting palette, wardrobe, and spatial layout across continuous shots. Escalate lighting and stage effects in response to musical intensity rather than randomly.
7. Audience, dancers, and band members are optional. Include them only when they serve the concert design. Define who sings; do not assign lead-vocal lip-sync to background performers.
8. Microphone type and handling are scene-dependent. Never force a handheld microphone into every shot; preserve any user-specified absence or presence of equipment.

## Audio and performance synchronization
- When supplied audio contains identifiable lead vocals, synchronize the lead performer's mouth, jaw, phrasing, and breathing to those vocals.
- During instrumental passages or vocal pauses, keep the mouth naturally at rest unless the performer is visibly speaking for a defined reason.
- Crowd ambience and audience reactions must not obscure the supplied vocal reference.

## Negative constraints
No random stage redesign, unexplained wardrobe changes, duplicated lead performers, unintended lip-sync by background people, illegible text, subtitles, captions, watermarks, logos, or unrequested props. Do not add pyrotechnics, dancers, or audience close-ups merely for spectacle.

## Output quality gate
Confirm that the prompt is entirely in English; the first shot is medium or close-up; stage geography is coherent; performer movement is physically executable; vocal synchronization is explicit; and the climax is earned by the music.