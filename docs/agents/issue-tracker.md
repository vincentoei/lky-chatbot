# Issue tracker: GitHub

Issues and specs live in GitHub Issues for `vincentoei/lky-chatbot`.
Use the `gh` CLI from this repository.

## Conventions

- Create: `gh issue create --title "..." --body-file <file>`.
  Write multiline bodies to a temporary file.
- Read: `gh issue view <number> --json number,title,body,labels,comments`.
- List: `gh issue list --state open --json number,title,body,labels,comments`.
  Apply appropriate state and label filters.
- Update: `gh issue edit <number>`.
- Comment: `gh issue comment <number> --body-file <file>`.
- Apply or remove labels: `gh issue edit <number> --add-label "..."`
  or `--remove-label "..."`.
- Close: post the explanation as a comment, then run
  `gh issue close <number>`.

Use native GitHub sub-issues and issue dependencies when supported.
Otherwise, add `Part of #<parent>` and `Blocked by: #<number>` lines
to the child issue, and list children in the parent's task list.
An issue is unblocked when all its blockers are closed.

Before the first issue creation in a session, verify the target with
`gh repo view --json nameWithOwner`. It must be `vincentoei/lky-chatbot`.

## Pull requests as a triage surface

**PRs as a request surface: no.**

## Skill instructions

“Publish to the issue tracker” means create a GitHub issue.
“Fetch the relevant ticket” means read the GitHub issue and its comments.

## Wayfinding operations

The map is one issue labelled `wayfinder:map`, with Notes,
Decisions-so-far, and Fog sections. Link child tickets as sub-issues,
or use the task-list fallback above.

Label children `wayfinder:<type>`, where type is `research`,
`prototype`, `grilling`, or `task`.

The frontier is the first open child in map order with no assignee
and no open blockers. Claim it with
`gh issue edit <number> --add-assignee @me`.

Resolve a ticket by commenting with the answer, closing it, and
adding a concise finding plus link to the map's Decisions-so-far.
