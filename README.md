# Visionary Roblox Project

Shooter-RNG-survival simulator set in a post-apocalyptic modern open world. Players explore, fight NPC enemies and other players, collect equipment, and decide how much loot to risk before returning to safety.

## Core gameplay loop

1. Prepare in the central safe zone.
2. Explore the world, complete missions, and fight enemies or players outside safe zones.
3. Collect loot and choose whether to continue exploring or return.
4. On death, drop the carried loot bag; items stored in the vault are not dropped.
5. Improve equipment and prepare for another trip.

## Confirmed rules

- On death, the player's carried loot bag drops with its contents: loot, weapons, and equipment obtained outside the safe zone. Stored vault contents are protected.
- A player killed outside a safe zone drops one death token. The same killer can earn at most two tokens from the same victim.
- After being idle for a defined period, a player is moved to a protected AFK area. Hunger and temperature debuffs do not affect them there.
- The central area is intended to contain safe services and activities such as shops, an AFK area, a shooting range, an arcade, and the coliseum.

## Development roadmap

### Phase 1 - Playable vertical slice

- Establish the Rojo project structure and a small test world.
- Build the central safe area and one connected exterior area.
- Implement basic player movement, one weapon, server-validated damage, and one NPC enemy.
- Add loot containers, carried inventory, death loot bags, and a protected stash/vault.
- Test the full prepare, explore, fight, loot, die-or-return loop.

### Phase 2 - PvP and loot progression

- Add PvP outside safe areas and verify safe-zone boundaries.
- Define loot categories, equipment slots, bag contents, and recovery rules.
- Add vault upgrades and death-token tracking with anti-farming limits.
- Add RNG equipment attributes, calibration, smelting, upgrades, and ammunition crafting.

### Phase 3 - World and PvE

- Build and connect the planned regions: cities, caves, forests, swamp, desert, plains, and snowy peaks.
- Add enemy variants, survivors, repeatable missions, and the Juggernaut encounter.
- Add climate events and survival effects such as hunger, thirst, temperature, bleeding, infection, radiation, blindness, and fatigue.
- Add airdrops, loot crates, radio towers, found maps, compass, and minimap.

### Phase 4 - Character progression and social activities

- Add levels up to 100, traits/skill tree, and achievements.
- Complete the central hub, shops, arcade tokens, shooting range, and AFK refuge.
- Add coliseum match formats, spectators, honor coins, and rewards.
- Add clans and weapon skins.

### Phase 5 - Vehicles and advanced combat

- Add vehicle types, defined spawn locations, keys, theft, and a customization garage.
- Add vehicle tuning, drifting, and turbo.
- Add advanced movement, crouching, sliding, diving, cover, corner peeking, and first-/third-person options.
- Add night vision and camera options.

### Phase 6 - UI, quality, and release readiness

- Add the start menu, player/stash screens, settings, graphics and volume controls.
- Add player bug/cheater reports.
- Test saving, multiplayer behavior, performance, and every death/loot edge case before release.

## Team and suggested responsibilities

The team has nine people:

- **Lead (1):** design, administration, programming, and 3D modeling; coordinates priorities and integrates the work.
- **Developers (2):** one also contributes design, 3D models, sound effects, and editing; divide other development tasks according to strengths and availability.
- **Animator (1):** character, weapon, and enemy animations once the related gameplay requirements are agreed.
- **3D modeler (1):** weapons, equipment, props, and other assigned models.
- **Map designer/modeler (1):** world layout, landmarks, and environment blockouts.
- **Avatar and skins designer (1):** player customization and weapon skins.
- **Beta tester (1):** tests completed slices and reports reproducible bugs and balance issues.
- **Programmer in training (1):** takes small, well-defined programming tasks with review and support from the lead.

Before splitting work across the team, agree on version control and an integration/review process. Keep gameplay code and assets modular, assign each task an owner and acceptance criteria, and integrate small pieces frequently. The lead can coordinate dependencies; the beta tester can validate each phase as it becomes playable.

## Map layout - preliminary interpretation

The supplied concept map appears to place the airfield and military base toward the west/northwest, forest and swamp in the western regions, caves toward the southwest, snowy peaks and a bunker in the northeast, and the coliseum toward the east. Confirm exact locations and routes before building the production map.

## Decisions to finalize before implementation

- Idle duration and whether the AFK refuge suspends only hunger/temperature or all survival effects.
- Which carried items go into the dropped bag, how long the bag remains, and who can loot it.
- Whether the two-token limit per killer/victim pair is permanent or resets on a defined schedule.
- Exact inventory/bag capacity, vault progression, and RNG/equipment rules.
- Map scale, safe-zone boundaries, player count, and vehicle availability.
