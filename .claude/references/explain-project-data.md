# Project explanation data

Used by the `explain-project` command. The page `templates/project-explanation.html` draws everything from one JSON document in this shape. `scripts/fill-explanation.py` checks every cross-reference before it writes the page, so an id that doesn't match is caught, not drawn wrong.

## Rules for every part

- **Ids join the tabs together.** A class id is its fully qualified name (`com.acme.orders.service.OrderService`; a nested type is `com.acme.Outer.Inner`). Models, sequences, flows and participants have short ids of letters, digits, `-` and `_`. Every reference (`classId`, `ref`, `usedBy`, `from`, `to`, `operationId`, `x-handler`) must name an id that exists in the data.
- **Only what the code has.** Every class, field, method, relation, call and endpoint is read from the source. Anything inferred (a runtime URL, an example payload) is said to be an example.
- **No secrets.** Tokens, passwords, keys and real personal data never appear, even when they are in the repository. Example headers use `Bearer <token>`.
- **Plain text everywhere.** The page inserts text as text, so HTML in a string shows as HTML source. Use the `\n` escape for a line break where a field allows one.
- **Optional parts may be left out.** A tab with no data is not shown. Record why under `skipped`.

## Top level

```json
{
  "project": "order-service", "title": "Order Service", "branch": "main", "commit": "3f2a91c", "generated": "2026-03-14 10:15",
  "summary": "Three to five sentences: what the product does, for whom, and how it is built.",
  "stack": [{"name": "Spring Boot", "version": "3.3.4", "use": "HTTP API and dependency injection"}],
  "modules": [{"name": "order-core", "path": "order-core", "description": "Domain rules", "dependsOn": []}],
  "entryPoints": [{"name": "OrderController", "kind": "HTTP API", "classId": "com.acme.orders.web.OrderController", "description": "Accepts orders"}],
  "build": [{"task": "Build and test", "command": "./gradlew build"}],
  "glossary": [{"term": "SKU", "meaning": "Stock keeping unit: one sellable product variant"}],
  "skipped": [{"aspect": "OpenAPI", "reason": "The project neither serves nor calls an HTTP API."}],
  "limitations": ["Packages under com.acme.legacy were not read: 340 types, outside the scope given."],
  "architecture": {}, "models": {}, "classes": {}, "sequences": [], "apiFlows": [], "openapi": {}, "javadoc": {}
}
```

## `architecture`

```json
{
  "intro": "One or two sentences on what this tab shows.",
  "blocks": [
    {"type": "text", "title": "Shape", "text": "A paragraph."},
    {"type": "diagram", "title": "System context", "caption": "What to notice.", "mermaid": "flowchart TB\n  ..."},
    {"type": "table", "title": "Layers", "headers": ["Layer", "Packages", "Rule"], "rows": [["web", "com.acme.orders.web", "Calls services only"]]},
    {"type": "list", "title": "Cross-cutting concerns", "items": ["Configuration: ...", "Error handling: ..."]},
    {"type": "classes", "title": "Key classes", "items": ["com.acme.orders.service.OrderService"]},
    {"type": "code", "title": "Configuration keys", "code": "orders.payment.timeout=5s"},
    {"type": "callout", "tone": "warn", "text": "Something a reader must not miss."}
  ]
}
```

- `diagram` blocks are Mermaid, drawn from the templates in `references/design-diagrams.md` and following its syntax rules. Use the C4 flowchart templates for context, containers and components, and the component template for module dependencies.
- `classes` blocks show clickable links to the class diagram.
- `tone` is `info` or `warn`.

## `models`

```json
{
  "intro": "One or two sentences.",
  "items": [
    {
      "id": "Order", "name": "Order", "kind": "entity", "classId": "com.acme.orders.domain.Order",
      "package": "com.acme.orders.domain", "file": "src/main/java/com/acme/orders/domain/Order.java", "line": 14,
      "storage": "Table orders (PostgreSQL)", "description": "What one instance stands for.",
      "fields": [
        {"name": "orderId", "type": "UUID", "key": "PK", "required": true, "description": "Generated on save"},
        {"name": "lines", "type": "List<OrderLine>", "ref": "OrderLine"},
        {"name": "customerId", "type": "UUID", "key": "FK"}
      ],
      "relations": [{"to": "OrderLine", "type": "has-many", "label": "1..*"}],
      "usedBy": ["com.acme.orders.service.OrderService"],
      "example": {"orderId": "3fa85f64-5717-4562-b3fc-2c963f66afa6", "status": "NEW"}
    }
  ]
}
```

- `kind` is a short word shown as the stereotype and used as the filter: `entity`, `table`, `record`, `dto`, `event`, `message`, `enum`, `config`, `value`.
- `key` is `PK`, `FK` or `UK` where it applies. `required` marks a field that must be present.
- `ref` names the model (or class) a field's type points to; the type becomes a link.
- Relation `type` is `has-one`, `has-many`, `references`, `contains` (the other cannot exist alone) or `extends`. `label` overrides the drawn multiplicity.
- `classId` links the model to its class; leave it out for a table or message with no class.

## `classes`

```json
{
  "intro": "One or two sentences.",
  "items": [
    {
      "id": "com.acme.orders.service.OrderService", "name": "OrderService", "package": "com.acme.orders.service", "module": "order-core",
      "kind": "class", "stereotype": "service", "description": "First sentence of its Javadoc, or one plain sentence on its job.",
      "file": "order-core/src/main/java/com/acme/orders/service/OrderService.java", "line": 21,
      "fields": [{"name": "orderRepository", "type": "OrderRepository", "visibility": "private", "description": ""}],
      "methods": [{"name": "placeOrder", "signature": "placeOrder(OrderRequest request)", "returns": "Order", "visibility": "public", "description": "Validates, prices and saves an order."}]
    }
  ],
  "relations": [
    {"from": "com.acme.orders.service.OrderService", "to": "com.acme.orders.persistence.OrderRepository", "type": "association", "label": "stores through"},
    {"from": "com.acme.orders.service.StandardPricing", "to": "com.acme.orders.service.PricingPolicy", "type": "implements"},
    {"from": "com.acme.orders.domain.Order", "to": "com.acme.orders.domain.OrderLine", "type": "composition", "multiplicity": "1..*"}
  ]
}
```

- `kind` is `class`, `interface`, `abstract`, `enum`, `record` or `annotation`. `stereotype` is the role, if the code makes one clear: `controller`, `service`, `repository`, `entity`, `configuration`, `adapter`, `listener`, `scheduler`, `plugin`, `factory`, `exception`.
- `visibility` is `public`, `protected`, `package` or `private`. A method with no visibility counts as public.
- Generics are written `List~Order~` inside `fields`, `signature` and `returns`, as in the class-diagram rules.
- Enum constants are fields with a name and no type.
- `module` must match a `javadoc.modules[].name` for the "Open Javadoc" link to work.
- Relation `type`, with `from` and `to`:

| Type | From | To | Read as |
| --- | --- | --- | --- |
| `extends` | subclass | superclass | from extends to |
| `implements` | implementation | interface | from implements to |
| `composition` | whole | part | from creates and owns to; the part does not outlive it |
| `aggregation` | holder | held | from keeps to, which lives on its own |
| `association` | user | used | from has a field of type to |
| `dependency` | user | used | from uses to only in a parameter, local variable or return type |

## `sequences` and `apiFlows`

Both are lists of flows with the same shape. API flows add an `endpoint` and per-step HTTP traffic.

```json
{
  "id": "place-order", "title": "Place an order", "group": "Ordering",
  "description": "From the HTTP request to the saved order.", "trigger": "POST /orders from the web shop",
  "endpoint": {"method": "POST", "path": "/orders", "operationId": "placeOrder", "tag": "Orders"},
  "participants": [
    {"id": "shop", "name": "Web shop", "kind": "actor"},
    {"id": "api", "name": "OrderController", "classId": "com.acme.orders.web.OrderController"},
    {"id": "db", "name": "Order database", "kind": "database"},
    {"id": "pay", "name": "Payment provider", "kind": "external"}
  ],
  "steps": [
    {"kind": "call", "from": "shop", "to": "api", "message": "POST /orders",
     "http": {"request": {"method": "POST", "url": "/orders", "headers": {"Content-Type": "application/json"}, "body": {"customerId": "c-1"}}}},
    {"kind": "call", "from": "api", "to": "api", "message": "placeOrder(request)", "classId": "com.acme.orders.web.OrderController", "method": "placeOrder",
     "file": "src/main/java/com/acme/orders/web/OrderController.java", "line": 42, "detail": "One or two sentences on what happens and why."},
    {"kind": "note", "from": "api", "to": "db", "message": "The order is saved before payment, so a crash never loses it."},
    {"kind": "frame", "type": "alt", "label": "payment accepted"},
    {"kind": "return", "from": "api", "to": "shop", "message": "201 Created", "http": {"response": {"status": 201, "body": {"orderId": "o-1"}}}},
    {"kind": "else", "label": "payment declined"},
    {"kind": "return", "from": "api", "to": "shop", "message": "402 Payment Required", "http": {"response": {"status": 402}}},
    {"kind": "frameEnd"}
  ]
}
```

- Participant `kind` is `class` (the default), `actor`, `external`, `database` or `queue`. A participant with `classId` opens that class when clicked.
- Step `kind`: `call` (solid arrow), `return` (dashed), `async` (open arrow), `self` (a call to itself; `to` may be left out), `note` (over `from`, or spanning `from` to `to`), and the block markers `frame`, `else` and `frameEnd`. Frame `type` is `alt`, `opt`, `loop`, `par`, `critical` or `break`; every `frame` closes with `frameEnd`.
- `classId` and `method` name the code that runs at the step; `file` and `line` point at it. `detail` explains the step and shows in the side panel.
- `http.request` has `method`, `url`, `headers` and `body`; `http.response` has `status`, `description`, `headers` and `body`. A body may be a JSON value or a string. Bodies are examples built from the real request and response types.
- `endpoint.operationId` must exist in `openapi`, so "Open in OpenAPI" works. `group` (or `endpoint.tag`) groups the list on the left.
- Keep a flow to about 25 steps. Split a longer one.

## `openapi`

A complete OpenAPI 3.0.3 document, as an object, built from the code:

- `info.title`, `info.version` (the project version) and `info.description`, which says whether the API is served by this project, called by it, or both.
- `servers` from configuration (`server.port`, base paths, client base URLs), marked as examples where they depend on the environment.
- One operation per endpoint with `operationId`, `tags`, `summary`, `description`, `parameters`, `requestBody` and `responses`, including error responses the code produces (exception handlers, explicit status codes).
- `components.schemas` for request and response types, with `required`, `enum`, `format` and `description` from the code and its validation annotations. Refer to them with `$ref`.
- `x-handler` on an operation names the class id that handles it.
- An API the project **calls** goes in the same document: give its operations the tag `Called: <system>`, add `"x-direction": "consumed"`, and put that system's base URL in the operation's own `servers`.

## `javadoc`

```json
{
  "generated": true,
  "note": "Generated from the build's javadoc task on 2026-03-14. 3 Javadoc warnings were ignored.",
  "command": "./gradlew javadoc --init-script .claude/scripts/explain-javadoc.gradle --continue",
  "modules": [{"name": "order-core", "path": "javadoc/order-core/index.html"}]
}
```

- `path` is relative to the page, so the Javadoc folder must sit beside it.
- When Javadoc could not be generated, set `generated` to `false`, leave `modules` empty and say why in `note`. The tab then shows a searchable index of the classes from `classes`.
