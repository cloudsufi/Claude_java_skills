# Claude Java toolkit

A `.claude` folder for Java projects: two skills, four slash commands and seven review agents for Claude Code. Copy the folder into a Java repository and Claude Code picks it up; nothing has to be installed.

| Piece | Name | What it does |
| --- | --- | --- |
| Skill | `java-coding` | Clean-code rules Claude follows whenever it writes or changes Java |
| Skill | `keep-docs-current` | Keeps `CLAUDE.md`, `README.md`, API docs and Javadoc in step with the code before every commit or push |
| Command | `/commit-msg` | Writes a commit message: what changed, where, why, impact, security and scalability |
| Command | `/java-design` | Turns a use case into a full design (C4, UML, data model, decisions, plan) as an HTML document |
| Command | `/explain-project` | Explains the existing codebase as an interactive HTML page: data models, architecture, UML class and sequence diagrams, animated API flows, OpenAPI and Javadoc |
| Command | `/code-review` | Runs the quality gates, reviews the code with seven parallel reviewers, and writes an HTML report |
| Agents | `java-*-reviewer` | The seven read-only reviewers that `/code-review` starts |

## Install

Copy the `.claude` folder into the root of the repository you want to use it in, then commit it so the whole team gets it.

```bash
git clone https://github.com/cloudsufi/Claude_java_skills.git
cp -r Claude_java_skills/.claude /path/to/your-repo/
```

- If the target repository already has a `.claude` folder, copy the sub-folders into it instead of replacing it: `skills/`, `commands/`, `agents/`, `templates/`, `references/` and `scripts/`.
- Start a new Claude Code session afterwards so the skill, commands and agents are loaded.
- To update later, copy the folder again. The toolkit keeps no state in `.claude`.

## What is in the folder

```text
.claude/
  skills/java-coding/SKILL.md          the coding skill
  skills/keep-docs-current/SKILL.md    keeps CLAUDE.md, README, API docs and Javadoc current
  commands/commit-msg.md               /commit-msg
  commands/code-review.md              /code-review
  commands/java-design.md              /java-design
  commands/explain-project.md          /explain-project
  agents/java-correctness-reviewer.md  bugs, null safety, concurrency, errors
  agents/java-docs-reviewer.md         Javadoc and API docs
  agents/java-design-reviewer.md       SOLID, smells, patterns, refactoring options
  agents/java-jvm-reviewer.md          object churn and memory
  agents/java-reliability-reviewer.md  timeouts, retries, backpressure, shutdown
  agents/java-security-reviewer.md     OWASP-aligned security
  agents/java-test-reviewer.md         coverage and test quality
  templates/code-review-report.html    the HTML report page
  templates/design-report.html         the HTML design document page
  templates/project-explanation.html   the HTML project explanation page
  templates/assets/mermaid.min.js      Mermaid 11 (MIT licence), draws the design diagrams offline
  references/design-diagrams.md        tested diagram templates: C4, UML, data model
  references/explain-project-data.md   the data shape behind the project explanation page
  references/secure-java-snippets.md   verified hardened-XML and AES-GCM code
  references/finding-explanations.md   how each review finding is explained simply
  references/quality/                  the shared PMD rulesets and quality-gates.gradle (PMD + JaCoCo)
  scripts/fill-explanation.py          checks explanation data and writes the page
  scripts/explain-javadoc.gradle       Gradle init script: Javadoc without failing on doc errors
```

## The `java-coding` skill

Claude loads this skill on its own before it writes, edits, refactors or fixes a `.java` file; you don't type anything. It covers:

- thinking about security and maintainability before changing anything;
- small methods, at most three parameters (more go in a parameter object), and no boolean flag parameters;
- names taken from the use case, and variables named after their type with context (`Invoice overdueInvoice`);
- null safety and correct use of `Optional`;
- design patterns where they remove real complexity, and code built so a new implementation can replace an approach;
- number, text, collection and threading traps, such as recording a result before waking whoever waits for it;
- package direction, and what may change in a library's public API;
- Javadoc on every class and every method at every access level, with examples;
- the formatter, PMD and coverage gates, and never loosening a gate to get a green build.

The repository's own rules always win over the skill's defaults.

## The `keep-docs-current` skill

Claude loads this skill on its own before it commits, pushes or opens a pull request for a change to code, build, configuration or an API, and when asked to create or refresh `CLAUDE.md` or `README.md`. It:

- works out what the commit or push changes, and maps each change to the documents it makes stale;
- updates `CLAUDE.md` (what the repository is, build and test commands, layout, how it works, configuration, quality gates, conventions), `README.md`, API descriptions and Javadoc;
- regenerates generated documents with their build task instead of editing them by hand;
- checks that every command, path, class and configuration key named in a changed document exists;
- puts the documentation in the same commit as the code, and reports what was updated and what could not be.

`/commit-msg` uses the same mapping and lists stale documents before writing the message.

A skill guides Claude; it does not block a push made outside Claude. To enforce it for every push, add a CI check, for example one that fails when source files change but no document does, or a Javadoc build with warnings treated as errors.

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

## `/java-design`

Turns a use case into a design document. The use case can be a markdown file or a sentence or two typed after the command.

```text
/java-design docs/use-cases/place-order.md      design from a file
/java-design "Let a customer cancel a paid order and get a refund"
/java-design c4 data docs/use-cases/export.md   only the architecture and the data model
/java-design com.acme.orders as-is              document the design that already exists
```

It reads the use case, grounds the design in the repository (modules, existing types, conventions), asks up to five questions if something essential is missing, and then writes `design/<project>_<use-case>_<timestamp>.html`, next to `src`. It never edits code.

The document has an overview page and one tab per aspect. An aspect that has nothing real to say for the use case is left out, and the overview lists it with the reason.

| Tab | What it holds |
| --- | --- |
| Requirements | Functional requirements with acceptance criteria, non-functional targets, and a trace to components and tests |
| C4 architecture | Context, container and component diagrams |
| Use cases | Actors and goals, with a use-case diagram |
| Class design | Class diagrams, responsibilities, patterns and a SOLID check |
| Sequences | One sequence diagram per important flow, including a failure path |
| States, Activity | State and activity diagrams where something has a life cycle or a process |
| Components and deployment | Modules, dependency direction and where each part runs |
| Data model | Entity-relationship diagram, keys, indexes and migration |
| API and contracts | Interfaces, endpoints or events, and configuration keys |
| Decisions | One record per decision: context, alternatives and consequences |
| Security, reliability and performance | Threats and controls, failure handling, load and memory |
| Test strategy | What is tested at which level, and the cases that must exist |
| Delivery plan | Stories and tasks in build order, with acceptance criteria and sizes |
| Risks and open questions | Each with a mitigation or an owner |

- **Diagrams** can be zoomed, opened full screen, and their Mermaid source copied. They are drawn by the Mermaid library, which the command copies to `design/assets/`, so documents work offline as long as that folder stays beside them.
- **Tracking tags:** every requirement, decision, risk, open question and task has a `<PROJECT>-<epoch milliseconds>` tag with a "Copy tag" button and a Jira box, the same as review findings.
- **Search** covers the whole document and shows on each tab how many matches it has. The theme button and "Print or save as PDF" are in the header and filter bar.
- **Commit the `design/` folder** with the code; unlike review reports, design documents are worth keeping.

## `/explain-project`

Explains the codebase as it is, for someone who has never seen it. It reads the code, the build and the existing documents, and writes `product-explanation/<project>_<timestamp>.html`, next to `src`. It never edits code.

```text
/explain-project                        the whole project
/explain-project order-core             one module
/explain-project classes sequences      only those tabs
/explain-project private                Javadoc with private members too
/explain-project no-javadoc             don't run the build
```

| Tab | What it holds |
| --- | --- |
| Overview | Purpose, technology, modules, entry points, build commands and a glossary |
| Data models | Entities, tables, DTOs, events and enums as a clickable diagram with fields, keys and relations |
| Architecture | C4 context, container and component diagrams, module dependencies, layers and cross-cutting concerns |
| Class diagram | An interactive UML class diagram: drag, zoom, click a class for its members and Javadoc, filter by package or relation, double-click to focus on its neighbours, download as SVG |
| Sequence diagrams | The important flows as UML sequence diagrams that play step by step, with each message linked to its class and `file:line` |
| API flows | Each endpoint's flow, animated, showing the HTTP request and response at every step |
| OpenAPI | An OpenAPI 3.0.3 document for the API the project serves or calls, browsable in the page and saved as `<page>_openapi.json` |
| Javadoc | The Javadoc generated by the build, with a searchable type index |

- **Everything links:** a class name anywhere opens it in the class diagram; a model, an endpoint or a flow opens in its own tab, and the search box in the header jumps to any of them. Links such as `#classes/com.acme.orders.service.OrderService` open the page at that item.
- **Light and dark themes** share the setting with the review and design pages.
- **The data is kept** as `product-explanation/<project>_<timestamp>.json`. A script checks every cross-reference in it before the page is written.
- **Javadoc** is generated with the project's own build and copied to `product-explanation/javadoc/`. A Gradle init script stops Javadoc errors from failing the run, so no build file is changed. If the build can't run, the tab shows a type index taken from the source instead.
- **Works offline,** as long as the `assets/` and `javadoc/` folders stay beside the page. `product-explanation/` is ignored by git in every repository and is never committed: it is large and regenerated by each run. To share it, send the folder.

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
3. Re-checks the findings against the code, merges duplicates, and gives each a priority (P1 Blocker, P2 Major, P3 Minor, P4 Low) and a confidence.
4. Writes the HTML report and a short summary in the chat.

| Word in the input | Effect |
| --- | --- |
| `gates`, `docs`, `nulls`, `design`, `jvm`, `reliability`, `tests`, `security` | Review only that area (several may be combined) |
| `format` | Run `spotlessApply` after the report is written |
| `no-report` | Skip the HTML file |

The command never edits code by hand. It writes the report, and runs the formatter only when asked.

### What the reviewers look for beyond the usual

- **Number, text and collection traps:** overflow, silent narrowing, `BigDecimal` equality, default charset and locale, changing a collection while iterating, ignored return values.
- **Concurrency step by step:** which lock protects each shared field, lost signals, `close` racing with work, futures nobody completes.
- **A library's public API** against its last release: what breaks callers, with or without a compile error.
- **Packages and dependencies:** cycles, direction, unused or undeclared libraries, silent version conflicts.
- **The change itself:** does it do what it says, what did it remove, and were tests weakened.

### No data on disk

Every review, full or focused, looks for data written to disk: state files, caches, schemas, spill and temporary files, wire traces and record dumps, also when a setting has to turn them on. Each one is a Blocker, listed before everything else. The fix is to remove it or keep the data in memory. Record values in log statements are a Major finding, because logs end up in files.

The build stops it too: the shared PMD ruleset has the rule `DataOnDisk`, so `./gradlew check` fails on production code that creates or writes a file. Reading a file is fine. No suppression is accepted, in a library either.

`ucp-emulator-server` is not reviewed: it simulates a source for tests and is never deployed.

### Libraries and unused code

By default a module is an *implementor* (an application, service, connector or adapter), and code nobody calls is a finding, public or not. A library or framework is different: its callers are in other repositories. Declare it on a line of its own in that repository's `CLAUDE.md`:

```text
Module role: library
```

With several modules, name the one that is a library: `Module role of <module>: library`. Public and protected API is then not reported as unused only because nothing calls it. Everything else is reviewed as strictly as before, including unused private code, commented-out code, and defects in code nobody calls.

Don't declare an application, service, connector or adapter a library, even if it publishes a jar. The review checks the declaration against the code, ignores a wrong one and reports it.

### The report

Each review writes `review/<project>_<timestamp>.html` at the top of the project, next to `src`, for example `review/order-service_14-03-2026_10-15-02.html` (day first; dashes in the time because Windows does not allow `:` in file names). Design documents and explanation pages use the same timestamp. Open it in any browser.

- **Summary page:** overall score and grade, verdict, findings per priority, test coverage against the enforced minimums, least-covered classes, score per area, gate results, and every change in priority order.
- **Interactive charts on the summary:** findings by area and by class as stacked bars split by priority, and a class-by-area heat map. Hovering a bar or cell shows its count; clicking it lists exactly those findings.
- **Filters that apply everywhere:** search, priority, class, confidence and "hide resolved". The tab counts and the charts update to show what matches.
- **An "All findings" tab, and one tab per area:** Bugs, Null safety, Security, Reliability, Quality gates, Tests and coverage, Documentation, Design and code smells, JVM load, Improvements.
- **Each finding:** the class, file and line, why it matters, the code of concern with the problem lines highlighted, the suggested change, and the test that would prove the fix.
- **"Explain it simply" under each finding,** written for a developer in their first year: the problem in plain words with an everyday comparison and who notices it, steps to reproduce with expected and actual results (and a test to try), animated sequence diagrams of what happens today and after the fix, played side by side with a narration line per step and the failing and fixed steps in red and green, an animated diagram where state, data flow, threads or object lifetimes matter, and the fix as an ordered plan. Blockers, Majors and every bug, null-safety, security or reliability finding get all of it; the rest get the plain words and the before-and-after animation.
- **Working through it:** a light and dark theme button, and a "Resolved" tick box per finding (remembered in that browser) with a progress bar on the summary.

Reports are never overwritten or deleted by the command; delete them when you are done with them.

### Tracking tags

Every finding has a tag that is unique across all reports, in the form `<PROJECT>-<epoch milliseconds>`, for example `ORDER-SERVICE-1773483302345`. Quote it in a Jira ticket, a commit message or a pull request. Each finding in the report has a "Copy tag" button and a box to note the Jira ticket raised for it, and opening the report with `#<tag>` on the end of its address jumps to that finding.

### Stateless, and no excuses

- **Every review starts from nothing.** It judges the code as it is now, reads no earlier report and keeps no list between runs.
- **Every finding has to be fixed, P1 to P4.** The priority says what to fix first, never whether. There is no whitelist, no waiver and no "accepted" finding, and no comment, ticket or `CLAUDE.md` excuses one.
- **In return the review reports only what is really wrong.** Matters of taste are left out, and a finding that the code proves wrong is dropped.
- **The verdict is Approve only with no finding at all.**

Reports are never committed. Add this line to the project's `.gitignore`:

```text
/review/
```

## Shared quality gates

`.claude/references/quality/` holds the one PMD ruleset for main sources, the one for test sources, and `quality-gates.gradle`, which wires PMD 7.26.0 and JaCoCo into a build the same way everywhere:

- PMD on every source set; any violation fails the build.
- JaCoCo with at least 80% instruction and 70% branch coverage per module; a repository may add stricter rules, not weaker ones.
- A module that ran no tests fails, instead of its coverage check being skipped.
- `verifyQualityConfig` fails `check` when the repository's copies differ from the canonical ones.
- The build environment is pinned: Gradle 8.10.2 and a Java 17 toolchain for compiling and running. A build with any other version stops on its first task (`ucp-emulator-server` alone uses Gradle 8.14.3, which Spring Boot 4.1 needs).

Every jar a build makes holds only what runs it: classes, the resources the code reads, service registrations, licences and (for a Spring Boot jar) its runtime libraries. The `.claude` toolkit, review reports, generated pages, documentation, presentation material and source-only files are excluded from every jar except the `-sources` and `-javadoc` ones, and `verifyJarContents`, part of `check`, fails a build whose jar holds any of them.

`connector-jar.gradle` is the one definition of an adapter's deployable jar (`./gradlew connectorJar`). It holds only the module's, ucp-core's and the upi modules' classes, plus third-party libraries GoldenGate does not provide (with their licences) and merged service registrations: never the Connect SDK, Jackson, SLF4J, tests, docs or sample configuration. `verifyConnectorJar`, part of `check`, inspects the built jar and checks with `jdeps` that nothing it needs is missing.

To use them, copy the three files and apply the script:

```bash
mkdir -p config/pmd
cp .claude/references/quality/pmd-ruleset*.xml config/pmd/
cp .claude/references/quality/quality-gates.gradle config/
```

```groovy
apply from: 'config/quality-gates.gradle'                                  // single-module build
subprojects { apply from: rootProject.file('config/quality-gates.gradle') } // multi-module build
```

`/code-review` reports a switched-off gate, a lowered minimum, a skipped coverage check or a drifted copy as a Major finding.

## Things to know

- **`/code-review` shares its name with a command built into Claude Code.** A project command with the same name is expected to take its place in that repository. If you want to keep the built-in one, rename `commands/code-review.md` to `java-code-review.md`.
- **The gates need the build.** Spotless, PMD and JaCoCo are run through Gradle (`./gradlew`) or Maven (`./mvnw`). A gate the build doesn't have is reported as a finding, not silently skipped.
- **A full review of a module starts seven agents,** which uses noticeably more tokens than a single pass. For three files or fewer the command reviews inline. The plain-language explanation and animations on every finding add to that, most for reviews with many Blockers and Majors.
- **The reviewers read the working tree.** For a branch or pull request that isn't checked out, the command does the review itself rather than starting the agents.
- **JVM findings are read from the code, not measured.** The report says so, and names the measurement (JFR, GC log, `jcmd`) that would confirm them.

## Working on this repository

See [`CLAUDE.md`](CLAUDE.md) for the conventions the files follow and how to test a change.
