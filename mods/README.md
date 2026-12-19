# Remote Console Modifications

Each modification will have its own directory once its implementation route has been confirmed.

Do not copy the local QML implementation here and assume it will work in Remote Console. First classify the feature:

- GUI-v2 plugin using a supported integration type.
- GUI-v2 source modification requiring a custom WASM build.
- Backend/data exposure change.
- Not currently feasible through the supported Remote Console architecture.

Each mod should document upstream compatibility, source changes, build inputs, generated assets, tests and rollback ownership.