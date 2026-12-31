# TypeScript examples

One short example for each pattern, for TypeScript with `strict` on. Each shows the form to prefer in TypeScript, which is often lighter than the classic class diagram. A comment such as `// => 3` gives the result of its line. Read the pattern's own entry for when to use it, the steps, and the pitfalls.

The same forms work in JavaScript without the types. The checks that the compiler makes here then need tests.

## Contents

- [TypeScript notes](#typescript-notes)
- Creational: [Factory Method](#factory-method), [Abstract Factory](#abstract-factory), [Builder](#builder), [Prototype](#prototype), [Singleton](#singleton)
- Structural: [Adapter](#adapter), [Bridge](#bridge), [Composite](#composite), [Decorator](#decorator), [Facade](#facade), [Flyweight](#flyweight), [Proxy](#proxy)
- Behavioral: [Chain of Responsibility](#chain-of-responsibility), [Command](#command), [Iterator](#iterator), [Mediator](#mediator), [Memento](#memento), [Observer](#observer), [State](#state), [Strategy](#strategy), [Template Method](#template-method), [Visitor](#visitor)

## TypeScript notes

- **Types match by shape.** An object literal or a function can fill an interface without a class.
- **Types are gone at run time.** A key from a request or a file can be anything, whatever its type says. Check it with `Object.hasOwn` or a `Map` before a lookup.
- **`private` and `readonly` are checked only by the compiler.** Use `#field` for real privacy, and `Object.freeze` for a real, shallow, freeze.
- **`satisfies Record<Key, Value>`** reports a missing or extra key, and keeps the exact type of each entry.
- **Assign to `never` in the default branch** to make a missing case a compile error.
- **Methods lose `this`** when passed as values. Pass `() => object.method()`.

## Factory Method

The base class owns the shared work. Each subclass supplies the object it needs.

```ts
type Parser = (text: string) => string[];

abstract class Importer {
  import(text: string): string[] {
    return this.createParser()(text).map((part) => part.trim()).filter((part) => part !== "");
  }
  protected abstract createParser(): Parser;
}

class CommaImporter extends Importer {
  protected createParser(): Parser {
    return (text) => text.split(",");
  }
}

class LineImporter extends Importer {
  protected createParser(): Parser {
    return (text) => text.split("\n");
  }
}

new CommaImporter().import("a, b,,c"); // => ["a", "b", "c"]
new LineImporter().import("a\n\nb\n"); // => ["a", "b"]
```

If the subclasses do nothing else, pass the parser to a function and drop the hierarchy. Do not call `createParser` in the base constructor, because the fields of the subclass are not set yet.

## Abstract Factory

An object for each family is enough. Choose it once, and everything made through it matches.

```ts
interface Charge { pay(cents: number): string }
interface Refund { giveBack(cents: number): string }
interface Vendor { charge(): Charge; refund(): Refund }

const vendors = {
  stripe: {
    charge: () => ({ pay: (cents) => `stripe charge ${cents}` }),
    refund: () => ({ giveBack: (cents) => `stripe refund ${cents}` }),
  },
  paypal: {
    charge: () => ({ pay: (cents) => `paypal sale ${cents}` }),
    refund: () => ({ giveBack: (cents) => `paypal reversal ${cents}` }),
  },
} satisfies Record<string, Vendor>;

function checkout(vendor: Vendor): string[] {
  return [vendor.charge().pay(500), vendor.refund().giveBack(200)];
}

checkout(vendors.stripe); // => ["stripe charge 500", "stripe refund 200"]
```

## Builder

Each call returns a new builder, so two queries can start from the same base.

```ts
class Query {
  readonly #table: string;
  readonly #filters: readonly string[];
  readonly #limit: number | undefined;

  private constructor(table: string, filters: readonly string[], limit?: number) {
    this.#table = table;
    this.#filters = filters;
    this.#limit = limit;
  }

  static from(table: string): Query {
    return new Query(table, []);
  }
  where(filter: string): Query {
    return new Query(this.#table, [...this.#filters, filter], this.#limit);
  }
  limit(count: number): Query {
    return new Query(this.#table, this.#filters, count);
  }
  build(): string {
    const where = this.#filters.length > 0 ? ` WHERE ${this.#filters.map((filter) => `(${filter})`).join(" AND ")}` : "";
    const limit = this.#limit === undefined ? "" : ` LIMIT ${this.#limit}`;
    return `SELECT * FROM ${this.#table}${where}${limit}`;
  }
}

const active = Query.from("users").where("active");
active.where("age > 30").limit(5).build(); // => "SELECT * FROM users WHERE (active) AND (age > 30) LIMIT 5"
active.build(); // => "SELECT * FROM users WHERE (active)"
```

This example joins text only to stay short. Never put user input into a query this way.

When all the values are known at once, use an options object with defaults:

```ts
interface EmailOptions { to: string; subject?: string; attachments?: string[] }

function createEmail({ to, subject = "(none)", attachments = [] }: EmailOptions) {
  return { to, subject, attachments: [...attachments] };
}

createEmail({ to: "ann@example.com" }).subject; // => "(none)"
```

## Prototype

Spread copies plain data one level deep. A class needs its own `clone`, because spread and `structuredClone` both lose the class.

```ts
class Doc {
  id: number | null;
  title: string;
  readonly tags: string[];

  constructor(id: number | null, title: string, tags: string[]) {
    this.id = id;
    this.title = title;
    this.tags = tags;
  }

  clone(): Doc {
    return new Doc(null, this.title, [...this.tags]);
  }
}

const original = new Doc(7, "Plan", ["draft"]);
const copy = original.clone();
copy.tags.push("copy");

original.tags; // => ["draft"]
copy.id; // => null
copy instanceof Doc; // => true
structuredClone(original) instanceof Doc; // => false
```

Every subclass has to override `clone`. Without that, it returns a plain `Doc` and loses the fields of the subclass, and the compiler does not notice.

For plain nested data, `structuredClone(data)` is enough. It throws if the data holds a function.

## Singleton

Prefer an ordinary class and one instance that is passed in.

```ts
class UsageQuota {
  readonly #limit: number;
  readonly #counts = new Map<string, number>();

  constructor(limit: number) {
    this.#limit = limit;
  }
  allow(key: string): boolean {
    const count = (this.#counts.get(key) ?? 0) + 1;
    this.#counts.set(key, count);
    return count <= this.#limit;
  }
}

function createApi(quota: UsageQuota) {
  return { get: (user: string) => (quota.allow(user) ? "ok" : "quota used") };
}

const api = createApi(new UsageQuota(1));
api.get("ann"); // => "ok"
api.get("ann"); // => "quota used"
api.get("bob"); // => "ok"
```

For one shared resource that is created on first use, keep the promise. Callers that arrive together then share one connection, and a failure is not kept:

```ts
let connects = 0;
async function connect(): Promise<{ id: number }> {
  connects += 1;
  if (connects === 1) throw new Error("down");
  return { id: connects };
}

let connection: Promise<{ id: number }> | undefined;
function getConnection(): Promise<{ id: number }> {
  connection ??= connect().catch((error: unknown) => {
    connection = undefined;
    throw error;
  });
  return connection;
}

await getConnection().catch((error: Error) => error.message); // => "down"
const [first, second] = await Promise.all([getConnection(), getConnection()]);
first === second; // => true
connects; // => 2
```

## Adapter

The adapter converts the names, the units, and the errors.

```ts
class LegacyGateway {
  doPayment(dollars: string, currency: string): { STATUS: "OK" | "ERR"; REF: string } {
    return Number(dollars) > 1000
      ? { STATUS: "ERR", REF: "E42" }
      : { STATUS: "OK", REF: `${currency}-${dollars}` };
  }
}

interface Payments { charge(cents: number): string }
class PaymentFailed extends Error {}

function adaptLegacyGateway(gateway: LegacyGateway): Payments {
  return {
    charge(cents) {
      const result = gateway.doPayment((cents / 100).toFixed(2), "USD");
      if (result.STATUS === "ERR") throw new PaymentFailed(`legacy gateway: ${result.REF}`);
      return result.REF;
    },
  };
}

const payments = adaptLegacyGateway(new LegacyGateway());
payments.charge(1250); // => "USD-12.50"

let failure: unknown;
try {
  payments.charge(200_000);
} catch (error) {
  failure = error;
}
failure instanceof PaymentFailed && failure.message; // => "legacy gateway: E42"
```

## Bridge

What is sent and how it is sent vary separately. Three notices and three channels need six parts, where a class for each pair needs nine.

```ts
interface Channel { deliver(title: string, body: string): string }

const email: Channel = { deliver: (title, body) => `email: ${title} / ${body}` };
const sms: Channel = { deliver: (title) => `sms: ${title}` };

class Notice {
  protected readonly channel: Channel;
  constructor(channel: Channel) {
    this.channel = channel;
  }
  sendTo(name: string): string {
    return this.channel.deliver(`Hello ${name}`, "News");
  }
}

class UrgentNotice extends Notice {
  override sendTo(name: string): string {
    return this.channel.deliver(`URGENT ${name}`, "Act now");
  }
}

new Notice(email).sendTo("Ann"); // => "email: Hello Ann / News"
new UrgentNotice(sms).sendTo("Ann"); // => "sms: URGENT Ann"
```

## Composite

A recursive union suits data that arrives as JSON. New operations are plain functions.

```ts
type FileItem = { kind: "file"; name: string; size: number };
type Folder = { kind: "folder"; name: string; children: Item[] };
type Item = FileItem | Folder;

function size(item: Item): number {
  return item.kind === "file" ? item.size : item.children.reduce((sum, child) => sum + size(child), 0);
}

const docs: Folder = { kind: "folder", name: "docs", children: [{ kind: "file", name: "a.txt", size: 10 }] };
const root: Folder = { kind: "folder", name: "root", children: [docs, { kind: "file", name: "b.txt", size: 5 }] };

size(root); // => 15
size({ kind: "folder", name: "empty", children: [] }); // => 0
```

Use classes with a shared interface when each kind of node has its own state and rules.

## Decorator

For one function, wrap it in another with the same type.

```ts
type Send = (message: string) => Promise<string>;

const log: string[] = [];

function withLogging(send: Send): Send {
  return async (message) => {
    log.push(`send ${message}`);
    return send(message);
  };
}

function withRetry(send: Send, attempts: number): Send {
  return async (message) => {
    for (let attempt = 1; ; attempt += 1) {
      try {
        return await send(message);
      } catch (error) {
        if (!(attempt < attempts)) throw error; // also stops when attempts is NaN
      }
    }
  };
}

let calls = 0;
const flaky: Send = async (message) => {
  calls += 1;
  if (calls % 2 === 1) throw new Error("timeout");
  return `sent ${message}`;
};

await withRetry(withLogging(flaky), 2)("a"); // => "sent a"
log; // => ["send a", "send a"]

log.length = 0;
await withLogging(withRetry(flaky, 2))("b"); // => "sent b"
log; // => ["send b"]
```

The order decides what is logged: each attempt, or each message. The `await` in `withRetry` matters, because without it a rejection leaves the `try` block unseen. Retry only what is safe to repeat.

For an object, implement the interface and forward every method. The compiler reports a missing one, unless it is optional.

## Facade

One function for the task that callers have. It owns the order and the cleanup.

```ts
class Encoder {
  readonly log: string[] = [];
  open(name: string): void { this.log.push(`open ${name}`); }
  convert(format: string): void { this.log.push(`convert ${format}`); }
  close(): void { this.log.push("close"); }
}

function exportMp4(name: string, encoder = new Encoder()): string {
  encoder.open(name);
  try {
    encoder.convert("mp4");
    return name.replace(/\.\w+$/, ".mp4");
  } finally {
    encoder.close();
  }
}

const encoder = new Encoder();
exportMp4("cat.avi", encoder); // => "cat.mp4"
encoder.log; // => ["open cat.avi", "convert mp4", "close"]
```

## Flyweight

Many trees share a few frozen species. `JSON.stringify` of an array keeps the two fields of the key apart.

```ts
type Species = Readonly<{ name: string; texture: string }>;
type Tree = { x: number; y: number; species: Species };

class SpeciesPool {
  readonly #pool = new Map<string, Species>();

  get(name: string, texture: string): Species {
    const key = JSON.stringify([name, texture]);
    let species = this.#pool.get(key);
    if (!species) {
      species = Object.freeze({ name, texture });
      this.#pool.set(key, species);
    }
    return species;
  }
  get size(): number {
    return this.#pool.size;
  }
}

const pool = new SpeciesPool();
const trees: Tree[] = Array.from({ length: 1000 }, (_, i) => ({
  x: i,
  y: 0,
  species: pool.get(i % 2 === 0 ? "oak" : "pine", "rough"),
}));

trees[0]?.species === trees[2]?.species; // => true
pool.size; // => 2
```

## Proxy

The proxy has the same interface, and decides whether the call goes through.

```ts
interface Payroll { salary(name: string): number }

const payroll: Payroll = { salary: (name) => (name === "ann" ? 100 : 90) };

class Denied extends Error {}

function guard(target: Payroll, user: string): Payroll {
  return {
    salary(name) {
      if (user !== name && user !== "admin") throw new Denied(`${user} may not see ${name}`);
      return target.salary(name);
    },
  };
}

const forBob = guard(payroll, "bob");
forBob.salary("bob"); // => 90

let denied = "";
try {
  forBob.salary("ann");
} catch (error) {
  if (error instanceof Denied) denied = error.message;
}
denied; // => "bob may not see ann"
```

The language's own `Proxy` can wrap any object, but a class with `#private` fields then throws, because `this` is the proxy:

```ts
class Counter {
  #count = 1;
  read(): number { return this.#count; }
}

const wrapped = new Proxy(new Counter(), {});
let problem = "";
try {
  wrapped.read();
} catch (error) {
  if (error instanceof Error) problem = error.name;
}
problem; // => "TypeError"
```

## Chain of Responsibility

An array of functions. The first one that returns a response stops the chain.

```ts
type Req = { user: string | null; path: string };
type Res = { status: number; body: string };
type Handler = (req: Req) => Res | undefined;

const authenticate: Handler = (req) => (req.user === null ? { status: 401, body: "sign in" } : undefined);
const authorize: Handler = (req) =>
  req.path.startsWith("/admin") && req.user !== "root" ? { status: 403, body: "admins only" } : undefined;
const respond: Handler = (req) => ({ status: 200, body: `hello ${req.user}` });

function handle(req: Req, handlers: readonly Handler[]): Res {
  for (const handler of handlers) {
    const res = handler(req);
    if (res !== undefined) return res;
  }
  throw new Error(`nothing handled ${req.path}`);
}

const chain = [authenticate, authorize, respond];
handle({ user: null, path: "/admin" }, chain).status; // => 401
handle({ user: "ann", path: "/admin" }, chain).status; // => 403
handle({ user: "ann", path: "/" }, chain).body; // => "hello ann"
```

For HTTP, use the middleware of the framework.

## Command

Each command saves what it needs for undo at the moment it runs.

```ts
interface Command { run(): void; undo(): void }

function setPrice(prices: Map<string, number>, sku: string, price: number): Command {
  let previous: number | undefined;
  return {
    run() {
      previous = prices.get(sku);
      prices.set(sku, price);
    },
    undo() {
      if (previous === undefined) prices.delete(sku);
      else prices.set(sku, previous);
    },
  };
}

class History {
  readonly #done: Command[] = [];
  readonly #undone: Command[] = [];

  run(command: Command): void {
    command.run();
    this.#done.push(command);
    this.#undone.length = 0;
  }
  undo(): void {
    const command = this.#done.at(-1);
    if (!command) return;
    command.undo();
    this.#done.pop();
    this.#undone.push(command);
  }
  redo(): void {
    const command = this.#undone.at(-1);
    if (!command) return;
    command.run();
    this.#undone.pop();
    this.#done.push(command);
  }
}

const prices = new Map([["a", 10]]);
const history = new History();
history.run(setPrice(prices, "a", 12));
history.run(setPrice(prices, "b", 5));
[...prices]; // => [["a", 12], ["b", 5]]
history.undo();
history.undo();
[...prices]; // => [["a", 10]]
history.redo();
[...prices]; // => [["a", 12]]
```

Create a new command for each run. Running one object twice overwrites the value it saved.

For a queue, store plain data and look up the handler. The mapped type requires a handler for every kind of job:

```ts
type Jobs = { email: { to: string }; resize: { width: number } };
type Job = { [K in keyof Jobs]: { type: K; payload: Jobs[K] } }[keyof Jobs];

const handlers: { [K in keyof Jobs]: (payload: Jobs[K]) => string } = {
  email: ({ to }) => `email to ${to}`,
  resize: ({ width }) => `resize to ${width}`,
};

function perform<K extends keyof Jobs>(job: { type: K; payload: Jobs[K] }): string {
  if (!Object.hasOwn(handlers, job.type)) throw new Error(`unknown job: ${job.type}`);
  return handlers[job.type](job.payload);
}

const queued: Job = { type: "resize", payload: { width: 80 } };
perform(queued); // => "resize to 80"
```

Stored jobs come from outside the type system, so the check on the first line is needed. Check the payload too before you trust it.

## Iterator

A generator method named `[Symbol.iterator]` makes the object work with `for...of`, spread, and `Array.from`.

```ts
class TreeNode<T> implements Iterable<T> {
  readonly value: T;
  readonly children: readonly TreeNode<T>[];

  constructor(value: T, children: readonly TreeNode<T>[] = []) {
    this.value = value;
    this.children = children;
  }

  *[Symbol.iterator](): Generator<T, void, undefined> {
    yield this.value;
    for (const child of this.children) yield* child;
  }
}

const tree = new TreeNode(1, [new TreeNode(2, [new TreeNode(3)]), new TreeNode(4)]);
[...tree]; // => [1, 2, 3, 4]
[...tree]; // => [1, 2, 3, 4]
Math.max(...tree); // => 4
```

Use an async generator for pages from a server. It fetches a page only when the loop gets there:

```ts
const pages: Record<string, { items: number[]; next: string | null }> = {
  start: { items: [1, 2], next: "p2" },
  p2: { items: [3], next: null },
};
let fetched = 0;

async function* allItems(): AsyncGenerator<number, void, undefined> {
  let cursor: string | null = "start";
  while (cursor !== null) {
    fetched += 1;
    const page: { items: number[]; next: string | null } | undefined = pages[cursor];
    if (!page) throw new Error(`no page ${cursor}`);
    yield* page.items;
    cursor = page.next;
  }
}

for await (const item of allItems()) {
  if (item === 2) break;
}
fetched; // => 1
```

## Mediator

The fields know only their callback. The form holds the rule that connects them.

```ts
class Field {
  enabled = true;
  #value = "";
  readonly #onChange: (value: string) => void;

  constructor(onChange: (value: string) => void = () => {}) {
    this.#onChange = onChange;
  }
  get value(): string {
    return this.#value;
  }
  set value(next: string) {
    if (next === this.#value) return;
    this.#value = next;
    this.#onChange(next);
  }
}

class AddressForm {
  readonly state = new Field();
  readonly country = new Field((value) => this.#countryChanged(value));

  constructor() {
    this.#countryChanged("");
  }

  #countryChanged(country: string): void {
    this.state.enabled = country === "US";
    if (!this.state.enabled) this.state.value = "";
  }
}

const form = new AddressForm();
form.country.value = "US";
form.state.value = "OH";
form.country.value = "FR";
[form.state.enabled, form.state.value]; // => [false, ""]
```

In a UI framework, state in the parent component does the same.

## Memento

The snapshot is an empty object to everyone else. Do not export `brand`, which exists only as a type. Only the editor that made it can find its content.

```ts
declare const brand: unique symbol;
type Snapshot = { readonly [brand]: true };

class Editor {
  #lines: string[] = [];
  readonly #saved = new WeakMap<Snapshot, readonly string[]>();

  type(line: string): void {
    this.#lines.push(line);
  }
  text(): string {
    return this.#lines.join("\n");
  }
  save(): Snapshot {
    const snapshot = Object.freeze({}) as Snapshot;
    this.#saved.set(snapshot, [...this.#lines]);
    return snapshot;
  }
  restore(snapshot: Snapshot): void {
    const lines = this.#saved.get(snapshot);
    if (!lines) throw new Error("snapshot of another editor");
    this.#lines = [...lines];
  }
}

const editor = new Editor();
editor.type("one");
const saved = editor.save();
editor.type("two");
editor.restore(saved);
editor.text(); // => "one"
editor.type("three");
editor.restore(saved);
editor.text(); // => "one"
Object.keys(saved); // => []
```

The lines are copied on save and on restore, so later edits cannot change the snapshot. When the state is already immutable, keep the old value in a list.

## Observer

The event map types each event's data. `on` returns a function that removes the listener.

```ts
type Events = { paid: { total: number }; cancelled: { reason: string } };
type Listener<T> = (data: T) => void;

class Emitter<E> {
  readonly #listeners = new Map<keyof E, Set<Listener<never>>>();

  on<K extends keyof E>(event: K, listener: Listener<E[K]>): () => void {
    const entry: Listener<E[K]> = (data) => listener(data);
    const set = this.#listeners.get(event) ?? new Set<Listener<never>>();
    this.#listeners.set(event, set.add(entry));
    return () => void set.delete(entry);
  }

  emit<K extends keyof E>(event: K, data: E[K]): void {
    for (const listener of [...(this.#listeners.get(event) ?? [])]) {
      (listener as Listener<E[K]>)(data);
    }
  }
}

const seen: string[] = [];
const orders = new Emitter<Events>();
const stop = orders.on("paid", ({ total }) => seen.push(`receipt ${total}`));
orders.on("paid", () => seen.push("stock"));
orders.emit("paid", { total: 20 });
seen; // => ["receipt 20", "stock"]

stop();
orders.emit("paid", { total: 5 });
seen; // => ["receipt 20", "stock", "stock"]
```

If a listener throws, the ones after it do not run and the error reaches the caller of `emit`. Catch each one only if that is what you want. Before you write your own, check whether `EventTarget` or Node's `EventEmitter` is enough.

## State

A table is enough when only the transitions differ. `satisfies` reports a status that is missing.

```ts
type Status = "open" | "doing" | "closed";
type TicketEvent = "start" | "stop" | "close" | "reopen";

const transitions = {
  open: { start: "doing", close: "closed" },
  doing: { stop: "open", close: "closed" },
  closed: { reopen: "open" },
} satisfies Record<Status, Partial<Record<TicketEvent, Status>>>;

function next(status: Status, event: TicketEvent): Status {
  if (!Object.hasOwn(transitions, status)) throw new Error(`unknown status: ${status}`);
  const row: Partial<Record<TicketEvent, Status>> = transitions[status];
  const target = Object.hasOwn(row, event) ? row[event] : undefined;
  if (target === undefined) throw new Error(`cannot ${event} a ticket that is ${status}`);
  return target;
}

next("open", "start"); // => "doing"
next(next("doing", "close"), "reopen"); // => "open"
```

When each status has its own data, a union makes impossible combinations a compile error:

```ts
type Upload =
  | { status: "idle" }
  | { status: "sending"; percent: number }
  | { status: "failed"; error: string; attempts: number };

function describe(upload: Upload): string {
  switch (upload.status) {
    case "idle":
      return "ready";
    case "sending":
      return `${upload.percent}%`;
    case "failed":
      return `${upload.error}, attempt ${upload.attempts}`;
    default: {
      const missing: never = upload;
      throw new Error(`unknown upload: ${JSON.stringify(missing)}`);
    }
  }
}

describe({ status: "sending", percent: 40 }); // => "40%"
```

When each status also has a lot of behavior, use `Record<Status, Handlers>` with an object of functions for each.

## Strategy

An object of functions. The type of the key comes from the object, and `isMethod` checks values from outside.

```ts
const shipping = {
  standard: (kg: number) => 5 + kg,
  express: (kg: number) => 15 + 2 * kg,
  pickup: () => 0,
} satisfies Record<string, (kg: number) => number>;

type Method = keyof typeof shipping;

function isMethod(value: string): value is Method {
  return Object.hasOwn(shipping, value);
}

function shippingCost(method: string, kg: number): number {
  if (!isMethod(method)) throw new Error(`unknown method: ${method}`);
  return shipping[method](kg);
}

shippingCost("express", 2); // => 19
shippingCost("pickup", 2); // => 0
isMethod("constructor"); // => false
"constructor" in shipping; // => true
```

The last line shows why the check uses `Object.hasOwn` and not `in`.

## Template Method

The base class fixes the order. `footer` is an optional step, and `rows` is a required one.

```ts
abstract class Report {
  render(): string {
    return [this.title(), ...this.rows(), ...this.footer()].join("\n");
  }
  protected abstract title(): string;
  protected abstract rows(): string[];
  protected footer(): string[] {
    return [];
  }
}

class Sales extends Report {
  protected title(): string { return "Sales"; }
  protected rows(): string[] { return ["a: 1", "b: 2"]; }
  protected override footer(): string[] { return ["total: 3"]; }
}

class Stock extends Report {
  protected title(): string { return "Stock"; }
  protected rows(): string[] { return ["a: 9"]; }
}

new Sales().render(); // => "Sales\na: 1\nb: 2\ntotal: 3"
new Stock().render(); // => "Stock\na: 9"
```

TypeScript cannot stop a subclass from overriding `render`. Without an existing hierarchy, pass the steps to a function:

```ts
type Steps = { title: string; rows: () => string[]; footer?: () => string[] };

function renderReport({ title, rows, footer = () => [] }: Steps): string {
  return [title, ...rows(), ...footer()].join("\n");
}

renderReport({ title: "Stock", rows: () => ["a: 9"] }); // => "Stock\na: 9"
```

## Visitor

For a stable set of types, a union with an exhaustive `switch` is usually enough. A new kind of node is then a compile error in every operation.

```ts
type Expr =
  | { kind: "num"; value: number }
  | { kind: "add"; left: Expr; right: Expr }
  | { kind: "mul"; left: Expr; right: Expr };

function evaluate(expr: Expr): number {
  switch (expr.kind) {
    case "num":
      return expr.value;
    case "add":
      return evaluate(expr.left) + evaluate(expr.right);
    case "mul":
      return evaluate(expr.left) * evaluate(expr.right);
    default: {
      const missing: never = expr;
      throw new Error(`unknown node: ${JSON.stringify(missing)}`);
    }
  }
}

const sum: Expr = { kind: "add", left: { kind: "num", value: 3 }, right: { kind: "num", value: 4 } };
evaluate({ kind: "mul", left: { kind: "num", value: 2 }, right: sum }); // => 14
```

Use `accept` when the elements are classes and other code adds operations:

```ts
interface PartVisitor<R> {
  visitImage(image: Image): R;
  visitParagraph(paragraph: Paragraph): R;
}
interface Part { accept<R>(visitor: PartVisitor<R>): R }

class Image implements Part {
  readonly bytes = 500;
  accept<R>(visitor: PartVisitor<R>): R { return visitor.visitImage(this); }
}
class Paragraph implements Part {
  readonly text = "hello";
  accept<R>(visitor: PartVisitor<R>): R { return visitor.visitParagraph(this); }
}

const sizeOf: PartVisitor<number> = {
  visitImage: (image) => image.bytes,
  visitParagraph: (paragraph) => new TextEncoder().encode(paragraph.text).length,
};

const parts: Part[] = [new Image(), new Paragraph()];
parts.reduce((total, part) => total + part.accept(sizeOf), 0); // => 505
```

## Source

The examples are original. The set of patterns follows [Design Patterns in TypeScript](https://refactoring.guru/design-patterns/typescript) from Refactoring.Guru, which has a conceptual example for each one.
