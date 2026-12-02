# Fix: Telegram and Facebook after a Build site run

This is the intended change to `.github/workflows/`. It is documented here because a push that updates workflow files needs a GitHub token with the `workflow` scope, which the token used to open this pull request does not have. Apply the three file updates below on this branch (or a follow-up commit) with a token that has that scope, then the posters will start automatically again.

The complete patched files and a `git` patch also sit on the local branch `news-seo-guide-and-social-trigger-full` and in `/workspace/cynews24_2026-12-02/workflow-fix/` on the machine that prepared this work.

## What happened after PR #21

The merge of [PR #21](https://github.com/anlap26/cynews24/pull/21) at 19:43 Cyprus time (17:43 UTC) on 2 December 2026 did start **Build site**:

- Run: https://github.com/anlap26/cynews24/actions/runs/46934363286
- Event: `push` to `main`, actor `anlap26`, `head_branch=main`
- Head commit: `Merge pull request #21 from anlap26/news-2026-12-02-top-stories-weekend` (no `[skip-social]`)
- All steps succeeded, including “Commit generated site” (`Пересборка сайта (28e997b)`) and “Request GitHub Pages build”, finishing at 17:45:17Z

**IndexNow** ran on that same push, as it uses `on: push`. **Post to Telegram** and **Post to Facebook** did not start at all (no `workflow_run` run was created). They had to be started by hand at 17:48:19Z.

This was not the usual skip path. When the job `if:` is false (for example `[skip-social]`), GitHub still creates a run and marks the job skipped. There was no such run after PR #21.

It was also not a general “merges never trigger `workflow_run`” rule. The merges of PR #17 and PR #18 on 25 November 2026 did start Telegram via `workflow_run` about a minute after **Build site** finished. Daily scheduled builds and direct pushes to `main` (for example 28 November) also started the posters.

The usual explanations do not fit this run: the workflow files were already on the default branch, `branches: [main]` matched, the conclusion was `success`, and a `GITHUB_TOKEN` commit cannot have blocked the event — **Build site** itself was started by a user push, and `workflow_run` is how later jobs are meant to follow that. Why this one event was never delivered is not visible from the run metadata.

## The fix

Do not rely on `workflow_run`. After **Build site** has committed the generated pages on `main`, have that job start the two posters with `gh workflow run`, which `GITHUB_TOKEN` is allowed to do (`workflow_dispatch` is an exception to the “token does not start other workflows” rule). Give **Build site** `actions: write`. Keep `[skip-social]` on the starting *push* commit. Do not leave `workflow_run` in place as well: the two paths would race and could post twice.

`source/test_telegram_post.py` and `source/test_facebook_post.py` must be updated in the same commit as the workflow files (they currently assert `workflows: ["Build site"]` in the poster YAML). The patched tests are in the patch below.

## 1. `.github/workflows/build.yml`

In `permissions`, add `actions: write`.

At the end of the job, after “Request GitHub Pages build”, add:

```yaml
      # Telegram and Facebook used to listen for workflow_run on "Build site".
      # That event did not fire after the merge of PR #21 (Build site on main
      # succeeded at 17:45:17Z, head_branch was main, the commit was not
      # marked [skip-social], and no workflow_run run was created). Earlier
      # merge PRs #17 and #18 did trigger it. GITHUB_TOKEN may start
      # workflow_dispatch, so this job starts both posters itself after the
      # generated pages are on main. Do not also keep workflow_run: the two
      # would race and could post twice.
      - name: Start Telegram and Facebook posts
        if: github.event_name != 'pull_request'
        env:
          GH_TOKEN: ${{ github.token }}
          EVENT_NAME: ${{ github.event_name }}
          COMMIT_MSG: ${{ github.event.head_commit.message }}
        run: |
          if [ "$EVENT_NAME" = "push" ] && printf '%s' "$COMMIT_MSG" | grep -q '\[skip-social\]'; then
            echo "Skipping social posts because the commit message contains [skip-social]."
            exit 0
          fi
          gh workflow run telegram.yml --ref main
          gh workflow run facebook.yml --ref main
```

## 2. `.github/workflows/telegram.yml` and `facebook.yml`

Replace the `on: workflow_run` plus `workflow_dispatch` block with `workflow_dispatch` only, and delete the job-level `if:` that checked `github.event.workflow_run` (Build site already withholds the dispatch when the push message contains `[skip-social]`; a manual run should still run).

```yaml
# Started by the "Build site" workflow (workflow_dispatch) after it has
# committed generated pages on main, or by a manual run. workflow_run on
# "Build site" is not used: it did not fire after the merge of PR #21.
on:
  workflow_dispatch:
```

Keep the existing `dry_run` input under `workflow_dispatch`.

## 3. Tests

In `test_telegram_post.py` / `test_facebook_post.py`, in `test_workflows_keep_pages_and_avoid_a_posting_loop`:

- Stop requiring `workflows: ["Build site"]` and `branches: [main]` in the poster file.
- Require that **Build site** contains `actions: write`, `gh workflow run telegram.yml --ref main`, `gh workflow run facebook.yml --ref main`, `[skip-social]`, and `Start Telegram and Facebook posts`.
- Require that the poster file has `workflow_dispatch` and does not have `workflows: ["Build site"]` or `types: [completed]`.
