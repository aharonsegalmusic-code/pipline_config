# claude context — pipeline boilerplate

this file is for claude to read at the start of a new session to get full context on this project.

---

## what this project is

a kafka pipeline boilerplate with 6 services, all database connections wired up, and docker-compose ready to run.
the logic files are intentionally empty — this is the starting structure, not a finished app.

**repo:** https://github.com/aharonsegalmusic-code/pipline_config.git
**branches:** `main` (full boilerplate), `clean_config` (snapshot before new work)

---

## rules file

all code generation must follow:
`C:\Users\a0527\שולחן העבודה\rules_claude.md`

key rules to always remember:
- no type hints (except pydantic models)
- no async (unless beanie is explicitly requested)
- no error handling (except health check endpoints)
- no complex abstractions
- comments lowercase, no ending dots
- wiring lives at the bottom of the orchestrator file, not in main.py
- `main.py` is minimal — just imports the orchestrator and calls start()

---

## project structure

```
project_doc/
├── shared/                     connection clients used by all services
│   ├── mongo_connection.py
│   ├── mysql_connection.py
│   ├── es_connection.py
│   ├── redis_connection.py
│   ├── kafka_consumer.py
│   ├── kafka_publisher.py
│   └── logger.py
│
├── consumer_only/              kafka consumer loop → writes to all dbs
├── producer_only/              reads dbs → publishes to kafka on interval
├── producer_consumer/          consumes kafka → processes → republishes
├── consumer_only_api/          fastapi version of consumer_only (port 8001)
├── producer_only_api/          fastapi version of producer_only (port 8002)
├── producer_consumer_api/      fastapi version of producer_consumer (port 8003)
├── streamlit_dashboard/        data dashboard connected to all dbs (port 8501)
│
├── db_setup/
│   ├── init_db.sql             mysql table creation
│   └── es_index_config.py      elasticsearch index mappings
│
├── connection_tests/           standalone infra connection scripts
├── tests/                      all-services connection test
├── doc/                        documentation
├── docker-compose.yml
├── .env
└── requirements.txt
```

each service folder has the same shape:
```
<service>/
├── main.py                     entry point — imports orchestrator, calls start()
├── <service>_orchestrator.py   main loop + wiring section at bottom
├── <service>_config.py         env var loading with defaults + startup print
├── connections.py              opens all db/kafka clients using config
├── dal.py                      all database reads/writes
├── logic.py                    all data transformation (pandas)
├── models.py                   pydantic models
├── Dockerfile
└── requirements.txt
```

---

## config pattern (what we use)

```python
class ConsumerOnlyConfig:

    def __init__(self):
        self.load()
        print(f"[consumer_only] config loaded — KAFKA_BOOTSTRAP:{self.KAFKA_BOOTSTRAP} ...")

    def load(self):
        self.KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:29092")
        # ... all vars with defaults
```

- `load()` owns all env reading
- startup print confirms what was loaded
- no validate() — all vars have defaults so validation would be dead code

---

## docker-compose decisions

- all infrastructure services have `healthcheck` blocks
- all code services use `condition: service_healthy` in `depends_on`
- this prevents restart loops caused by services starting before infra is ready

healthcheck commands used:
- mongo: `mongosh --quiet --eval "db.adminCommand('ping')"`
- mysql: `mysqladmin ping -h localhost -u root -p$$MYSQL_ROOT_PASSWORD`
- elasticsearch: `curl -f http://localhost:9200/_cluster/health`
- kafka: `kafka-broker-api-versions --bootstrap-server localhost:9092`
- redis: `redis-cli ping`

---

## infrastructure

| service       | image                       | port  | ui            | ui port |
|---------------|-----------------------------|-------|---------------|---------|
| kafka         | confluentinc/cp-kafka:7.8.3 | 9092  | kafka-ui      | 8090    |
| mongo         | mongo:7                     | 27017 | mongo-express | 8081    |
| mysql         | mysql:8.3                   | 3306  | cloudbeaver   | 8978    |
| elasticsearch | elasticsearch:9.0.2         | 9200  | kibana        | 5601    |
| redis         | redis:7                     | 6379  | redisinsight  | 5540    |

---

## kafka topics

| topic        | producer              | consumer          |
|--------------|-----------------------|-------------------|
| topic_in     | external              | consumer_only     |
| topic_out    | producer_only         | external          |
| topic_pc_in  | external              | producer_consumer |
| topic_pc_out | producer_consumer     | external          |

---

## databases

**mongo** — `test_mongo_db`: `collection_1`, `collection_2`
**mysql** — `test_db_sql`: `table_1`, `table_2` (table_2 has fk → table_1.id)
**elasticsearch** — `test_index_1`, `test_index_2`, `system-logs`
**redis** — not seeded, ready for caching use

---

## current state

boilerplate is complete and pushed. logic files (`logic.py`, `dal.py`) are empty stubs.
next step is to implement actual business logic for whatever the project needs to do.
