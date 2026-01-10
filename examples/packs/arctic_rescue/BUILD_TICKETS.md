# Arctic Rescue - Build Tickets (Ordered)

## T01 - Slice Skeleton
**DoD**
- All 6 locations exist (graybox ok)
- Traversal from crash site to research station works
- Cold visual effects present (breath vapor, frost vignette)
- Beacon visible from multiple vantage points

## T02 - Interactions (3-5 max)
**DoD**
- Flare activation works (ignite, provides temporary warmth radius)
- Outpost door opens on interact
- Beacon activation triggers rescue sequence
- Interact prompts appear when in range
- Heat sources provide warmth when player is nearby

## T03 - Pressure System (one meter)
**DoD**
- Body temperature meter visible in HUD (100 to 0)
- Meter drains while in cold exposure zones
- Meter recovers near heat sources (fire, flare, stove)
- Fail state triggers at zero temperature
- Drain rate varies by location exposure level

## T04 - Progress Metric (one meter)
**DoD**
- Distance to beacon percentage in HUD (0% to 100%)
- Progress updates based on player location
- Victory triggers at 100% with beacon activation
- Audio cue when reaching distance milestones

## T05 - Playtest Support
**DoD**
- Debug key to restore full temperature
- Debug key to teleport to any location
- HUD shows temperature and distance clearly
- Quick restart from pause menu
