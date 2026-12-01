# Guided engineering intake

Inspect files and official sources before asking. Do not turn this into a long questionnaire.

## Ask only missing critical inputs

1. Which exact robot model, EDU/standard variant, and hardware revision?
2. What is the payload device make/model? Is its STEP or manufacturer drawing available?
3. What is the mounting datum and interface (hole centres, thread, usable depth, mating surface)?
4. What is the payload mass and centre of gravity? Source?
5. What is the required envelope, maximum height, quick-release requirement, and minimum clearance?
6. What print process/material/printer is intended?
7. Is dynamic validation required? If yes, is there a real MJCF controller, gait, or recorded joint trajectory?

Ask one compact grouped clarification if several items are missing. If user wants exploration, create a concept with conspicuous placeholder values and label every check that is blocked.

## Evidence ledger

For each important number record:
- value and unit
- source file/page/URL or user confirmation
- whether measured, manufacturer-published, inferred, or placeholder
- confidence and unresolved ambiguity

Never infer thread size, hole pitch, or a fit tolerance from a rendered image.
