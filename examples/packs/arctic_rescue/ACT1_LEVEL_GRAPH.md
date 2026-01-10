# Arctic Rescue - Act 1 Level Graph

## Locations (6-10)
- L01_Crash_Site - Helicopter wreckage, dying fire, tutorial warmth mechanics
- L02_Ice_Field - Open frozen lake crossing, wind exposure, first flare point
- L03_Abandoned_Outpost - Small shelter with stove, door interaction, recovery point
- L04_Glacier_Pass - Narrow ice canyon, reduced wind but cold, second flare point
- L05_Frozen_Lake_Crossing - Thin ice section, careful navigation required
- L06_Research_Station - Final destination, beacon activation, rescue trigger

## Anchor Registry (minimum)
- A_SPAWN_START - Helicopter wreckage interior
- A_EXIT_L01_TO_L02 - Path onto ice field
- A_EXIT_L02_TO_L03 - Outpost entrance approach
- A_EXIT_L03_TO_L04 - Back door to glacier pass
- A_EXIT_L04_TO_L05 - Descent to frozen lake
- A_EXIT_L05_TO_L06 - Climb to research station
- A_SLICE_END - Beacon room in research station

## Topology (Mermaid)
```mermaid
graph TD
  L01-->L02
  L02-->L03
  L03-->L04
  L04-->L05
  L05-->L06
```
