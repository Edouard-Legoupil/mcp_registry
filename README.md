
# MCP Registry

A lightweight, developer-first registry of MCP (Model Context Protocol) endpoints.

Built to make MCP servers **discoverable, comparable, and usable by default**.

---

## 🚀 What is this?

MCP (Model Context Protocol) is an open standard that lets AI applications connect to external data sources and tools through a common interface. This registry is a simple layer on top of that ecosystem, providing a shared, machine-readable index of MCP servers + how to use them safely

---

## ⚡ Why it exists

The MCP ecosystem is growing fast:

- Same datasets exposed by multiple MCP servers
- Inconsistent provenance and safeguards
- No shared way to describe failures or limitations

This repo solves a practical problem:

👉 "How does an agent or developer know which MCP to use, and whether to trust it?"

---

## 🧠 Mental model

Think of this registry as:

- **DNS** → where is the MCP endpoint?
- **Metadata layer** → what does it expose, and can I trust it?

It doesn’t host anything. It just makes the ecosystem **legible**.

---

## 🔧 How you use it

### For developers

- Discover existing MCP servers before building your own
- Reuse patterns (provenance, validation, prompting)
- Declare your MCP in a standard format

### For AI agents

- Select the right MCP endpoint at runtime
- Check provenance and freshness signals
- Handle known limitations (truncation, schema, validation)

### For maintainers

- Make your MCP easier to integrate
- Surface assumptions, constraints, and risks clearly

---

## 📂 Structure

```
mcp-registry/
├── registry.yaml        # index of MCPs
├── entries/             # one file per MCP
├── schema/              # validation rules
├── vocab/               # shared terminology
├── examples/            # templates
├── docs/                # design notes
└── tools/               # helpers
```

---

## 📄 Entry format (minimal)

Each MCP is a simple YAML file:

```yaml
id: io.github.example/my-mcp
owner: org
data_source:
  name: dataset
provenance:
  level: direct_wrapper
```

That’s enough to be listed.

Everything else is optional and additive.

---

## 🧩 Shared vocabulary

We include a minimal shared language for:

- **incident tags**: stale_data, schema_drift, grounding_failure
- **provenance levels**: direct_wrapper, transformed, aggregated

This is where interoperability starts.

---

## ➕ Add your MCP (2 minutes)

1. Copy `examples/minimal-entry.yaml` or `examples/full-entry.yaml`
2. Fill required fields
3. Add file to `entries/`
4. Register it in `registry.yaml`
5. Open a PR

No approval workflow. No central authority.

---

## 🎯 Design principles

- **Simple > complete**
- **Visible > controlled**
- **Self-declared > centrally curated**
- **Evolves through use**

---

## ✅ What success looks like

- MCP repos ship standard metadata by default
- Agents look up MCPs before calling them
- Provenance becomes explicit, not implicit
- Patterns converge without central coordination

---

## 🤝 Contributing

PRs welcome:

- Add MCP entries
- Improve schema
- Extend vocab
- Share patterns

---

## 📜 License

MIT
