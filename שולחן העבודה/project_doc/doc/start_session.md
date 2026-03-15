# how to start a new session

## 1. create a branch for the new project

```bash
git checkout main
git checkout -b <project-name>
```

---

## 2. open terminal in the project folder and run

```bash
claude --dangerously-skip-permissions
```

---

## 3. paste this as your first message to claude

```
before we start, read these two files in order:

1. doc/claude_context.md — full project context, structure, and decisions
2. doc/rules_claude.md — code generation rules you must follow for everything in this project

important: what you see in this project is a full boilerplate with all connections and configs wired up —
mongo, mysql, elasticsearch, redis, kafka consumer, kafka publisher.
not every project will need all of them. keep that in mind and be ready to remove what is not needed
once you know what we are building.

once you have read both files, confirm what the project is, what state it is in, and what the rules are.
then wait for my first task.
```

---

## that's it. claude will be fully up to speed before you give it any task.
