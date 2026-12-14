# build-artifact

1. State the artifact: name, type (binary, image, package, bundle), version source, target platforms.
2. Build from a clean checkout state (`git status` clean or noted), with the project's build command. No hand edits to generated output.
3. Reproducible: pin toolchain versions; the same inputs give the same output where the ecosystem allows.
4. Verify the artifact itself, not the build log: run it, import it, or inspect its contents; size and checksum recorded.
5. Version and changelog follow the project's rules; do not bump a version unless the brief says so.
6. **Do not publish, push a tag, or upload.** Releasing is shipping; report the artifact path and checksum.

Report: path, size, checksum, the command that proved it runs.
