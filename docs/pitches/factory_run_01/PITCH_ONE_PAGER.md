# \# Factory Run 01 — Neon Rooftop Courier

# 

# \## Hook

# You’re a rooftop courier in a neon city. Drones sweep spotlights across exposed bridges. Every run is a trade: \*\*speed vs safety\*\*. Deliver clean, or trigger lockdown.

# 

# \## Slice Goal

# Deliver one package across a small rooftop district while managing \*\*Alarm\*\*, \*\*Time Window\*\*, and \*\*Stamina/Grip\*\*. Survive one scripted “scan pass” checkpoint decision.

# 

# \## Start/End

# \- \*\*Start:\*\* Safehouse Rooftop (tutorial reads: cone, jump, mantle, quiet landing).

# \- \*\*End:\*\* Neon Sign Dropbox (deliver interaction) + Exfil marker appears.

# 

# \## Player Objectives

# 1\. Read patrol cues (spotlight cones + audio pings).

# 2\. Choose a route (High/Exposed vs Low/Covered).

# 3\. Traverse (sprint/jump/mantle) while controlling noise and exposure.

# 4\. Pass the \*\*Skybridge Scan\*\* scripted test.

# 5\. Deliver at the Dropbox before time expires, without triggering lockdown.

# 

# \## Core Loop

# Scout patrol signals → choose a route line → traverse under pressure → respond to scan/checkpoint → deliver → reset with altered patrol pattern.

# 

# \## Pressure System

# \- \*\*Alarm Level:\*\* increases when entering spotlight cones or making loud landings; higher alarm increases scan frequency and tightens patrol patterns.

# \- \*\*Time Window:\*\* a shrinking deadline; safer choices consume time.

# \- \*\*Stamina/Grip:\*\* long climbs and repeated mantles drain stamina; low stamina slows movement and increases risk on jumps.

# 

# \## Progress Metric

# \- Distance to Dropbox (A → B → C → D)

# \- Time remaining

# \- Alarm Level (Normal → Alert → Lockdown)

# \- Stamina/Grip remaining

# 

# \## Fail States

# \- \*\*Lockdown\*\* triggered (Alarm max).

# \- \*\*Time expires\*\* before delivery.

# \- \*\*Fall-out\*\* (missed jump / fatal drop).

# 

# \## What this slice tests

# Can the player read cues and choose a route that balances speed vs detection, then adapt under a timed scan without panic.

# 

# \## Scope Guardrails

# \- open world

# \- economy/currency

# \- crafting

# \- multiplayer

# \- skill trees



