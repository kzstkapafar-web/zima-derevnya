# Christmas Village 1.0.1 - startup stability patch

This patch keeps the complete village content intact: all template blocks, villagers, the armor stand, terrain shaping, road, spawn placement, and the original biome/site scoring are retained.

Changes:
- Installation is advanced from the logical server's post-tick event instead of running inside `ServerStartedEvent`.
- Snow-biome discovery is sampled incrementally, then candidate-site scoring is split into one X-band per tick.
- Full-chunk loading is split into small batches.
- Terrain blending is split into four rows per tick.
- Structure placement still uses `setIgnoreEntities(false)` so template entities are not discarded.
- GitHub Actions uses Java 21, matching the project's toolchain and Minecraft 1.21.11.
- The Gradle target is aligned to Forge 1.21.11-61.1.5.

The local environment could not download Gradle because outbound DNS/network access was unavailable. Run the repository's manual GitHub Actions workflow to perform the authoritative Forge build before installing the resulting JAR.
