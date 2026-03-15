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

after reading, confirm the following before writing a single line of code:

1. what kafka library will you use, and why not kafka-python?
2. how will you store audio or binary files in mongodb?
3. when will you use pydantic, and where does the model live?
4. where does the wiring section go — main.py or orchestrator?
5. what is the config pattern — what method does __init__ call, and what does it NOT have?

these are not trick questions. the answers are all in the rules file.
if you get any of them wrong, stop and re-read the relevant section before continuing.

once you have confirmed all five, wait for my first task.
```

---

## why the five questions

these are the rules that get silently broken most often:

| question | what gets broken without it |
|---|---|
| kafka library | claude uses kafka-python instead of confluent_kafka |
| binary storage | claude stores raw bytes in a mongo doc field instead of gridfs |
| pydantic | claude skips validation entirely |
| wiring location | claude puts wiring in main.py instead of the orchestrator |
| config pattern | claude adds a validate() method that can never trigger |

making claude answer these out loud before starting forces it to commit to the correct approach.

---

## that's it. claude will be fully up to speed before you give it any task.
