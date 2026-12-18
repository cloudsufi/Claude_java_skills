# Design diagram templates

Used by the `java-design` command. Every template below is Mermaid and was rendered with Mermaid 11. Copy the shape, replace the names with the real ones, and keep to the syntax shown; anything fancier risks a diagram that doesn't draw.

## Rules for every diagram

- **One concern per diagram, and at most about 15 elements.** Split a bigger picture into several diagrams rather than shrinking the text.
- **Names match the design everywhere.** A class, component or table has the same name in every diagram, table and paragraph.
- **Mark what is new.** In a design for an existing system, show planned elements with `(new)` in the label, or the `new` style class where the template has one.
- **Labels are short.** Put detail in the caption or the text, not in the box.
- **Quote any label with brackets, parentheses, colons or commas:** `a["read(cursor)"]`, never `a[read(cursor)]`.
- **Never use `end` as a node, state or participant name;** it closes a block. Use `done` or `finish`.
- **No HTML in labels** except `<br/>` in flowchart labels.
- **No semicolon in a sequence message;** reword it.
- **Generics in a class diagram are `List~Order~`,** never `List<Order>`.

## C4 architecture: shared conventions

The three C4 levels are drawn as flowcharts with C4 shapes and colours, because they lay out more reliably than Mermaid's experimental C4 syntax. Every box has three lines: the name, the kind in square brackets (with the technology, from level 2 down), and one line on what it does. Every arrow says what flows and, where it matters, the protocol. End every C4 diagram with the style lines it uses, exactly as written here:

```text
  classDef person fill:#08427b,stroke:#052e56,color:#ffffff
  classDef system fill:#1168bd,stroke:#0b4884,color:#ffffff
  classDef external fill:#6b6b6b,stroke:#4a4a4a,color:#ffffff
  classDef container fill:#2f74c0,stroke:#1f5490,color:#ffffff
  classDef component fill:#85bbf0,stroke:#5a93cc,color:#0b0b0b
  classDef store fill:#2f74c0,stroke:#1f5490,color:#ffffff
```

## C4 level 1: system context

Who uses the system, and which other systems it talks to.

```mermaid
flowchart TB
  customer(["Customer<br/>[Person]<br/>Places and tracks orders"]):::person
  support(["Support agent<br/>[Person]<br/>Resolves order problems"]):::person
  orders["Order Service<br/>[Software system]<br/>Accepts, prices and tracks orders"]:::system
  payments["Payment Provider<br/>[External system]<br/>Takes card payments"]:::external
  warehouse["Warehouse System<br/>[External system]<br/>Picks and ships goods"]:::external
  customer -- "Places orders<br/>HTTPS" --> orders
  support -- "Looks up orders<br/>HTTPS" --> orders
  orders -- "Requests payment<br/>HTTPS/JSON" --> payments
  orders -- "Sends shipment requests<br/>Queue" --> warehouse
  classDef person fill:#08427b,stroke:#052e56,color:#ffffff
  classDef system fill:#1168bd,stroke:#0b4884,color:#ffffff
  classDef external fill:#6b6b6b,stroke:#4a4a4a,color:#ffffff
```

## C4 level 2: containers

The deployable parts inside the system, and the protocols between them.

```mermaid
flowchart TB
  customer(["Customer<br/>[Person]<br/>Places and tracks orders"]):::person
  subgraph orders["Order Service [Software system]"]
    api["Order API<br/>[Container: Java 21, HTTP]<br/>Validates and accepts orders"]:::container
    worker["Fulfilment Worker<br/>[Container: Java 21]<br/>Processes accepted orders"]:::container
    db[("Order Database<br/>[Container: PostgreSQL]<br/>Orders, lines, status history")]:::store
    queue[["Order Events<br/>[Container: message queue]<br/>One event per status change"]]:::store
  end
  payments["Payment Provider<br/>[External system]<br/>Takes card payments"]:::external
  customer -- "Places orders<br/>HTTPS/JSON" --> api
  api -- "Reads and writes<br/>JDBC" --> db
  api -- "Publishes order-accepted" --> queue
  queue -- "Delivers events" --> worker
  worker -- "Updates status<br/>JDBC" --> db
  worker -- "Requests payment<br/>HTTPS/JSON" --> payments
  classDef person fill:#08427b,stroke:#052e56,color:#ffffff
  classDef external fill:#6b6b6b,stroke:#4a4a4a,color:#ffffff
  classDef container fill:#2f74c0,stroke:#1f5490,color:#ffffff
  classDef store fill:#2f74c0,stroke:#1f5490,color:#ffffff
```

## C4 level 3: components

The main building blocks inside one container.

```mermaid
flowchart TB
  subgraph api["Order API [Container]"]
    controller["OrderController<br/>[Component: HTTP handler]<br/>Parses and validates requests"]:::component
    service["OrderService<br/>[Component: service]<br/>Applies the ordering rules"]:::component
    pricing["PricingPolicy<br/>[Component: strategy]<br/>Calculates the amount due"]:::component
    repo["OrderRepository<br/>[Component: repository]<br/>Stores and loads orders"]:::component
    publisher["OrderEventPublisher<br/>[Component: adapter]<br/>Publishes status changes"]:::component
  end
  db[("Order Database<br/>[Container: PostgreSQL]")]:::store
  queue[["Order Events<br/>[Container: message queue]"]]:::store
  controller -- "Calls" --> service
  service -- "Prices with" --> pricing
  service -- "Saves through" --> repo
  service -- "Announces through" --> publisher
  repo -- "Reads and writes<br/>JDBC" --> db
  publisher -- "Publishes" --> queue
  classDef component fill:#85bbf0,stroke:#5a93cc,color:#0b0b0b
  classDef store fill:#2f74c0,stroke:#1f5490,color:#ffffff
```

## Use cases

Mermaid has no use-case diagram, so this is a flowchart in the same shape: actors outside, goals inside the system boundary.

```mermaid
flowchart LR
  customer(["Customer"])
  support(["Support agent"])
  subgraph system["Order Service"]
    place(("Place an order"))
    track(("Track an order"))
    cancel(("Cancel an order"))
    refund(("Refund an order"))
  end
  customer --> place
  customer --> track
  customer --> cancel
  support --> track
  support --> refund
  cancel -. "includes" .-> refund
```

## Class diagram

Types, their key members and how they relate. Show only the members that matter to the design.

```mermaid
classDiagram
  direction LR
  class OrderService {
    -OrderRepository orderRepository
    -PricingPolicy pricingPolicy
    +placeOrder(OrderRequest orderRequest) Order
    +cancelOrder(OrderId orderId) void
  }
  class PricingPolicy {
    <<interface>>
    +calculateAmountDue(Order order) Money
  }
  class StandardPricing
  class PromotionalPricing
  class OrderRepository {
    <<interface>>
    +save(Order order) void
    +findById(OrderId orderId) Optional~Order~
  }
  class Order {
    <<record>>
    +OrderId orderId
    +List~OrderLine~ orderLines
    +OrderStatus status
  }
  class OrderLine {
    <<record>>
  }
  class OrderStatus {
    <<enumeration>>
    NEW
    PAID
    SHIPPED
    CANCELLED
  }
  OrderService --> PricingPolicy : prices with
  OrderService --> OrderRepository : stores through
  PricingPolicy <|.. StandardPricing
  PricingPolicy <|.. PromotionalPricing
  OrderRepository ..> Order : loads
  Order "1" *-- "1..*" OrderLine
  Order --> OrderStatus
```

Arrows: `<|--` extends, `<|..` implements, `*--` owns (composition), `o--` holds (aggregation), `-->` uses, `..>` depends on.

## Sequence diagram

One diagram per important flow. Draw the failure path too, either as an `alt` branch or as its own diagram.

```mermaid
sequenceDiagram
  autonumber
  actor Customer
  participant API as OrderController
  participant Service as OrderService
  participant Repo as OrderRepository
  participant Pay as PaymentClient
  Customer->>API: POST /orders
  API->>Service: placeOrder(orderRequest)
  activate Service
  Service->>Repo: save(order)
  Service->>Pay: requestPayment(order)
  alt payment accepted
    Pay-->>Service: PaymentAccepted
    Service->>Repo: save(paidOrder)
    Service-->>API: Order (PAID)
    API-->>Customer: 201 Created
  else payment declined
    Pay-->>Service: PaymentDeclined
    Service->>Repo: save(cancelledOrder)
    Service-->>API: PaymentDeclinedException
    API-->>Customer: 402 Payment Required
  end
  deactivate Service
  Note over Service,Repo: The order is saved before payment is requested, so a crash never loses it
```

Blocks: `alt`/`else` for branches, `opt` for an optional step, `loop` for retries and paging, `par`/`and` for parallel work. Every block closes with `end`.

## State diagram

The life of one object whose behaviour depends on its state.

```mermaid
stateDiagram-v2
  [*] --> NEW
  NEW --> PAID : payment accepted
  NEW --> CANCELLED : payment declined
  NEW --> CANCELLED : cancelled by customer
  PAID --> SHIPPED : goods dispatched
  PAID --> REFUNDED : cancelled by customer
  SHIPPED --> [*]
  CANCELLED --> [*]
  REFUNDED --> [*]
```

## Activity diagram

The steps and decisions of one process or algorithm.

```mermaid
flowchart TD
  start(["Order received"]) --> validate{"Request valid?"}
  validate -- "no" --> reject["Reject with the reasons"] --> done(["Finish"])
  validate -- "yes" --> price["Calculate the amount due"]
  price --> stock{"All items in stock?"}
  stock -- "no" --> backorder["Offer a back-order"] --> done
  stock -- "yes" --> pay["Request payment"]
  pay --> paid{"Payment accepted?"}
  paid -- "no" --> cancelOrder["Cancel the order"] --> done
  paid -- "yes" --> ship["Send to the warehouse"] --> done
```

## Component and deployment diagram

Modules and their dependencies, or where the parts run. Dependencies point one way; a cycle is a design problem to fix, not to draw.

```mermaid
flowchart LR
  subgraph app["order-app (deployable)"]
    web["web<br/>controllers"]
    core["core<br/>rules and ports"]
    persistence["persistence<br/>repositories"]
    messaging["messaging<br/>publishers"]
  end
  db[("PostgreSQL")]
  queue[["Message queue"]]
  web --> core
  persistence --> core
  messaging --> core
  persistence --> db
  messaging --> queue
  classDef new stroke-dasharray: 5 4,stroke-width:2px
  class messaging new
```

## Data model

Entities, their columns and how they relate. `PK`, `FK` and `UK` mark keys.

```mermaid
erDiagram
  CUSTOMER ||--o{ ORDERS : places
  ORDERS ||--|{ ORDER_LINE : contains
  PRODUCT ||--o{ ORDER_LINE : "is ordered in"
  ORDERS ||--o{ ORDER_STATUS_HISTORY : records
  CUSTOMER {
    uuid customer_id PK
    string email UK
    string full_name
  }
  ORDERS {
    uuid order_id PK
    uuid customer_id FK
    string status
    decimal amount_due
    timestamp created_at
  }
  ORDER_LINE {
    uuid order_line_id PK
    uuid order_id FK
    uuid product_id FK
    int quantity
    decimal unit_price
  }
  PRODUCT {
    uuid product_id PK
    string sku UK
    string name
  }
  ORDER_STATUS_HISTORY {
    uuid history_id PK
    uuid order_id FK
    string status
    timestamp changed_at
  }
```

Cardinality: `||--||` one to one, `||--o{` one to zero or many, `||--|{` one to one or many, `}o--o{` many to many. An entity name is one word (use `ORDER_LINE`, not `ORDER LINE`), and `ORDER` alone is safe but `ORDERS` avoids confusion with the SQL keyword in the real schema.
