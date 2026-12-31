# Ruby examples

One short example for each pattern, for Ruby 3.2 or later. Each shows the form to prefer in Ruby, which is often lighter than the classic class diagram. A comment such as `# => 3` gives the result of its line. Read the pattern's own entry for when to use it, the steps, and the pitfalls.

## Contents

- [Ruby notes](#ruby-notes)
- Creational: [Factory Method](#factory-method), [Abstract Factory](#abstract-factory), [Builder](#builder), [Prototype](#prototype), [Singleton](#singleton)
- Structural: [Adapter](#adapter), [Bridge](#bridge), [Composite](#composite), [Decorator](#decorator), [Facade](#facade), [Flyweight](#flyweight), [Proxy](#proxy)
- Behavioral: [Chain of Responsibility](#chain-of-responsibility), [Command](#command), [Iterator](#iterator), [Mediator](#mediator), [Memento](#memento), [Observer](#observer), [State](#state), [Strategy](#strategy), [Template Method](#template-method), [Visitor](#visitor)

## Ruby notes

- **Interfaces are implicit.** Any object with the right methods fits, so a base class that only declares methods adds nothing. Test each variant against the same shared examples.
- **Anything with `call` can be a one-method object:** a lambda, a `Method`, or a class.
- **`NotImplementedError` is not a `StandardError`.** A plain `rescue` does not catch it. That is usually right for a missing method, because it is a programming error.
- **Use `fetch` for lookups,** so that an unknown key raises. `hash[key]` returns `nil`, and the failure appears somewhere else.
- **`freeze` is shallow.** Freeze nested values too when you share an object. The examples assume `# frozen_string_literal: true` at the top of each file.
- **`Data.define` gives small immutable values,** with equality and `with` for changed copies.

## Factory Method

The base class owns the shared work. Each subclass supplies the object it needs.

```ruby
class Importer
  def import(text) = parser.call(text).map(&:strip).reject(&:empty?)

  private

  def parser = raise(NotImplementedError, "#{self.class} must define #parser")
end

class CommaImporter < Importer
  private

  def parser = ->(text) { text.split(",") }
end

class LineImporter < Importer
  private

  def parser = ->(text) { text.lines }
end

CommaImporter.new.import("a, b,,c") # => ["a", "b", "c"]
LineImporter.new.import("a\n\nb\n") # => ["a", "b"]
```

If the subclasses do nothing else, pass the parser to `import` and drop the hierarchy.

## Abstract Factory

A module for each family is enough. Choose it once, and everything made through it matches.

```ruby
module StripeVendor
  Charge = Data.define(:cents) do
    def to_s = "stripe charge #{cents}"
  end
  Refund = Data.define(:cents) do
    def to_s = "stripe refund #{cents}"
  end

  def self.charge(cents) = Charge.new(cents)
  def self.refund(cents) = Refund.new(cents)
end

module PaypalVendor
  Charge = Data.define(:cents) do
    def to_s = "paypal sale #{cents}"
  end
  Refund = Data.define(:cents) do
    def to_s = "paypal reversal #{cents}"
  end

  def self.charge(cents) = Charge.new(cents)
  def self.refund(cents) = Refund.new(cents)
end

VENDORS = { "stripe" => StripeVendor, "paypal" => PaypalVendor }.freeze

vendor = VENDORS.fetch("stripe")
[vendor.charge(500), vendor.refund(200)].map(&:to_s) # => ["stripe charge 500", "stripe refund 200"]
```

## Builder

A block shows where building starts and ends. `Email` checks itself, so no path creates an invalid one.

```ruby
class Email
  attr_reader :to, :subject, :attachments

  def self.build
    draft = Draft.new
    yield draft
    draft.build
  end

  def initialize(to:, subject: "(none)", attachments: [])
    raise ArgumentError, "to is required" unless to

    @to = to
    @subject = subject
    @attachments = attachments.dup.freeze
    freeze
  end

  class Draft
    attr_writer :to, :subject

    def initialize
      @subject = "(none)"
      @attachments = []
    end

    def attach(name)
      @attachments << name
      self
    end

    def build = Email.new(to: @to, subject: @subject, attachments: @attachments)
  end
end

email = Email.build do |draft|
  draft.to = "ann@example.com"
  draft.attach("a.pdf").attach("b.pdf")
end
email.attachments # => ["a.pdf", "b.pdf"]
email.subject # => "(none)"
```

When all the values are known at once, call `Email.new` with keyword arguments.

## Prototype

`dup` copies the object and shares what it holds. Use `initialize_copy` to copy the nested parts that must be separate, and to reset what must not be copied.

```ruby
class Document
  attr_accessor :id, :title
  attr_reader :tags

  def initialize(id:, title:, tags: [])
    @id = id
    @title = title
    @tags = tags
  end

  def initialize_copy(source)
    super
    @id = nil
    @title = source.title.dup
    @tags = source.tags.map(&:dup)
  end
end

original = Document.new(id: 7, title: "Plan", tags: ["draft"])
copy = original.dup
copy.tags << "copy"

original.tags # => ["draft"]
copy.tags # => ["draft", "copy"]
copy.id # => nil
```

`clone` also keeps the frozen state and singleton methods, and `dup` does not. `Marshal.load(Marshal.dump(object))` copies everything, but it fails on lambdas and open files, and must never load data from outside.

## Singleton

Prefer an ordinary class and one instance that is passed in.

```ruby
class UsageQuota
  def initialize(limit:)
    @limit = limit
    @counts = Hash.new(0)
    @lock = Mutex.new
  end

  def allow?(key) = @lock.synchronize { (@counts[key] += 1) <= @limit }
end

class Api
  def initialize(quota:) = @quota = quota
  def get(user) = @quota.allow?(user) ? "ok" : "quota used"
end

api = Api.new(quota: UsageQuota.new(limit: 1))
api.get("ann") # => "ok"
api.get("ann") # => "quota used"
api.get("bob") # => "ok"
```

If global access is unavoidable, use the standard library. It makes `new` private and creates the instance safely when several threads ask at once. It does not protect the state inside.

```ruby
require "singleton"

class Registry
  include Singleton

  def names = @names ||= []
end

Registry.instance.equal?(Registry.instance) # => true
Registry.respond_to?(:new) # => false
```

## Adapter

The adapter converts the names, the units, and the errors.

```ruby
class LegacyGateway
  class Failure < StandardError; end

  def do_payment(dollars, currency)
    raise Failure, "E42" if dollars > 1000

    { "STATUS" => "OK", "REF" => format("%s-%.2f", currency, dollars) }
  end
end

class PaymentFailed < StandardError; end

class LegacyGatewayAdapter
  def initialize(gateway) = @gateway = gateway

  def charge(cents:)
    @gateway.do_payment(cents / 100r, "USD").fetch("REF")
  rescue LegacyGateway::Failure => e
    raise PaymentFailed, "legacy gateway: #{e.message}"
  end
end

payments = LegacyGatewayAdapter.new(LegacyGateway.new)
payments.charge(cents: 1250) # => "USD-12.50"

begin
  payments.charge(cents: 200_000)
rescue PaymentFailed => e
  [e.message, e.cause.class]
end # => ["legacy gateway: E42", LegacyGateway::Failure]
```

`raise` inside `rescue` keeps the original error as `cause`.

## Bridge

What is sent and how it is sent vary separately. Three notices and three channels need six classes, where a class for each pair needs nine.

```ruby
class EmailChannel
  def deliver(title, body) = "email: #{title} / #{body}"
end

class SmsChannel
  def deliver(title, _body) = "sms: #{title}"
end

class Notice
  def initialize(channel) = @channel = channel
  def send_to(name) = @channel.deliver("Hello #{name}", "News")
end

class UrgentNotice < Notice
  def send_to(name) = @channel.deliver("URGENT #{name}", "Act now")
end

Notice.new(EmailChannel.new).send_to("Ann") # => "email: Hello Ann / News"
UrgentNotice.new(SmsChannel.new).send_to("Ann") # => "sms: URGENT Ann"
```

## Composite

Both classes answer `size`. Only the folder has children.

```ruby
FileItem = Data.define(:name, :size)

class Folder
  attr_reader :name

  def initialize(name, *children)
    @name = name
    @children = children
  end

  def add(child)
    @children << child
    self
  end

  def size = @children.sum(&:size)
end

docs = Folder.new("docs", FileItem.new("a.txt", 10))
root = Folder.new("root", docs, FileItem.new("b.txt", 5))
root.size # => 15
docs.add(FileItem.new("c.txt", 1))
root.size # => 16
Folder.new("empty").size # => 0
```

## Decorator

`SimpleDelegator` forwards every method that the wrapper does not define.

```ruby
require "delegate"

class Store
  def initialize = @data = {}
  def write(key, value) = @data[key] = value
  def write_all(pairs) = pairs.each { |key, value| write(key, value) }
  def read(key) = @data[key]
end

class UpcasingStore < SimpleDelegator
  def write(key, value) = super(key, value.upcase)
end

store = UpcasingStore.new(Store.new)
store.write(:a, "x")
store.read(:a) # => "X"

store.write_all({ b: "y" })
store.read(:b) # => "y"
store.is_a?(Store) # => false
```

The last lines show two traps. `write_all` runs inside the original object, so its call to `write` skips the wrapper. And the wrapper is not a `Store`.

A module avoids both, because it becomes part of the object: `store.extend(Upcasing)` for one object, or `Store.prepend(Upcasing)` for every instance. It cannot be taken off again.

## Facade

One method for the task that callers have. It owns the order and the cleanup.

```ruby
class Encoder
  def open(name) = @log = ["open #{name}"]
  def convert(format) = @log << "convert #{format}"
  def close = @log << "close"
  attr_reader :log
end

class VideoExport
  def initialize(encoder: Encoder.new) = @encoder = encoder

  def to_mp4(name)
    @encoder.open(name)
    begin
      @encoder.convert("mp4")
      name.sub(/\.\w+\z/, ".mp4")
    ensure
      @encoder.close
    end
  end
end

encoder = Encoder.new
VideoExport.new(encoder: encoder).to_mp4("cat.avi") # => "cat.mp4"
encoder.log # => ["open cat.avi", "convert mp4", "close"]
```

`open` stays outside the `begin`. If it fails there is nothing to close, and an error from `close` would hide the first one.

## Flyweight

Many trees share a few frozen species. The array key keeps the two fields apart.

```ruby
Species = Data.define(:name, :texture)
Tree = Data.define(:x, :y, :species)

class SpeciesPool
  def initialize = @pool = {}

  def get(name, texture)
    @pool[[name, texture]] ||= Species.new(name.dup.freeze, texture.dup.freeze)
  end

  def size = @pool.size
end

pool = SpeciesPool.new
trees = 1000.times.map { |i| Tree.new(i, 0, pool.get(i.even? ? "oak" : "pine", "rough")) }

trees[0].species.equal?(trees[2].species) # => true
pool.size # => 2
```

For repeated strings alone, `-string` returns one shared frozen copy, including for strings that are built at run time.

## Proxy

The proxy has the same method, and decides whether the call goes through.

```ruby
class Payroll
  def salary(name) = { "ann" => 100, "bob" => 90 }.fetch(name)
end

class GuardedPayroll
  Denied = Class.new(StandardError)

  def initialize(payroll, user:)
    raise ArgumentError, "user is required" unless user

    @payroll = payroll
    @user = user
  end

  def salary(name)
    raise Denied, "#{@user} may not see #{name}" unless [name, "admin"].include?(@user)

    @payroll.salary(name)
  end
end

payroll = GuardedPayroll.new(Payroll.new, user: "bob")
payroll.salary("bob") # => 90

begin
  payroll.salary("ann")
rescue GuardedPayroll::Denied => e
  e.message
end # => "bob may not see ann"
```

Write the methods out for a guard. With `SimpleDelegator` or `method_missing`, a method added later passes without a check.

## Chain of Responsibility

An array of callables. The first one that returns a result stops the chain.

```ruby
Request = Data.define(:user, :path)

AUTHENTICATE = ->(request) { [401, "sign in"] if request.user.nil? }
AUTHORIZE = ->(request) { [403, "admins only"] if request.path.start_with?("/admin") && request.user != "root" }
RESPOND = ->(request) { [200, "hello #{request.user}"] }

def handle(request, handlers)
  handlers.each do |handler|
    response = handler.call(request)
    return response if response
  end
  raise "nothing handled #{request.path}"
end

chain = [AUTHENTICATE, AUTHORIZE, RESPOND]
handle(Request.new(nil, "/admin"), chain) # => [401, "sign in"]
handle(Request.new("ann", "/admin"), chain) # => [403, "admins only"]
handle(Request.new("ann", "/"), chain) # => [200, "hello ann"]
```

If `false` or `nil` can be a real result, return a separate object for "not handled". For HTTP, use Rack middleware.

## Command

Each command saves what it needs for undo at the moment it runs.

```ruby
class SetPrice
  def initialize(prices, sku, price)
    @prices = prices
    @sku = sku
    @price = price
  end

  def run
    @existed = @prices.key?(@sku)
    @previous = @prices[@sku]
    @prices[@sku] = @price
  end

  def undo = @existed ? @prices[@sku] = @previous : @prices.delete(@sku)
end

class History
  def initialize
    @done = []
    @undone = []
  end

  def run(command)
    command.run
    @done << command
    @undone.clear
  end

  def undo = move(@done, @undone, :undo)
  def redo = move(@undone, @done, :run)

  private

  def move(from, to, action)
    return if from.empty?

    from.last.public_send(action)
    to << from.pop
  end
end

prices = { "a" => 10 }
history = History.new
history.run(SetPrice.new(prices, "a", 12))
history.run(SetPrice.new(prices, "b", 5))
prices # => { "a" => 12, "b" => 5 }
2.times { history.undo }
prices # => { "a" => 10 }
history.redo
prices # => { "a" => 12 }
```

Create a new command for each run. Running one object twice overwrites the value it saved.

For a job queue, store the name and plain arguments, not the object.

## Iterator

Define `each` and include `Enumerable`. Return an enumerator when there is no block.

```ruby
class Tree
  include Enumerable

  def initialize(value, *children)
    @value = value
    @children = children
  end

  def each(&block)
    return enum_for(:each) unless block

    yield @value
    @children.each { |child| child.each(&block) }
    self
  end
end

tree = Tree.new(1, Tree.new(2, Tree.new(3)), Tree.new(4))
tree.to_a # => [1, 2, 3, 4]
tree.select(&:even?) # => [2, 4]
tree.lazy.map { |n| n * 10 }.first(2) # => [10, 20]
tree.each.next # => 1
```

## Mediator

The fields know only their callback. The form holds the rule that connects them.

```ruby
class Field
  attr_reader :value
  attr_accessor :enabled

  def initialize(&on_change)
    @on_change = on_change
    @enabled = true
  end

  def value=(new_value)
    return if new_value == @value

    @value = new_value
    @on_change&.call(new_value)
  end
end

class AddressForm
  attr_reader :country, :state

  def initialize
    @state = Field.new
    @country = Field.new { |value| country_changed(value) }
    country_changed(nil)
  end

  private

  def country_changed(country)
    state.enabled = country == "US"
    state.value = nil unless state.enabled
  end
end

form = AddressForm.new
form.country.value = "US"
form.state.value = "OH"
form.country.value = "FR"
[form.state.enabled, form.state.value] # => [false, nil]
```

## Memento

The snapshot has no public way to read its content, and the editor refuses one that another editor made.

```ruby
class Editor
  def initialize = @lines = []
  def lines = @lines.map(&:dup)
  def type(line) = @lines << line.dup

  def save = Snapshot.new(self, @lines)

  def restore(snapshot)
    @lines = snapshot.send(:lines_for, self)
    self
  end

  class Snapshot
    def initialize(owner, lines)
      @owner = owner
      @lines = lines.map(&:dup)
    end

    def inspect = "#<Snapshot>"

    private

    def lines_for(editor)
      raise ArgumentError, "snapshot of another editor" unless editor.equal?(@owner)

      @lines.map(&:dup)
    end
  end
end

editor = Editor.new
editor.type("one")
saved = editor.save
editor.type("two")
editor.restore(saved).lines # => ["one"]
editor.type("three")
editor.restore(saved).lines # => ["one"]
saved.respond_to?(:lines_for) # => false
```

The lines are copied on save and on restore, so later edits cannot change the snapshot. `send` gets past `private` in Ruby, so this guards against accidents and not against determined callers.

## Observer

A list of callables. `subscribe` returns a lambda that removes the listener.

```ruby
class Order
  attr_reader :status

  def initialize
    @status = "new"
    @listeners = []
  end

  def on_paid(&listener)
    raise ArgumentError, "a block is required" unless listener

    entry = ->(order) { listener.call(order) }
    @listeners << entry
    -> { @listeners.delete_if { |other| other.equal?(entry) } }
  end

  def pay
    @status = "paid"
    @listeners.dup.each { |listener| listener.call(self) }
  end
end

log = []
order = Order.new
stop = order.on_paid { |paid| log << "receipt, #{paid.status}" }
order.on_paid { log << "stock" }
order.pay
log # => ["receipt, paid", "stock"]

stop.call
order.pay
log # => ["receipt, paid", "stock", "stock"]
```

Each subscription gets its own `entry`, so removing one leaves another subscription of the same block in place.

If a listener raises, the ones after it do not run and the error reaches the caller of `pay`. Rescue each one only if that is what you want. In Rails, `ActiveSupport::Notifications` does this for instrumentation.

## State

A table is enough when only the transitions differ. It also shows every rule in one place.

```ruby
class Ticket
  class NotAllowed < StandardError; end

  TRANSITIONS = {
    "open" => { start: "doing", close: "closed" }.freeze,
    "doing" => { stop: "open", close: "closed" }.freeze,
    "closed" => { reopen: "open" }.freeze
  }.freeze

  attr_reader :status

  def initialize(status = "open") = @status = status

  def fire(event)
    @status = TRANSITIONS.fetch(status).fetch(event) do
      raise NotAllowed, "cannot #{event} a ticket that is #{status}"
    end
  end
end

ticket = Ticket.new
ticket.fire(:start) # => "doing"
ticket.fire(:close) # => "closed"

begin
  ticket.fire(:start)
rescue Ticket::NotAllowed => e
  e.message
end # => "cannot start a ticket that is closed"
```

When each status also has its own behavior, use an object for each and keep the stored value a string:

```ruby
class Draft
  def edit(post, text) = post.text = text
  def publish(post) = post.status = "published"
end

class Published
  def edit(_post, _text) = raise("published posts are fixed")
  def publish(_post) = nil
end

class Post
  STATES = { "draft" => Draft.new, "published" => Published.new }.freeze

  attr_accessor :text, :status

  def initialize = @status = "draft"
  def edit(text) = state.edit(self, text)
  def publish = state.publish(self)

  private

  def state = STATES.fetch(status)
end

post = Post.new
post.edit("hello")
post.publish
post.status # => "published"
post.text # => "hello"
```

All posts share the state objects, so these hold no data. The states need the setters of `Post`, so other code has to call `edit` and `publish` and leave the setters alone.

## Strategy

A hash of lambdas. `fetch` with a block keeps the rule for unknown keys visible.

```ruby
SHIPPING = {
  "standard" => ->(kg) { 5 + kg },
  "express" => ->(kg) { 15 + (2 * kg) },
  "pickup" => ->(_kg) { 0 }
}.freeze

def shipping_cost(method, kg)
  SHIPPING.fetch(method) { raise ArgumentError, "unknown method: #{method}" }.call(kg)
end

shipping_cost("express", 2) # => 19
shipping_cost("pickup", 2) # => 0
```

A strategy with its own settings can be a class with a `call` method. It fits in the same hash:

```ruby
class DistanceRate
  def initialize(per_km:) = @per_km = per_km
  def call(km) = km * @per_km
end

rates = { "van" => DistanceRate.new(per_km: 2), "free" => ->(_km) { 0 } }
rates.transform_values { |rate| rate.call(10) } # => { "van" => 20, "free" => 0 }
```

## Template Method

The base class fixes the order. `footer` is an optional step, and `rows` is a required one.

```ruby
class Report
  def render = [header, *rows, footer].compact.join("\n")

  private

  def header = "== #{self.class.name} =="
  def rows = raise(NotImplementedError, "#{self.class} must define #rows")
  def footer = nil
end

class Sales < Report
  private

  def rows = ["a: 1", "b: 2"]
  def footer = "total: 3"
end

class Stock < Report
  private

  def rows = ["a: 9"]
end

Sales.new.render # => "== Sales ==\na: 1\nb: 2\ntotal: 3"
Stock.new.render # => "== Stock ==\na: 9"
```

Without an existing hierarchy, use a method that takes the varying part as a block.

## Visitor

For a stable set of values, `case`/`in` is usually enough. It raises `NoMatchingPatternError` for a type that is not covered.

```ruby
Num = Data.define(:value)
Add = Data.define(:left, :right)
Mul = Data.define(:left, :right)

def evaluate(node)
  case node
  in Num[value] then value
  in Add[left, right] then evaluate(left) + evaluate(right)
  in Mul[left, right] then evaluate(left) * evaluate(right)
  end
end

def show(node)
  case node
  in Num[value] then value.to_s
  in Add[left, right] then "(#{show(left)} + #{show(right)})"
  in Mul[left, right] then "#{show(left)} * #{show(right)}"
  end
end

tree = Mul.new(Num.new(2), Add.new(Num.new(3), Num.new(4)))
evaluate(tree) # => 14
show(tree) # => "2 * (3 + 4)"
```

Use `accept` when other code adds operations and needs a fixed set of methods to implement:

```ruby
class Image
  def accept(visitor) = visitor.visit_image(self)
  def bytes = 500
end

class Paragraph
  def accept(visitor) = visitor.visit_paragraph(self)
  def text = "hello"
end

class SizeVisitor
  def visit_image(image) = image.bytes
  def visit_paragraph(paragraph) = paragraph.text.bytesize
end

[Image.new, Paragraph.new].sum { |part| part.accept(SizeVisitor.new) } # => 505
```

## Source

The examples are original. The set of patterns follows [Design Patterns in Ruby](https://refactoring.guru/design-patterns/ruby) from Refactoring.Guru, which has a conceptual example for each one.
