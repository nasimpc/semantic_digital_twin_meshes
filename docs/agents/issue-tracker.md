# GitHub Issues

Use `gh` to track issues and specs in `nasimpc/semantic_digital_twin_meshes`.
This repository is a fork. Before creating the first issue in a session, run
`gh repo view --json nameWithOwner`. If it points elsewhere, confirm the target
with the user. Pass `-R nasimpc/semantic_digital_twin_meshes` to issue commands
to target this fork explicitly.

## Working with issues

- Publish a ticket or spec with `gh issue create --title "..." --body-file -`. Supply the body on standard input.
- Fetch a ticket with `gh issue view <n> --json number,title,body,labels,comments`.
- List open tickets with `gh issue list --state open`. Filter with `--label` as needed.
- Change labels with `gh issue edit <n> --add-label "…"` or `--remove-label "…"`.
- Explain the resolution with `gh issue comment <n> --body "..."` before running `gh issue close <n>`.

## Sub-issues and blockers

Use GitHub sub-issues and native dependencies. For the commands below, set
`repo=nasimpc/semantic_digital_twin_meshes`. Get the child or blocker's numeric
database ID with `gh api repos/$repo/issues/<n> --jq .id`.

- Link a child with `gh api --method POST repos/$repo/issues/<parent>/sub_issues -F sub_issue_id=<child-id>`.
- Add a blocker with `gh api --method POST repos/$repo/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-id>`.
- Count open blockers with `gh api repos/$repo/issues/<n> --jq .issue_dependencies_summary.blocked_by`.

If these features are unavailable, add `Part of #<parent>` and `Blocked by: #<n>`
as applicable at the top of the child issue. Work can start once all blockers close.

## Pull requests

**PRs as a request surface: no.** Keep external pull requests out of issue triage.

## Wayfinding

Use one `wayfinder:map` issue per effort. Link child tickets as sub-issues or
list them in a task list on the map. Label each child `wayfinder:research`,
`wayfinder:prototype`, `wayfinder:grilling`, or `wayfinder:task`.

Choose the first open, unassigned, unblocked child in map order. Claim it with
`gh issue edit <n> --add-assignee @me` before starting. Comment with the answer,
close the ticket, and add a summary and link under `## Decisions so far` on the map.
