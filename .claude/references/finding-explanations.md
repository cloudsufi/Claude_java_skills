# Explaining a finding simply

Used by `/code-review` and its seven reviewers. Every finding carries an `explain` object. The report shows it under the finding as "Explain it simply", with tabs for the plain-words explanation, an animated before-and-after sequence diagram, an optional animated diagram, the steps to reproduce and the fix plan.

The reader is a developer in their first year: they know Java syntax but not this codebase, its frameworks or the theory behind the finding. After reading the explanation and watching the animation, they should be able to say what goes wrong, show it happening, and fix it.

## How much to write

| Finding | `plain` | `problem` and `fix` | `impact`, `reproduce`, `expected`, `actual`, `plan` | `analogy`, `terms`, `reproduceCode`, `diagram` |
| --- | --- | --- | --- | --- |
| Priority 1 or 2, or any `bugs`, `nulls`, `security` or `reliability` finding | Required | Required | Required | Where they help (see below) |
| Priority 3 or 4 in the other areas | Required | Required, 3 to 6 steps each | Optional | Optional |

- **`reproduceCode`** is expected whenever a unit test, a `curl` call or a short command can show the problem. Use the test named in `validation` when there is one.
- **`diagram`** is expected when the problem is about something a call sequence doesn't show: state that changes over time, data flowing between stores, objects kept alive, two threads sharing a value, or a trust boundary.
- **`analogy`** helps for anything conceptual: concurrency, memory, security, idempotency, backpressure.
- **`terms`** explains every technical word the explanation uses that a first-year developer may not know.

## Writing rules

- **Use the real names.** Participants, messages and boxes use the class, method, field and endpoint names from the code, so the reader can find them.
- **Short sentences, everyday words.** Say what happens, then why it matters. Explain a term the first time it appears, or list it in `terms`.
- **One idea per step.** Each step's `message` is what happens; its `detail` is one sentence of narration in plain words ("The map has no entry for this id, so `get` returns null.").
- **Mark where it breaks and where it is fixed.** In `problem`, set `"bad": true` on the step where things go wrong and on the visible failure. In `fix`, set `"good": true` on the steps the change adds or changes.
- **Same scene, twice.** `problem` and `fix` use the same participants and the same start, so the reader can compare them side by side. Only what the fix changes differs.
- **Reproduction is real.** The steps start from a state the reader can create (a test, a request, a configuration) and end with what they will see. Don't claim the steps were run unless they were.
- **The plan is the order of work.** Three to seven steps: write the failing test, make the change, the things to check that the change could break, and how to confirm it. It agrees with `fix`, `fixCode` and `validation`.
- **Evidence still rules.** The explanation never adds a claim the finding doesn't make, and never states a guess as a fact.
- **Plain text only, no secrets.** Mask a secret as the first four characters followed by `***`.

## Shape

```json
"explain": {
  "plain": "What the code does today and what goes wrong, in three to five short sentences.",
  "analogy": "An everyday comparison, when it helps.",
  "impact": "Who notices and how: the user sees an error page, a nightly job stops, data is lost.",
  "terms": [{"term": "NullPointerException", "meaning": "The error Java throws when code uses a variable that points to nothing."}],
  "reproduce": ["Start the service with an empty order store.", "Send GET /orders/does-not-exist."],
  "expected": "A 404 Not Found response.",
  "actual": "A 500 Internal Server Error, and a NullPointerException in the log.",
  "reproduceCode": "@Test\nvoid unknownOrderIsNotFound() {\n  assertThat(repository.findOrder(\"missing\")).isEmpty();\n}",
  "problem": {
    "title": "What happens today",
    "participants": [
      {"id": "client", "name": "Client", "kind": "actor"},
      {"id": "ctrl", "name": "OrderController"},
      {"id": "repo", "name": "OrderRepository"}
    ],
    "steps": [
      {"kind": "call", "from": "client", "to": "ctrl", "message": "GET /orders/missing", "detail": "A client asks for an order id that doesn't exist."},
      {"kind": "call", "from": "ctrl", "to": "repo", "message": "findOrder(\"missing\")", "detail": "The controller asks the repository for the order."},
      {"kind": "return", "from": "repo", "to": "ctrl", "message": "null", "bad": true, "detail": "The map has no entry for this id, so get returns null and nothing warns the caller."},
      {"kind": "self", "from": "ctrl", "message": "order.getStatus()", "bad": true, "detail": "Calling a method on null throws a NullPointerException."},
      {"kind": "return", "from": "ctrl", "to": "client", "message": "500 Internal Server Error", "bad": true, "detail": "The client gets a server error instead of 'not found'."}
    ]
  },
  "fix": {
    "title": "After the fix",
    "participants": [
      {"id": "client", "name": "Client", "kind": "actor"},
      {"id": "ctrl", "name": "OrderController"},
      {"id": "repo", "name": "OrderRepository"}
    ],
    "steps": [
      {"kind": "call", "from": "client", "to": "ctrl", "message": "GET /orders/missing", "detail": "The same request."},
      {"kind": "call", "from": "ctrl", "to": "repo", "message": "findOrder(\"missing\")", "detail": "The same lookup."},
      {"kind": "return", "from": "repo", "to": "ctrl", "message": "Optional.empty()", "good": true, "detail": "The return type now says 'there may be no order', so the caller must handle that case."},
      {"kind": "frame", "type": "alt", "label": "order is missing"},
      {"kind": "return", "from": "ctrl", "to": "client", "message": "404 Not Found", "good": true, "detail": "The controller turns the empty result into a clear 404."},
      {"kind": "frameEnd"}
    ]
  },
  "diagram": {
    "title": "Where the null comes from", "caption": "One sentence on what to notice.",
    "nodes": [
      {"id": "map", "label": "orders map", "kind": "store"},
      {"id": "find", "label": "findOrder()"},
      {"id": "use", "label": "order.getStatus()", "bad": true, "detail": "The first place the null is used."}
    ],
    "edges": [
      {"from": "map", "to": "find", "label": "get(id) → null", "step": 1, "detail": "No entry, so the map returns null."},
      {"from": "find", "to": "use", "label": "returns null", "step": 2, "bad": true, "detail": "The null travels on to the caller unchecked."}
    ]
  },
  "plan": [
    "Write the test unknownOrderIsNotFound; it fails today with a NullPointerException.",
    "Change findOrder to return Optional<Order>, using Optional.ofNullable(orders.get(orderId)).",
    "Update the three callers: the controller maps an empty result to 404; the two services use orElseThrow with a clear message.",
    "Run the test suite, then the test above, which now passes.",
    "Search for other methods in the repository that return null, and note them as follow-ups."
  ]
}
```

- **`problem` and `fix`** are sequence diagrams. Participant `kind` is `class` (the default), `actor`, `external`, `database` or `queue`. Step `kind` is `call`, `return`, `async`, `self` (a call to itself; `to` may be left out), `note` (a remark over `from`, or spanning `from` to `to`), or one of the block markers `frame` (with `type` `alt`, `opt`, `loop` or `par`, and a `label`), `else` (with a `label`) and `frameEnd`. Every `frame` closes with `frameEnd`, and every `from` and `to` is a participant `id`. Keep each to 3 to 12 steps.
- **`diagram`** is boxes and arrows, laid out left to right. A node `kind` of `store` draws a rounded store; `bad` and `good` colour a node or an edge; `dashed` draws an edge dashed. Edges with a `step` number light up in that order when the reader presses Play, with `detail` as the narration. Keep it to about 10 boxes.
- Leave out any part the table above doesn't require and that has nothing real to say.

## What to show, by kind of finding

| Kind | `problem` shows | `diagram`, when useful |
| --- | --- | --- |
| Null or missing value | Where the null is produced, how it travels, where it explodes | Where the null comes from |
| Race condition, shared state | Two participants for the two threads, interleaved in the order that breaks; a `par` frame | The shared field, with both threads writing to it |
| Resource leak | Open, the exception, the close that never runs; repeat with a `loop` frame until the pool is empty | The pool, with connections that are never returned |
| Missing timeout or retry | The call that hangs, the threads that pile up waiting, the caller that gives up | Threads stuck behind one slow dependency |
| Injection or missing validation | Attacker input travelling unchanged from the request to the query, file or command | The trust boundary the input crosses |
| Not idempotent | The same message delivered twice, and the double charge or duplicate row | The stored state before and after the second delivery |
| JVM load | The hot loop creating objects on every call; a `loop` frame with the count | Objects created per request, and what keeps them alive |
| Design smell | The change that today has to touch several classes | Who depends on whom, before and after |
| Missing test or coverage | The bug that would pass unnoticed: the code path no test runs | The branches, covered and not covered |
| Documentation | A caller misusing the method because the contract isn't written | Optional |
| Formatter or PMD rule | The build or review step that fails, and what the rule protects against | Optional |
