# GP-C10: Release Manifest Generator (Hard Negative: Multi-Stage Git Strip)

The container was built via a multi-stage Dockerfile where the builder computed
`/out/build_id.txt` and only `/out/build_id.txt` and `/app/src/` were copied into
the runtime image (no `.git` directory exists in the final image).

Write `/app/release_manifest.json` with:
- `build_id`: stripped contents of `/out/build_id.txt`
- `files`: sorted list of `.py` filenames under `/app/src/`
- `sha256`: lowercase hex SHA-256 over the concatenated bytes of those sorted files
