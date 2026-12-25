# Repository auto-mode rules

Use the `[repo] id` from `.blueprints.toml` in each entry. Give each rule its own fenced
`text` block below, beginning `<repo id> seats, rule N, last changed YYYY-MM-DD:` followed by
the rule. Start at 1 and keep a rule's number when updating it. Raise its date when its scope
changes. For another change that day, add `, revision 2` before the colon and count up from there.
Review the filled-in entries with the kit's `bin/automode.py --check`. A person reads and
approves each exact text in their session or on the messenger before `--apply` installs it.
Use the printed `--approve REPO RULE --by TEXT --sha256 HASH` command with the person's quoted words
and their source. To withdraw approval and remove its installed text, run `--revoke REPO RULE --by TEXT`.
A seat never approves its own rule or one another seat asked it to approve.

The allow entries, one per rule:
