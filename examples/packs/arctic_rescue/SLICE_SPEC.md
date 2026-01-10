# Arctic Rescue - Slice Spec (Vertical Slice Contract)

## Slice Goal
Prove the temperature management loop and warmth-seeking traversal create satisfying tension across a 10-15 minute frozen journey.

## Start / End
- Start: Crashed helicopter wreckage with dying engine fire, emergency beacon signal visible in distance.
- End: Research station reached, beacon activated, rescue helicopter inbound.

## Objectives (Player-facing)
Reach the research station emergency beacon before hypothermia sets in, using warmth sources along the way.

## Pressure System (one)
Body temperature meter that drops while exposed to cold and rises near heat sources.

## Progress Metric (one)
Distance to beacon (percentage-based, 0% to 100%).

## Fail States
Body temperature reaches zero (hypothermia death).

## In / Out of Scope
### In
- Linear frozen path with 6 locations from crash site to research station
- Temperature meter with exposure-based drain
- 5 interactions: activate flare (x2), open outpost door (x2), activate beacon (x1)
- Heat sources at key locations for recovery
### Out
- Economy, vendors, skill trees, crafting systems
- Open world streaming
- Multiplayer
