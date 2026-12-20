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

    static void install(MinecraftServer server) throws Exception {
        Path flag = server.getWorldPath(LevelResource.ROOT).resolve("xmasvillage_placed.txt");
        if (Files.exists(flag)) return;                                   // exactly one village per world

        ServerLevel level = server.overworld();
        SurfaceData sd = SurfaceData.load();
        StructureTemplate template = server.getStructureManager().getOrCreate(TEMPLATE);
        if (template.getSize().getX() == 0) throw new IllegalStateException("structure xmasvillage:xmas_village not found");

        long t0 = System.currentTimeMillis();
        Site site = findSite(level, sd);
        int ox = site.cx() - sd.w / 2, oz = site.cz() - sd.d / 2, oy = site.groundTop() - sd.baseH;
        XmasVillageMod.LOG.info("[xmasvillage] site chosen at {} {} (score {}), ground level {}", site.cx(), site.cz(), Math.round(site.score()), site.groundTop());

        loadChunks(level, ox - sd.margin - 16, oz - sd.margin - 16, ox + sd.w + sd.margin + 16, oz + sd.spawnZ + 24);
        adaptTerrain(level, sd, ox, oy, oz);

        BlockPos origin = new BlockPos(ox, oy, oz);
        StructurePlaceSettings settings = new StructurePlaceSettings().setIgnoreEntities(false).setKnownShape(true);
        template.placeInWorld(level, origin, origin, settings, level.getRandom(), 2);

        int[] spawn = trailAndSpawn(level, sd, ox, oz);
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(),
                "execute in minecraft:overworld run setworldspawn " + spawn[0] + " " + spawn[1] + " " + spawn[2]);

        Files.writeString(flag, "village origin " + ox + " " + oy + " " + oz + "\nworld spawn " + spawn[0] + " " + spawn[1] + " " + spawn[2] + "\n"
                + "delete this file ONLY together with the village if you want to place it again\n");
        XmasVillageMod.LOG.info("[xmasvillage] done in {} s, world spawn {} {} {}", (System.currentTimeMillis() - t0) / 1000, spawn[0], spawn[1], spawn[2]);
    }

    // ---------- 1. where ----------
    private static boolean snowy(Holder<Biome> b) {
        return b.is(Biomes.SNOWY_PLAINS) || b.is(Biomes.SNOWY_TAIGA) || b.is(Biomes.ICE_SPIKES) || b.is(Biomes.GROVE);
    }

    private static Site findSite(ServerLevel level, SurfaceData sd) {
        ChunkGenerator gen = level.getChunkSource().getGenerator();
        RandomState rs = level.getChunkSource().randomState();
        int sea = level.getSeaLevel();
        Pair<BlockPos, Holder<Biome>> hit = level.findClosestBiome3d(h -> h.is(Biomes.SNOWY_PLAINS), BlockPos.ZERO, 6400, 32, 64);
        if (hit == null) hit = level.findClosestBiome3d(Installer::snowy, BlockPos.ZERO, 12800, 32, 64);
        BlockPos start = hit == null ? BlockPos.ZERO : hit.getFirst();

        Site best = null;
        for (int dx = -512; dx <= 512; dx += 64) {
            for (int dz = -512; dz <= 512; dz += 64) {
                int cx = start.getX() + dx, cz = start.getZ() + dz;
                int[] hs = new int[81]; int n = 0, snowy = 0, wet = 0;
                for (int i = -4; i <= 4; i++) {
                    for (int j = -4; j <= 4; j++) {
                        int x = cx + i * sd.w / 8, z = cz + j * sd.d / 8;
                        int surf = gen.getBaseHeight(x, z, Heightmap.Types.WORLD_SURFACE_WG, level, rs);
                        int floor = gen.getBaseHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, level, rs);
                        hs[n++] = floor;
                        if (surf > floor || floor <= sea) wet++;
                        if (snowy(level.getBiome(new BlockPos(x, sea + 8, z)))) snowy++;
                    }
                }
                Arrays.sort(hs);
                double mean = 0; for (int h : hs) mean += h; mean /= 81;
                double var = 0; for (int h : hs) var += (h - mean) * (h - mean);
                double score = 100.0 * snowy / 81 - 150.0 * wet / 81 - 3.0 * Math.sqrt(var / 81) - 0.02 * Math.hypot(dx, dz);
                if (best == null || score > best.score()) best = new Site(cx, cz, hs[40] - 1, score);
            }
        }
        return best;
    }

    // ---------- 2. terrain ----------
    private static void loadChunks(ServerLevel level, int x0, int z0, int x1, int z1) {
        for (int cx = x0 >> 4; cx <= x1 >> 4; cx++) for (int cz = z0 >> 4; cz <= z1 >> 4; cz++) level.getChunk(cx, cz);
    }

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

    private static void adaptTerrain(ServerLevel level, SurfaceData sd, int ox, int oy, int oz) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int iv = 0; iv < sd.bd; iv++) {
            for (int iu = 0; iu < sd.bw; iu++) {
                int dist = sd.dist(iu, iv);
                if (dist == 255) continue;
                int x = ox + iu - sd.margin, z = oz + iv - sd.margin;
                int nat = groundTop(level, x, z);
                boolean inside = dist == 0;
                int ys = oy + (inside ? sd.h(iu, iv) : sd.edge(iu, iv));
                int target = inside ? ys : (int) Math.round(ys + (nat - ys) * (dist / (double) (RING + 1)));
                int top = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
                for (int y = target + 1; y <= Math.max(top, nat + 1); y++) {          // hills, trees, snow and plants above the new surface
                    p.set(x, y, z);
                    if (!level.getBlockState(p).isAir()) level.setBlock(p, AIR, FLAGS);
                }
                for (int y = nat + 1; y < target; y++) { p.set(x, y, z); level.setBlock(p, DIRT, FLAGS); }   // fill up to the new surface
                for (int dy = 1; dy <= 2; dy++) {                                       // never leave a gap under the surface
                    p.set(x, target - dy, z);
                    if (target - dy > nat || level.getBlockState(p).isAir() || !level.getFluidState(p).isEmpty()) level.setBlock(p, DIRT, FLAGS);
                }
                if (!inside) {                                                          // the slope looks like ordinary snowy plains
                    p.set(x, target, z); level.setBlock(p, GRASS_SNOWY, FLAGS);
                    p.set(x, target + 1, z); level.setBlock(p, SNOW, FLAGS);
                }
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
