# Incremental authoring checkpoint (#25)

Use a disposable checkout. Set BLENDER to the executable and run
`python3 scripts/sofa_room/iterate.py --meshes-only` from the root.
The first run rebuilds all generated masters and the room. Further runs
check content hashes, rebuild affected masters and refresh bundled copies.
The chair remains a supplied asset. Omit the flag for a full private
room review or run a smaller review separately with
`"$BLENDER" -b --factory-startup --python-exit-code 1 -P scripts/sofa_room/review.py -- current --draft`.
Inspect `.sofa-room-review/draft/current`. Keep that directory and the
iteration stamps private. The before/after pair is separate.

The two Blender tests exercised a leather grain roughness change with a
preserved timestamp and a separate draft review refresh, including recovery
of a missing view. The console gap is assumed screened from the sofas.
Verify this against a clean render before relying on that exclusion.
Other room views include every furniture type for indirect lighting.
Use refresh.refresh_views with a capture callback, source scripts and
optional per-view furniture lists to refresh additional views.

This checkpoint leaves public previews manual. Use render.py and assemble
again before delivery. Reusable surface maps, reference analysis caching,
clean visual comparison and token measurement remain open. No token ratio
is available.
