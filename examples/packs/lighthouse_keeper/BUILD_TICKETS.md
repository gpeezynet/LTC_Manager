# Lighthouse Keeper - Build Tickets (Ordered)

## T01 - Slice Skeleton
**DoD**
- All 6 locations exist (graybox ok)
- Traversal from cottage to final beacon works
- Wind visual effects present (particles, cloth movement)
- Ship visible on horizon from multiple vantage points

## T02 - Interactions (3-5 max)
**DoD**
- Beacon repair interaction works (hold button, progress bar)
- Storm shelter door opens on interact
- Interact prompts appear when in range
- State persists (repaired beacons stay lit)

## T03 - Pressure System (one meter)
**DoD**
- Ship distance meter visible in HUD
- Meter decreases over time at base rate
- Meter decreases faster when player is stationary in wind
- Fail state triggers when meter depletes

## T04 - Progress Metric (one meter)
**DoD**
- Beacons repaired counter (0/3) in HUD
- Counter updates on successful repair
- Victory triggers when 3/3 reached and ship passes safely
- Audio/visual feedback on each beacon lit

## T05 - Playtest Support
**DoD**
- Debug key to skip to any beacon
- Debug key to freeze ship meter
- HUD shows both meters clearly
- Quick restart from pause menu
