# Water basins: test both sides of each interior edge

**Status:** isolated fixture reproduced; no fix proposed as verified. Relevant to procedural-world and vehicle-physics. No runtime deps, assets, license additions or paid services. No mobile benchmark.

[Endless Trophy v0.13 Basin.js](https://github.com/antohaburgers/endless_trophy/blob/d976147fed2a3994d69cd7bd9c438ba9dce0f1cc/src/game/Basin.js) uses the same winning wet vertex per triangle for both rendering and depth lookup. [The existing water audit](https://github.com/antohaburgers/endless_trophy/blob/d976147fed2a3994d69cd7bd9c438ba9dce0f1cc/tools/extreme-water.mjs) compares wet mesh centroids with runtime samples and checks chunk borders. This tests single-face agreement, not whether adjacent interior faces of a still pool agree.

## Reproduce

Run the pinned bakeBasins/attachBasins in JS with a 101 × 121 grid at 0.5 m pitch and flat terrain y = 0.25 m. Supply a single water bound [0, 0.5, -0.5, 0] and mark only opposite corners (0, 0) and (0.5, -0.5) wet, both puddle, at levels 0.50 and 0.75 m respectively. Give all other samples null and flow zero. The actual functions generate 12 faces, all 12 wet centroid samples match, but probing (0.249, -0.249) and (0.251, -0.251) on opposite sides of the interior diagonal returns depths of 0.25 and 0.50 m. This mismatched input fixture exposes a gap in the current assertions; it does not show that live seeds produce the same input or a visible tear.

## Apply before changing tessellation

1. Preserve the current centroid and chunk-edge checks. Add interior edge pairs with two probes slightly inside opposing faces. Bucket edges during diagnostic baking, not every frame.
2. For adjacent wet triangles in the **same connected standing basin**, compare water levels within numeric tolerance and compare signed depth after adjusting for the interpolated terrain. Do not equate basins across a dry saddle. An authored ford with separate flow segments needs its own declared continuity rule; don't silently smooth all water.
3. Include matching levels as a positive control, an unequal pair without a barrier as a negative control, and two ponds separated by a dry ridge as a valid disconnected control. For actual seed sweeps report edge counts, location, seed and station for failures. If natural seeds trip the assertion, fix basin ownership upstream or clip meshes on a documented barrier; don't just average rendered vertices while leaving physical depth unchanged.

[Priority-Flood, Barnes, Lehman and Mulla (2014)](https://arxiv.org/abs/1511.04463) describes spill elevation and depression filling. It is an algorithmic reference, not a component selection or grant of code/asset rights. No code copied. Runtime dependencies unchanged; diagnostic time, memory, Safari and visuals not measured.