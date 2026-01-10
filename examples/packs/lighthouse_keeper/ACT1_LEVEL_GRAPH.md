# Lighthouse Keeper - Act 1 Level Graph

## Locations (6-10)
- L01_Keepers_Cottage - Starting point at cliff top, tutorial wind timing
- L02_Upper_Cliff_Path - Narrow path with strong gusts, first beacon visible
- L03_First_Beacon - Beacon platform, repair interaction, overlook of route ahead
- L04_Storm_Shelter - Midpoint shelter, door interaction, brief respite
- L05_Lower_Rocks - Treacherous section with wave splashes and wind
- L06_Final_Beacon_Point - Third beacon location, view of ship and rocks

## Anchor Registry (minimum)
- A_SPAWN_START - Keeper's cottage doorway
- A_EXIT_L01_TO_L02 - Gate to cliff path
- A_EXIT_L02_TO_L03 - Steps up to first beacon platform
- A_EXIT_L03_TO_L04 - Path down to storm shelter
- A_EXIT_L04_TO_L05 - Shelter exit to lower rocks
- A_EXIT_L05_TO_L06 - Climb up to final beacon
- A_SLICE_END - Return path to cottage after final beacon

## Topology (Mermaid)
```mermaid
graph TD
  L01-->L02
  L02-->L03
  L03-->L04
  L04-->L05
  L05-->L06
```
