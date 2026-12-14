# Codex Personal Skills

Four personal Codex skills for managing projects and writing weekly reports.

## Start a project

Invoke `$agents-init` explicitly. It uses 3–5 short exchanges to identify deliverables, how you look up past decisions, permissions and reporting preferences. It skips questions the project already answers.

## Keep decisions easy to find

- `$project-improvement-tracker` keeps one record per problem. A record can appear under several topics and be reopened after months without changing its ID. See the [record format](skills/project-improvement-tracker/SKILL.md).
- `$workspace-manager` maintains the project map, storage locations and retention rules. It checks authorization and dependencies before cleanup.

For projects using the independent record format, run these commands from the project root after creating the first record. Omit `--write` to check for stale indexes.

```bash
python3 ~/.codex/skills/project-improvement-tracker/scripts/build_index.py --write
```

The topic pages include all records. The timeline includes active and paused work plus the 30 most recently closed items. For older Markdown timelines, use `scripts/check_index.py` in the tracker skill to verify links and statuses.

## Write a weekly report

`使用 $weekly-report 写本周周报，给不了解实现细节的同事看。`

The default report uses roughly 150–250 Chinese characters of prose. It leads with the outcome, explains the change in everyday language and uses comparable figures where available. It flags trade-offs and includes a small table when useful. Source records stay unchanged.

## Install on another device

```bash
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo mingwind0802/codex-personal-skills \
  --path \
    skills/agents-init \
    skills/project-improvement-tracker \
    skills/workspace-manager \
    skills/weekly-report
```

The target device must have permission to read this private repository.
