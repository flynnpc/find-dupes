# Organizing Performance Analysis

## Summary

The primary slowdown in the `organize` workflow is not the ExifTool loop alone. It is the
combination of **doing unnecessary duplicate/hash discovery before dispatching to
`organize`** and then **starting a separate recursive ExifTool process for every selected
directory**.

The most direct optimization is to leave hash and file-list discovery out of the
`organize` path, then invoke ExifTool once with all non-redundant source directories.

## Slow Functions

### 1. `build_media_hashes` is executed unnecessarily for organizing

[find_dupes.py](/home/paul-flynn/Dev/find-dupes/find_dupes.py:17) calls
`get_file_paths_in_directories()` and [find_dupes.py](/home/paul-flynn/Dev/find-dupes/find_dupes.py:19)
calls `build_media_hashes()` before checking whether the selected tool is `organize`.

`organize` does not use `media_hashes`, but this code still:

- walks every source directory;
- opens and reads every supported media file;
- creates an MD5 hash for every file.

In [hash_helpers.py](/home/paul-flynn/Dev/find-dupes/utils/hash_helpers.py:36),
`file_content = file.read()` reads the entire file into memory. For a collection of
files with total payload size `B`, this is `O(B)` in read work and hash work, and it
can be `O(max_file_size)` in transient memory. The CPU cost is also `O(B)`, not merely
`O(N)` where `N` is the number of files.

This work should be moved to the `find_dupes` and `prune_media` branches. The
`organize` branch should not call either function.

### 2. `rename_and_move_media_files` starts one recursive ExifTool process per directory

[organizer_helpers.py](/home/paul-flynn/Dev/find-dupes/utils/organizer_helpers.py:42)
calls `subprocess.run()` inside a loop over `file_paths_to_process`.

Despite the parameter name, these entries are source directories, and ExifTool is given
`-r`, so ExifTool independently performs a recursive filesystem scan for each directory.
If there are `D` selected directories and ExifTool examines `F` files in each recursive
workload, the work is approximately:

- non-overlapping directories: `O(F)` total;
- overlapping or nested directories: `O(D * F)` in the worst case;
- startup overhead: `O(D)` subprocess executions.

Nested or overlapping inputs can therefore cause ExifTool to read and classify the same
files repeatedly. Process startup and ExifTool initialization are additional fixed costs
that are incurred `D` times rather than once.

Combining all unique, non-nested source roots into one ExifTool invocation reduces the
subprocess count to one and prevents a parent directory from redundantly scanning a
directory also supplied separately.

### 3. `get_file_paths_in_directories` has avoidable quadratic list-copying

[get_file_paths_in_directories.py](/home/paul-flynn/Dev/find-dupes/utils/get_file_paths_in_directories.py:5)
builds `file_paths_to_process` using repeated list unpacking:

```python
file_paths_to_process = [*file_paths_to_process, *file_paths]
```

For `N` discovered files spread across `R` update steps, repeated copying makes the
build approximately `O(N * R)`. The worst simple construction is quadratic, `O(N^2)`,
as the previously copied list grows. The same function also stores the same file lists
in `directory_paths` before copying them again.

This is not the likely dominant cost for a large media collection, but it is easy to
remove from the organizing/discovery path.

### 4. Hash dictionary state is not isolated

`build_media_hashes()` has a mutable default argument in
[hash_helpers.py](/home/paul-flynn/Dev/find-dupes/utils/hash_helpers.py:36):
`image_hashes={}`. Python keeps that dictionary across calls. Its contents should be
reset for a fresh operation or explicitly passed by the caller.

This is primarily a correctness and memory-lifetime issue, not usually the largest
organizing slowdown.

## Recommended Refactoring

1. **Dispatch on `tool_name` before file discovery.**
   Determine the tool first. For `organize`, call ExifTool directly. Only call
   `get_file_paths_in_directories()` and `build_media_hashes()` for
   `find_dupes` or `prune_media`.

2. **Make ExifTool one batched operation.**
   Normalize the source directories, remove duplicates, and remove descendants when an
   ancestor is already included. Pass the remaining roots to a single ExifTool process.
   This makes the recursive metadata workload roughly `O(F)` for one distinct source
   tree instead of `O(D * F)` for overlapping roots.

3. **Replace repeated list concatenation with `extend()`.**
   Appending file paths in one pass gives `O(N)` collection time instead of repeated
   whole-list copies:

   ```python
   file_paths_to_process.extend(file_paths)
   ```

4. **Stream media files during hashing.**
   Read fixed-size chunks and update the MD5 instance in a loop. This leaves hash work
   at `O(B)` but removes whole-file memory usage and usually improves memory behavior
   and cache stability.

5. **Use a new hash dictionary per call.**
   Replace the mutable default with `image_hashes: dict[str, list[str]] | None = None`
   and initialize `{}` inside the function.

## Complexity of the Current Organize Path

Let:

- `R` = source directory roots;
- `T` = total bytes read by the duplicate-hash prepass;
- `F` = media files examined by ExifTool.

The current organizing work is approximately:

```text
O(R filesystem walk work + T hashing work + R * F metadata work)
```

For a typical non-overlapping case, ExifTool is one scan per root and the hash prepass
is unnecessary. The optimized organize path has:

```text
O(F metadata and filesystem work)
```

with O(1) ExifTool subprocesses and no whole-file hashing prepass.
