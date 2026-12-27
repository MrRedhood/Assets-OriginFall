# OriginFall Asset Factory
Automated headless Blender asset-generation pipeline, running on GitHub Actions every six hours or manually.

## Operation
The workflow installs Blender on an ephemeral Ubuntu runner, creates a small deterministic batch of prototype low-poly buildings, validates GLB headers, file sizes and triangle budgets, and commits the results to `generated/`. Each run resumes from the highest committed building index. GitHub Actions jobs are finite; scheduling creates new batches rather than keeping a single runner alive.

## Destination synchronization
To enable transfer to `MrRedhood/OriginFall`, add repository secret `ORIGINFALL_TRANSFER_TOKEN` with **Contents: Read and write** access to that destination repository. Without the secret, files remain safely in this repository. Keep this credential secret; never commit it. Destination branch is `main`.

## Caveats
Generated buildings are **procedural prototypes**, not copies of Dot's art direction. Visual matching requires reference assets. Validation checks basic GLB integrity and budgets, not full in-engine compatibility. Scheduled GitHub Actions can be delayed or disabled after inactivity; billing and runner quotas apply. Never interpret a completed workflow as proof of Android gameplay performance.
