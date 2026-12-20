package com.xmasvillage;

import com.mojang.datafixers.util.Pair;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.resources.Identifier;               // 1.21.11: ResourceLocation was renamed to Identifier
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.storage.LevelResource;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;

/**
 * Finds a flat, mostly snowy spot, blends the terrain into the village footprint (cut, fill and a 14-block slope all around),
 * places the structure once and moves the world spawn to open ground south of the gate, outside the village.
 */
final class Installer {
    private static final Identifier TEMPLATE = Identifier.fromNamespaceAndPath(XmasVillageMod.MOD_ID, "xmas_village");
    private static final int RING = 14;                    // must match RING in the exporter
    private static final int FLAGS = 2 | 16 | 32;          // send to clients, skip shape updates, no drops
    private static final BlockState AIR = Blocks.AIR.defaultBlockState();
    private static final BlockState DIRT = Blocks.DIRT.defaultBlockState();
    private static final BlockState GRASS_SNOWY = Blocks.GRASS_BLOCK.defaultBlockState().setValue(BlockStateProperties.SNOWY, true);
    private static final BlockState SNOW = Blocks.SNOW.defaultBlockState();

    private record Site(int cx, int cz, int groundTop, double score) {}

    private static Job activeJob;
    private static MinecraftServer activeServer;

    /** Advance installation on the server thread in bounded batches. */
    static void tick(MinecraftServer server) throws Exception {
        if (activeServer != server) {
            activeServer = server;
            activeJob = null;
        }
        if (activeJob == null) {
            Path flag = server.getWorldPath(LevelResource.ROOT).resolve("xmasvillage_placed.txt");
            if (Files.exists(flag)) return;
            activeJob = new Job(server, flag);
            XmasVillageMod.LOG.info("[xmasvillage] installation started in incremental mode");
        }
        activeJob.step();
    }

    private static final class Job {
        private final MinecraftServer server;
        private final ServerLevel level;
        private final Path flag;
        private final SurfaceData sd;
        private final StructureTemplate template;
        private final ChunkGenerator gen;
        private final RandomState randomState;
        private final int sea;
        private int ox, oy, oz;
        private int minChunkX, maxChunkX, minChunkZ, maxChunkZ;
        private int chunkX, chunkZ, terrainRow;
        private int stage;
        private int searchDx = -512;
        private int searchStartX, searchStartZ;
        private Site best;
        private int biomeRadius = 6400;
        private int biomeX = -6400;
        private int biomeZ = -6400;
        private long nearestBiomeDistance = Long.MAX_VALUE;
        private BlockPos nearestBiome;
        private boolean fallbackBiomeScan;
        private final long startedAt = System.currentTimeMillis();

        Job(MinecraftServer server, Path flag) throws Exception {
            this.server = server;
            this.level = server.overworld();
            this.flag = flag;
            this.sd = SurfaceData.load();
            this.template = server.getStructureManager().getOrCreate(TEMPLATE);
            if (template.getSize().getX() == 0) throw new IllegalStateException("structure xmasvillage:xmas_village not found");
            this.gen = level.getChunkSource().getGenerator();
            this.randomState = level.getChunkSource().randomState();
            this.sea = level.getSeaLevel();
        }

        /** Scan biome positions gradually; avoids the expensive synchronous closest-biome search. */
        private void scanBiomeRows() {
            int rows = 8;
            while (rows-- > 0 && biomeX <= biomeRadius) {
                for (biomeZ = -biomeRadius; biomeZ <= biomeRadius; biomeZ += 64) {
                    Holder<Biome> biome = level.getBiome(new BlockPos(biomeX, sea + 8, biomeZ));
                    boolean matches = fallbackBiomeScan ? snowy(biome) : biome.is(Biomes.SNOWY_PLAINS);
                    if (matches) {
                        long distance = (long) biomeX * biomeX + (long) biomeZ * biomeZ;
                        if (distance < nearestBiomeDistance) {
                            nearestBiomeDistance = distance;
                            nearestBiome = new BlockPos(biomeX, sea + 8, biomeZ);
                        }
                    }
                }
                biomeX += 64;
            }
            if (biomeX > biomeRadius) {
                if (nearestBiome != null || fallbackBiomeScan) {
                    BlockPos start = nearestBiome == null ? BlockPos.ZERO : nearestBiome;
                    searchStartX = start.getX();
                    searchStartZ = start.getZ();
                    stage = 1;
                    XmasVillageMod.LOG.info("[xmasvillage] biome search complete; scanning candidate sites");
                } else {
                    fallbackBiomeScan = true;
                    biomeRadius = 12800;
                    biomeX = -biomeRadius;
                    biomeZ = -biomeRadius;
                    nearestBiomeDistance = Long.MAX_VALUE;
                    nearestBiome = null;
                    XmasVillageMod.LOG.info("[xmasvillage] no snowy plains in 6400 blocks; searching other snowy biomes");
                }
            }
        }

        private void searchOneBand() {
            for (int dz = -512; dz <= 512; dz += 64) {
                int cx = searchStartX + searchDx, cz = searchStartZ + dz;
                int[] hs = new int[81];
                int n = 0, snowyCount = 0, wet = 0;
                for (int i = -4; i <= 4; i++) for (int j = -4; j <= 4; j++) {
                    int x = cx + i * sd.w / 8, z = cz + j * sd.d / 8;
                    int surf = gen.getBaseHeight(x, z, Heightmap.Types.WORLD_SURFACE_WG, level, randomState);
                    int floor = gen.getBaseHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, level, randomState);
                    hs[n++] = floor;
                    if (surf > floor || floor <= sea) wet++;
                    if (snowy(level.getBiome(new BlockPos(x, sea + 8, z)))) snowyCount++;
                }
                Arrays.sort(hs);
                double mean = 0;
                for (int h : hs) mean += h;
                mean /= 81;
                double variance = 0;
                for (int h : hs) variance += (h - mean) * (h - mean);
                double score = 100.0 * snowyCount / 81 - 150.0 * wet / 81
                        - 3.0 * Math.sqrt(variance / 81) - 0.02 * Math.hypot(searchDx, dz);
                if (best == null || score > best.score()) best = new Site(cx, cz, hs[40] - 1, score);
            }
            searchDx += 64;
            if (searchDx > 512) {
                ox = best.cx() - sd.w / 2;
                oz = best.cz() - sd.d / 2;
                oy = best.groundTop() - sd.baseH;
                XmasVillageMod.LOG.info("[xmasvillage] site chosen at {} {} (score {}), ground level {}", best.cx(), best.cz(), Math.round(best.score()), best.groundTop());
                minChunkX = (ox - sd.margin - 16) >> 4;
                maxChunkX = (ox + sd.w + sd.margin + 16) >> 4;
                minChunkZ = (oz - sd.margin - 16) >> 4;
                maxChunkZ = (oz + sd.spawnZ + 24) >> 4;
                chunkX = minChunkX;
                chunkZ = minChunkZ;
                stage = 2;
            }
        }

        void step() throws Exception {
            if (stage == 0) {
                scanBiomeRows();
                return;
            }
            if (stage == 1) {
                searchOneBand();
                return;
            }
            if (stage == 2) {
                // Load a few full chunks per tick; avoids a huge synchronous chunk-load/unload burst.
                int budget = 8;
                while (budget-- > 0 && chunkX <= maxChunkX) {
                    level.getChunk(chunkX, chunkZ);
                    if (++chunkZ > maxChunkZ) { chunkZ = minChunkZ; chunkX++; }
                }
                if (chunkX > maxChunkX) stage = 3;
                return;
            }
            if (stage == 3) {
                // The terrain blend is the expensive part (over 63,000 columns). Spread it over ticks.
                int end = Math.min(sd.bd, terrainRow + 4);
                while (terrainRow < end) adaptTerrainRow(level, sd, ox, oy, oz, terrainRow++);
                if (terrainRow >= sd.bd) stage = 4;
                return;
            }
            if (stage == 4) {
                BlockPos origin = new BlockPos(ox, oy, oz);
                StructurePlaceSettings settings = new StructurePlaceSettings().setIgnoreEntities(false).setKnownShape(true);
                if (!template.placeInWorld(level, origin, origin, settings, level.getRandom(), 2))
                    throw new IllegalStateException("Minecraft rejected xmas_village structure placement");
                stage = 5;
                return;
            }
            if (stage == 5) {
                int[] spawn = trailAndSpawn(level, sd, ox, oz);
                server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(),
                        "execute in minecraft:overworld run setworldspawn " + spawn[0] + " " + spawn[1] + " " + spawn[2]);
                Files.writeString(flag, "village origin " + ox + " " + oy + " " + oz + "\nworld spawn " + spawn[0] + " " + spawn[1] + " " + spawn[2] + "\n"
                        + "delete this file ONLY together with the village if you want to place it again\n");
                stage = 6;
                XmasVillageMod.LOG.info("[xmasvillage] done in {} s, world spawn {} {} {}", (System.currentTimeMillis() - startedAt) / 1000, spawn[0], spawn[1], spawn[2]);
            }
            // stage 6: installation complete; leave the active job inert.
        }
    }

    // ---------- 1. where ----------
    private static boolean snowy(Holder<Biome> b) {
        return b.is(Biomes.SNOWY_PLAINS) || b.is(Biomes.SNOWY_TAIGA) || b.is(Biomes.ICE_SPIKES) || b.is(Biomes.GROVE);
    }

    // ---------- 2. terrain ----------
    /** topmost solid ground block, ignoring leaves, logs, snow, plants, water and ice */
    private static int groundTop(ServerLevel level, int x, int z) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(x, 0, z);
        int y = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
        for (; y > level.getMinY(); y--) {
            p.setY(y);
            BlockState s = level.getBlockState(p);
            if (s.isAir() || s.is(BlockTags.LEAVES) || s.is(BlockTags.LOGS) || s.is(Blocks.SNOW) || s.canBeReplaced()
                    || !s.getFluidState().isEmpty() || s.is(BlockTags.ICE)) continue;
            return y;
        }
        return y;
    }

    private static void adaptTerrainRow(ServerLevel level, SurfaceData sd, int ox, int oy, int oz, int iv) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int iu = 0; iu < sd.bw; iu++) {
            int dist = sd.dist(iu, iv);
            if (dist == 255) continue;
            int x = ox + iu - sd.margin, z = oz + iv - sd.margin;
            int nat = groundTop(level, x, z);
            boolean inside = dist == 0;
            int ys = oy + (inside ? sd.h(iu, iv) : sd.edge(iu, iv));
            int target = inside ? ys : (int) Math.round(ys + (nat - ys) * (dist / (double) (RING + 1)));
            int top = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
            for (int y = target + 1; y <= Math.max(top, nat + 1); y++) {
                p.set(x, y, z);
                if (!level.getBlockState(p).isAir()) level.setBlock(p, AIR, FLAGS);
            }
            for (int y = nat + 1; y < target; y++) { p.set(x, y, z); level.setBlock(p, DIRT, FLAGS); }
            for (int dy = 1; dy <= 2; dy++) {
                p.set(x, target - dy, z);
                if (target - dy > nat || level.getBlockState(p).isAir() || !level.getFluidState(p).isEmpty()) level.setBlock(p, DIRT, FLAGS);
            }
            if (!inside) {
                p.set(x, target, z); level.setBlock(p, GRASS_SNOWY, FLAGS);
                p.set(x, target + 1, z); level.setBlock(p, SNOW, FLAGS);
            }
        }
    }

    // ---------- 3. road and spawn ----------
    private static int[] trailAndSpawn(ServerLevel level, SurfaceData sd, int ox, int oz) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        int gx = ox + sd.gateX;
        for (int z = oz + sd.gateZ + 12; z <= oz + sd.spawnZ; z++) {
            int cx = gx + (int) Math.round(3 * Math.sin(z / 11.0));
            for (int x = cx - 1; x <= cx + 1; x++) {
                int y = groundTop(level, x, z);
                p.set(x, y, z);
                BlockState s = level.getBlockState(p);
                if (s.is(Blocks.GRASS_BLOCK) || s.is(Blocks.DIRT) || s.is(Blocks.PODZOL) || s.is(Blocks.COARSE_DIRT)) {
                    level.setBlock(p, Blocks.DIRT_PATH.defaultBlockState(), FLAGS);
                    p.set(x, y + 1, z);
                    if (level.getBlockState(p).is(Blocks.SNOW)) level.setBlock(p, AIR, FLAGS);
                }
            }
        }
        int sx = gx, sz = oz + sd.spawnZ;
        for (int r = 0; r < 24; r++) {                                                // nearest dry ground to the intended spawn
            for (int dx = -r; dx <= r; dx++) {
                int x = sx + dx, y = groundTop(level, x, sz);
                p.set(x, y + 1, sz);
                if (level.getBlockState(p).isAir() && level.getFluidState(p.below()).isEmpty()) return new int[]{x, y + 1, sz};
            }
        }
        return new int[]{sx, groundTop(level, sx, sz) + 1, sz};
    }
}
