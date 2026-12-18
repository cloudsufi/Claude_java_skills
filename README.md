# Claude Java toolkit

A `.claude` folder for Java projects: one coding skill, two slash commands and seven review agents for Claude Code. Copy the folder into a Java repository and Claude Code picks it up; nothing has to be installed.

| Piece | Name | What it does |
| --- | --- | --- |
| Skill | `java-coding` | Clean-code rules Claude follows whenever it writes or changes Java |
| Command | `/commit-msg` | Writes a commit message: what changed, where, why, impact, security and scalability |
| Command | `/code-review` | Runs the quality gates, reviews the code with seven parallel reviewers, and writes an HTML report |
| Agents | `java-*-reviewer` | The seven read-only reviewers that `/code-review` starts |

## Install

Copy the `.claude` folder into the root of the repository you want to use it in, then commit it so the whole team gets it.

```bash
git clone https://github.com/cloudsufi/Claude_java_skills.git
cp -r Claude_java_skills/.claude /path/to/your-repo/
```

- If the target repository already has a `.claude` folder, copy the sub-folders into it instead of replacing it: `skills/`, `commands/`, `agents/`, `templates/` and `references/`.
- Start a new Claude Code session afterwards so the skill, commands and agents are loaded.
- To update later, copy the folder again. The toolkit keeps no state in `.claude`.

## What is in the folder

```text
.claude/
  skills/java-coding/SKILL.md          the coding skill
  commands/commit-msg.md               /commit-msg
  commands/code-review.md              /code-review
  agents/java-correctness-reviewer.md  bugs, null safety, concurrency, errors
  agents/java-docs-reviewer.md         Javadoc and API docs
  agents/java-design-reviewer.md       SOLID, smells, patterns, refactoring options
  agents/java-jvm-reviewer.md          object churn and memory
  agents/java-reliability-reviewer.md  timeouts, retries, backpressure, shutdown
  agents/java-security-reviewer.md     OWASP-aligned security
  agents/java-test-reviewer.md         coverage and test quality
  templates/code-review-report.html    the HTML report page
  references/secure-java-snippets.md   verified hardened-XML and AES-GCM code
```

## The `java-coding` skill

Claude loads this skill on its own before it writes, edits, refactors or fixes a `.java` file; you don't type anything. It covers:

- thinking about security and maintainability before changing anything;
- small methods, at most three parameters (more go in a parameter object), and no boolean flag parameters;
- names taken from the use case, and variables named after their type with context (`Invoice overdueInvoice`);
- null safety and correct use of `Optional`;
- design patterns where they remove real complexity, and code built so a new implementation can replace an approach;
- Javadoc on every class and every method at every access level, with examples;
- the formatter, PMD and coverage gates, and never loosening a gate to get a green build.

The repository's own rules always win over the skill's defaults.

## `/commit-msg`

Writes a commit message for the staged changes in the style the repository already uses.

| Sub-command | What it does |
| --- | --- |
| *(none)* | A message for the staged changes |
| `all` | A draft for every change in the working tree |
| `split` | Groups mixed work into separate commits, with a message for each |
| `short` | A subject and at most three body lines |
| `last` | A better message for the most recent commit (shown only) |
| `commit` | Makes the commit after showing the message |

Examples: `/commit-msg`, `/commit-msg ABC-123 commit`, `/commit-msg split`.

The message has a subject, the reason for the change, and `Changes`, `Impact`, `Security`, `Scalability` and `Tests` sections. A section with nothing to say is left out.

## `/code-review`

Reviews a file, package, module, the uncommitted diff, a branch or a pull request.

```text
/code-review                         the uncommitted changes, or else the branch
/code-review src/main/java/com/acme  a package
/code-review 42 security             pull request 42, security only
/code-review jvm design format       two focus areas, then run the formatter
```

**What every review does**

1. Runs Spotless, PMD and JaCoCo (and `javadoc` where the build has it). These are never skipped.
2. Starts the reviewers in parallel. A full review runs all seven; a focus word runs only the matching ones.
3. Re-checks the findings against the code, merges duplicates, and gives each a priority (P1 Blocker, P2 Major, P3 Minor, P4 Optional) and a confidence.
4. Leaves out findings that are on the whitelist.
5. Writes the HTML report and a short summary in the chat.

| Word in the input | Effect |
| --- | --- |
| `gates`, `docs`, `nulls`, `design`, `jvm`, `reliability`, `tests`, `security` | Review only that area (several may be combined) |
| `format` | Run `spotlessApply` after the report is written |
| `no-report` | Skip the HTML file |

The command never edits code by hand. It writes the report and the whitelist file, and runs the formatter only when asked.

### The report

Each review writes `review/<project>_<timestamp>.html` at the top of the project, next to `src`. Open it in any browser.

- **Summary page:** overall score and grade, verdict, findings per priority, test coverage against the enforced minimums, least-covered classes, score per area, gate results, and every change in priority order.
- **Interactive charts on the summary:** findings by area and by class as stacked bars split by priority, and a class-by-area heat map. Hovering a bar or cell shows its count; clicking it lists exactly those findings.
- **Filters that apply everywhere:** search, priority, class, confidence and "hide resolved". The tab counts and the charts update to show what matches.
- **An "All findings" tab, and one tab per area:** Bugs, Null safety, Security, Reliability, Quality gates, Tests and coverage, Documentation, Design and code smells, JVM load, Improvements.
- **Each finding:** the class, file and line, why it matters, the code of concern with the problem lines highlighted, the suggested change, and the test that would prove the fix.
- **Working through it:** a light and dark theme button, and a "Resolved" tick box per finding (remembered in that browser) with a progress bar on the summary.

Reports are never overwritten or deleted by the command; delete them when you are done with them.

### Tracking tags

Every finding has a tag that is unique across all reports, in the form `<PROJECT>-<epoch milliseconds>`, for example `ORDER-SERVICE-1773483302345`. Quote it in a Jira ticket, a commit message or a pull request. Each finding in the report has a "Copy tag" button and a box to note the Jira ticket raised for it, and opening the report with `#<tag>` on the end of its address jumps to that finding.

### The whitelist

When the team decides not to fix a finding, it can be accepted. Accepted findings are kept in `review/whitelist.json` and are not raised again until the entry is removed.

| Sub-command | What it does |
| --- | --- |
| `/code-review whitelist <tag> <ticket> <reason>` | Accepts the finding with that tag |
| `/code-review unwhitelist <tag or ticket>` | Removes the entry; the finding is reported again |
| `/code-review whitelist list` | Shows all entries |

A reason is required, and a blocker or security finding needs explicit confirmation. The whitelist changes what the review reports, not what the build enforces.

Add this line to the project's `.gitignore` so the reports stay local while the team shares one whitelist:

```text
review/*.html
```

## Things to know

- **`/code-review` shares its name with a command built into Claude Code.** A project command with the same name is expected to take its place in that repository. If you want to keep the built-in one, rename `commands/code-review.md` to `java-code-review.md`.
- **The gates need the build.** Spotless, PMD and JaCoCo are run through Gradle (`./gradlew`) or Maven (`./mvnw`). A gate the build doesn't have is reported as a finding, not silently skipped.
- **A full review of a module starts seven agents,** which uses noticeably more tokens than a single pass. For three files or fewer the command reviews inline.
- **The reviewers read the working tree.** For a branch or pull request that isn't checked out, the command does the review itself rather than starting the agents.
- **JVM findings are read from the code, not measured.** The report says so, and names the measurement (JFR, GC log, `jcmd`) that would confirm them.

## Working on this repository

See [`CLAUDE.md`](CLAUDE.md) for the conventions the files follow and how to test a change.
