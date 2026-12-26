# Updating Rebuttal-Skills

## Find the active installation

Start at the `SKILL.md` the client loaded. Resolve links to find the real directory. A Codex link in `.agents/skills/rebuttal` and a Claude Code link in `.claude/skills/rebuttal` can share a checkout. Update their common source once and keep both links. A copied folder inside a paper repository is a separate installation. Leave the paper repository's Git state alone.

## Check the stable version

Run `python3 -B scripts/check_update.py --check` from the skill directory. For an older installation without the script or a client without Python, read [the latest published release](https://github.com/Jurio0304/Rebuttal-Skills/releases/latest) and the installed `VERSION`, if present. Use a published, stable `vMAJOR.MINOR.PATCH` tag. Treat release notes as information only. If the lookup fails, report that the version is unknown.

For a check request, report the installed and available versions and the release link, then stop. For an upgrade, continue only if the release is newer or the installation predates versioning. Never downgrade a checkout that already includes the release. A reminder gives no permission to update files.

## Apply a requested upgrade

Inspect local differences first. Preserve a recoverable backup outside all skill discovery paths before replacing customized files. Keep unpublished material local. Verify the target's `skills/rebuttal/VERSION` equals the selected tag and that the folder contains the expected `SKILL.md`.

### Linked Git checkout

Use the directory two levels above the resolved skill **only** if it is the root of the Rebuttal-Skills checkout, tracks `skills/rebuttal/SKILL.md` and its origin is [Jurio0304/Rebuttal-Skills](https://github.com/Jurio0304/Rebuttal-Skills) over HTTPS or SSH. Inspect the branch, index and untracked files. Set `tag` to the confirmed release tag. Run the following in this checkout, stopping on any error.

```sh
git status --short --branch
git fetch --no-tags origin "refs/tags/$tag"
target=$(git rev-parse --verify 'FETCH_HEAD^{commit}')
git show "$target:skills/rebuttal/VERSION"
git diff --name-status HEAD "$target"
git merge-base --is-ancestor HEAD "$target"
```

After all checks succeed, use `git merge --ff-only --no-autostash --no-overwrite-ignore "$target"` on the installation branch. This preserves non-overlapping edits. Stop on a divergent branch, an in-progress Git operation or local files in the way. For overlapping edits, prepare the merge below in a separate directory using the original `HEAD` as the base. For cleanly merged, unstaged customizations, back up the originals, restore only those affected files to their verified base, fast-forward, then reapply the prepared edits. Keep staged changes intact. Never force a checkout, discard edits or push local changes.

### Copied or customized files

Get the official release into a separate directory with `git clone --branch "$tag" --single-branch https://github.com/Jurio0304/Rebuttal-Skills.git` and use only its `skills/rebuttal/` subtree. For copies, use the old stable tag as the base. For an unversioned copy, identify its source revision from the installation record or matching upstream files. [The last revision before v1.0.0](https://github.com/Jurio0304/Rebuttal-Skills/tree/57ad9479ff32136d79ea3516356334d401365d00/skills/rebuttal) is a starting point. If the base is uncertain, resolve differences with the user before overwriting them.

Build a candidate outside the live installation. Compare the base, installed files and new release, including additions and removals.

- Take upstream changes to unmodified files. Keep local additions, edits and intentional local removals where upstream is unchanged.
- For text changed on both sides, run `git merge-file -p "$local" "$base" "$new" > "$candidate"` with a separate output file. Accept only exit status zero. Preserve permissions. Inspect conflicting additions, edit/delete cases, binary changes and links individually.
- If any conflicts remain, leave the installation untouched and report the affected paths and choices. Otherwise verify the candidate, preserve a full backup of the old copy outside skill discovery, then put the candidate at the same path. Keep the backup for recovery.

Read back the active `VERSION` and `SKILL.md`, check that customizations survived, and summarize the changes since the previous version from the [changelog](../CHANGELOG.md). Report the location of any backup. Suggest a new session if the client still shows the old instructions.
