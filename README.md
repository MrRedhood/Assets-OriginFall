# OriginFall Asset Factory

Create a separate, editable Blender building for each seed. The factory supports 16 exterior styles. A deterministic planner selects the architecture from the building's purpose, era and climate. The models are for visual review. Production data and the private game catalog stay outside this project.

## Generate and preview

Open [Autonomous Blender Asset Factory](https://github.com/MrRedhood/Assets-OriginFall/actions/workflows/asset-factory.yml), choose **Run workflow**, then select a building, size and shape. Leave the era filter on **auto** for a named style. Use one building for a quick preview. When the run finishes, open its summary and download **PNG-previews**. Unzip it and open the unsuffixed PNG for the main view. The other views show the front, back and roof.

**Blender-and-GLB** contains individual models and reports. No game files or catalog records are written. On pushes that change the generator, tests or workflow, CI checks all 16 styles with draft previews. Previous files in `generated/` are historical experiments, including the original flat station. The current workflow writes to a fresh `review/` directory and uploads artifacts. Artifacts on this public project must contain only public test designs.

| Setting | Effect |
| --- | --- |
| Style | Pick a profile below or rotate automatically with the start index |
| Shape | Classic, compact, wide, deep or automatic rotation |
| Size | Small 0.75×, standard 1×, large 1.35× or monumental 1.8× |
| Scale | Additional uniform multiplier from 0.5 to 2, including doors and windows |
| Start | First nonnegative index. Repeat the same options and index to reproduce the design |
| Batch size | 1 to 20 independent buildings |
| Preview | Draft 384 px, high 1024 px, ultra 1536 px. Geometry is independent of sampling quality |

| Family | Styles |
| --- | --- |
| Traditional | `timber_cottage`, `stone_farmhouse`, `merchant_house`, `alpine_chalet`, `rustic_workshop`, `village_inn`, `coastal_cottage`, `forest_lodge` |
| Modern | `modern_apartment`, `modern_hospital`, `modern_factory`, `modern_office` |
| Future | `future_arcology`, `future_research`, `future_habitat`, `future_transit` |

Tiled buildings use pitched roof coordinates, ridge caps, timber braces, chimney courses and planted windows. Variants can add shed dormers. Commercial and industrial structures use different façade modules, loading bays and roof profiles. Future buildings use terraced gardens, ribbed hemispheres or vaulted stations with trusses, wayfinding and platform furniture. This is a constrained procedural generator. Arbitrary floor plans and interiors are outside these profiles.

## Use the outputs

| File | Intended use |
| --- | --- |
| `.blend` | Editable master grouped by architectural part, with live bevel modifiers |
| `.glb` | Detailed display mesh, up to 200,000 triangles |
| `_R0.glb`, `_R1.glb`, `_R2.glb` | Near, medium and distant meshes with limits of 2,500, 800 and 250 triangles respectively |
| `.png`, `_front.png`, `_rear.png`, `_top.png` | Transparent Cycles renders of the master |
| `_R3.png` | 128 px icon |
| `.json` | Design, seed, Blender version, part counts, actual exported geometry and preview checks |

Use one detail level at a time. The models share a ground pivot. Runtime meshes use a color atlas and up to one extra emissive material. Near gable roofs use procedural normal and occlusion maps for the shingles. The master keeps physical tiles. Camera and studio lights are added only after export.

## Local generation

Use Blender 4.x with Cycles, glTF export and NumPy, plus Python 3 with NumPy for validation. From the repository root run

```sh
python3 -m unittest discover -s tests -v
export ASSET_OUTPUT=review ASSET_START=15 ASSET_COUNT=1
BUILDING_TYPE=future_transit BUILDING_SHAPE=classic BUILDING_SIZE=standard \
  blender --background --factory-startup --python-exit-code 1 --python scripts/generate.py
python3 scripts/validate.py
```

Use a new folder or new indices for another run. The validator checks the entire folder, so unset `ASSET_COUNT` when reviewing multiple batches together. Local options also include `BUILDING_ERA`, `BUILDING_FUNCTION`, `BUILDING_CLIMATE`, `BUILDING_SCALE`, `PREVIEW_SIZE` and `PREVIEW_SAMPLES`. Running `scripts/backfill_previews.py` through Blender restores missing hero images from masters.

## Quality checks

The generator checks structural bounds, roof shape, entrances and ground contact. It retries rejected designs with new parameters up to twice. A design similarity score screens batches. Independent validation reads GLB buffers and checks indices, triangle areas, finite coordinates, runtime UVs, materials, hashes, file sizes and decreasing triangle counts. CI loads each scene through Godot's glTF importer.

Every result retains `needs_visual_review`. Inspect the previews and the actual runtime meshes before use. Bounds checks cannot detect every collision. Godot headless imports do not measure frame rate, memory use or appearance on a physical Android device.

## Private catalog processing

Use the catalog tools on a private machine with a checkout of the game. Keep all plans and results outside the public factory repository. The regular public workflow only runs synthetic examples. No production checklist is updated by either workflow.

From the factory root, with the game checked out next to it, run

```sh
python3 scripts/catalog.py ../OriginFall ../draft-plan.jsonl
blender --background --factory-startup --python-exit-code 1 \
  --python scripts/catalog_batch.py -- ../OriginFall ../private-review --namespace MOB --limit 5
```

Replace the namespace filter with `--ids` followed by space-separated IDs to target individual entries. A batch accepts 1–100 attempts at new IDs. Repeat with the same output directory to revalidate and skip existing drafts. Keep old batches in separate directories when changing generator versions. The private plan is an audit export. The runner rereads the current checkout for every batch.

The planner joins the gzipped checklist to the routing index using the full ID. It checks the original Markdown range, normalizes legacy zero padding and records a digest of the block. Duplicate IDs and inconsistent tables stop planning. Missing or mismatched source ranges are blocked. Treat a draft match as a proposal. Title and role rules select a family, some kits use material and capacity hints, and the source constraints remain on the card for review.

| Action | Meaning |
| --- | --- |
| preserve | Existing checklist decision, including completed, shared and excluded records |
| draft | Candidate geometry, with a separate folder for each profile |
| link | Managed animal identity needs a wildlife reference |
| ui | Abstract profile intended for UI representation |
| review | No supported automatic match |
| blocked | Invalid or missing source or recipe |

Each successful directory contains the GLBs, editable source, PNG views and private design card. A failed item is isolated and reported in `batch-report.json`. The process exits with an error after handling independent requests. Existing invalid or stale outputs are never overwritten. Check shape, functional details, environment, proportions, overlap with other profiles and mobile performance before accepting anything. An ID, different seed or triangle count alone cannot establish visual uniqueness. Generic kits are static studies. They do not implement rigging, animation, exact species anatomy, UI artwork or every special construction state.

### Custom parts

Author a private `asset_recipes/<profile_id>.json` in the game checkout to replace a draft match or resolve an unclassified physical profile. Set `digest` to that entry's current source digest in the private plan. The following minimal example demonstrates the schema.

```json
{
  "digest": "replace-with-source-digest",
  "parts": [
    {"shape":"drum","role":"base","color":"stone","level":0,"values":[0,0,0.5,1,1,1]},
    {"shape":"box","role":"cap","color":"oak","level":1,"values":[0,0,1.06,1.6,1.6,0.12]},
    {"shape":"beam","role":"handle","color":"iron","level":2,"values":[0,0,1.1,0,0,1.4,0.1]}
  ]
}
```

The first three numbers give the center in metres for a box or drum, followed by XYZ dimensions or two radii and height. A beam uses two XYZ endpoints and a width. Use palette names from `scripts/geometry.py`. Levels 0 through 3 start at R2, R1, R0 and master respectively. Ground the design at Z zero. Keep each tier under its triangle limit and strictly simpler than the next. The runner will reject invalid geometry and outdated recipes.

### Private GitHub Actions integration

The reusable workflow in `.github/workflows/catalog-private.yml` runs only when a private caller dispatches it manually. Call it from a private workflow job using `MrRedhood/Assets-OriginFall/.github/workflows/catalog-private.yml@<reviewed-commit-sha>` with read-only contents permission. Pass the same 40-character commit as `factory_sha` and 1–20 space-separated IDs as `profile_ids`. Use trusted revisions only. A successful job uploads the review archive to the private caller. Hosted runs start with a fresh filesystem, so use explicit nonoverlapping selections there. Local batches can resume from a persistent directory.
