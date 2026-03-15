# kafka pipeline boilerplate

a multi-service kafka pipeline boilerplate with mongo, mysql, and elasticsearch connections.
three vanilla python services and three fastapi mirror services, all sharing a common connection layer.

---

## data flow

```
[producer_only] ──► topic_out ──────────────────────────────────────────►
                                                                          │
[producer_consumer] ◄── topic_pc_in      topic_pc_out ──►               │
        │                                                                 │
        └──► mongo / mysql / elasticsearch                                │
                                                                          │
[consumer_only] ◄── topic_in ◄──────────────────────────────────────────┘
        │
        └──► mongo collection_1/2 / mysql table_1/2 / elasticsearch test_index_1/2
```

---

## services

| service               | type        | port | group                   | description                                    |
|-----------------------|-------------|------|-------------------------|------------------------------------------------|
| consumer_only         | loop        | —    | consumer_only_group     | reads from topic_in, writes to all databases   |
| producer_only         | loop        | —    | consumer_only_group     | reads databases, publishes to topic_out        |
| producer_consumer     | loop        | —    | producer_consumer_group | consumes topic_pc_in, enriches, publishes out  |
| consumer_only_api     | fastapi     | 8001 | consumer_only_group     | http mirror of consumer_only                   |
| producer_only_api     | fastapi     | 8002 | consumer_only_group     | http mirror of producer_only                   |
| producer_consumer_api | fastapi     | 8003 | producer_consumer_group | http mirror of producer_consumer               |

---

## infrastructure

| service        | port  | ui            | ui port |
|----------------|-------|---------------|---------|
| kafka          | 9092  | kafka-ui      | 8090    |
| mongodb        | 27017 | mongo-express | 8081    |
| mysql          | 3306  | cloudbeaver   | 8978    |
| elasticsearch  | 9200  | kibana        | 5601    |

---

## kafka topics

| topic         | producer          | consumer              |
|---------------|-------------------|-----------------------|
| topic_in      | external / mock   | consumer_only         |
| topic_out     | producer_only     | external / mock       |
| topic_pc_in   | external / mock   | producer_consumer     |
| topic_pc_out  | producer_consumer | external / mock       |

---

## databases

**mongodb** — `test_mongo_db`
- `collection_1` — main records
- `collection_2` — related records

**mysql** — `test_db_sql`
- `table_1` — main records (auto-increment pk)
- `table_2` — related records (fk → table_1.id)

**elasticsearch**
- `test_index_1` — mirrors collection_1 / table_1
- `test_index_2` — mirrors collection_2 / table_2
- `system-logs` — all service logs

---

## quick start

```bash
# start all infrastructure
docker compose up -d mongo mysql elasticsearch kafka

# wait ~20 seconds, then run connection tests
python connection_tests/test_all.py

# start all services
docker compose up -d
```

---

## project structure

```
project_doc/
├── shared/                        shared connection and logger classes
├── consumer_only/                 kafka consumer (vanilla python)
├── producer_only/                 kafka producer (vanilla python)
├── producer_consumer/             kafka consumer + producer (vanilla python)
├── consumer_only_api/             fastapi version of consumer_only
├── producer_only_api/             fastapi version of producer_only
├── producer_consumer_api/         fastapi version of producer_consumer
├── db_setup/                      mysql init sql + elasticsearch index mappings
├── connection_tests/              standalone infra connection tests
├── tests/                         all-services test runner
├── doc/                           documentation
├── docker-compose.yml
├── .env
└── requirements.txt
```
