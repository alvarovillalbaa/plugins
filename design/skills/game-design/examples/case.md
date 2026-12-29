# Build and test a playable loop · synthetic example

Last updated: 2026-12-29

> Prototype a game about guiding a lantern through fog. Make movement choices matter and check restart.

A bright beam reveals a longer route but drains the lantern. A dim beam preserves fuel and reveals only nearby markers. Give each mode a distinct icon and circle radius. Start the player beside a refill and a fork. Replay bright and dim choices from the same seed. After a loss, retry must restore fuel, reveal state, timer and input state once. Compare outcomes on slow and fast displays.

## Outside this scope

> Improve reflections in my existing level without touching its rules.

Use scene-rendering and protect the gameplay baseline.
