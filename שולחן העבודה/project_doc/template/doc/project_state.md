# project state

## current status

| field           | value                        |
|-----------------|------------------------------|
| last updated    | 2026-03-15                   |
| tasks completed | 1                            |
| total files     | ~60                          |
| phase           | boilerplate — connections ready, logic pending |

---

## task log

| # | task                                         | status    | date       |
|---|----------------------------------------------|-----------|------------|
| 1 | create full boilerplate — 6 services, all db connections, docker, tests | done | 2026-03-15 |

---

## next steps

- verify all connections with `python connection_tests/test_all.py`
- create mock data and seed mongo, mysql, elasticsearch
- implement actual logic in each `logic.py`
- implement actual dal queries in each `dal.py`

---

## application services

| service               | type    | port | status     |
|-----------------------|---------|------|------------|
| consumer_only         | loop    | —    | boilerplate |
| producer_only         | loop    | —    | boilerplate |
| producer_consumer     | loop    | —    | boilerplate |
| consumer_only_api     | fastapi | 8001 | health only |
| producer_only_api     | fastapi | 8002 | health only |
| producer_consumer_api | fastapi | 8003 | health only |

---

## infrastructure

| service       | image                        | port  | ui            | ui port |
|---------------|------------------------------|-------|---------------|---------|
| kafka         | confluentinc/cp-kafka:7.8.3  | 9092  | kafka-ui      | 8090    |
| mongodb       | mongo:7                      | 27017 | mongo-express | 8081    |
| mysql         | mysql:8.3                    | 3306  | cloudbeaver   | 8978    |
| elasticsearch | elasticsearch:8.13.0         | 9200  | kibana        | 5601    |

---

## kafka topics

| topic        | producer          | consumer          | group                   |
|--------------|-------------------|-------------------|-------------------------|
| topic_in     | (mock / external) | consumer_only     | consumer_only_group     |
| topic_out    | producer_only     | (mock / external) | consumer_only_group     |
| topic_pc_in  | (mock / external) | producer_consumer | producer_consumer_group |
| topic_pc_out | producer_consumer | (mock / external) | producer_consumer_group |

---

## databases

**mongodb** — `test_mongo_db`
- `collection_1`
- `collection_2`

**mysql** — `test_db_sql`
- `table_1` (auto-increment pk, record_id unique)
- `table_2` (auto-increment pk, fk → table_1.id)

**elasticsearch**
- `test_index_1` (mapping in db_setup/es_index_config.py)
- `test_index_2` (mapping in db_setup/es_index_config.py)
- `system-logs`  (mapping in shared/logger.py)

---

## file list

```
shared/__init__.py
shared/logger.py
shared/kafka_consumer.py
shared/kafka_publisher.py
shared/mongo_connection.py
shared/es_connection.py
shared/mysql_connection.py

consumer_only/__init__.py
consumer_only/main.py
consumer_only/consumer_only_orchestrator.py
consumer_only/consumer_only_config.py
consumer_only/connections.py
consumer_only/dal.py
consumer_only/logic.py
consumer_only/models.py
consumer_only/test_connections.py
consumer_only/requirements.txt
consumer_only/Dockerfile

producer_only/__init__.py
producer_only/main.py
producer_only/producer_only_orchestrator.py
producer_only/producer_only_config.py
producer_only/connections.py
producer_only/dal.py
producer_only/logic.py
producer_only/models.py
producer_only/test_connections.py
producer_only/requirements.txt
producer_only/Dockerfile

producer_consumer/__init__.py
producer_consumer/main.py
producer_consumer/producer_consumer_orchestrator.py
producer_consumer/producer_consumer_config.py
producer_consumer/connections.py
producer_consumer/dal.py
producer_consumer/logic.py
producer_consumer/models.py
producer_consumer/test_connections.py
producer_consumer/requirements.txt
producer_consumer/Dockerfile

consumer_only_api/__init__.py
consumer_only_api/main.py
consumer_only_api/router.py
consumer_only_api/consumer_only_api_config.py
consumer_only_api/connections.py
consumer_only_api/dal.py
consumer_only_api/logic.py
consumer_only_api/models.py
consumer_only_api/test_connections.py
consumer_only_api/requirements.txt
consumer_only_api/Dockerfile

producer_only_api/__init__.py
producer_only_api/main.py
producer_only_api/router.py
producer_only_api/producer_only_api_config.py
producer_only_api/connections.py
producer_only_api/dal.py
producer_only_api/logic.py
producer_only_api/models.py
producer_only_api/test_connections.py
producer_only_api/requirements.txt
producer_only_api/Dockerfile

producer_consumer_api/__init__.py
producer_consumer_api/main.py
producer_consumer_api/router.py
producer_consumer_api/producer_consumer_api_config.py
producer_consumer_api/connections.py
producer_consumer_api/dal.py
producer_consumer_api/logic.py
producer_consumer_api/models.py
producer_consumer_api/test_connections.py
producer_consumer_api/requirements.txt
producer_consumer_api/Dockerfile

db_setup/__init__.py
db_setup/init_db.sql
db_setup/es_index_config.py

connection_tests/test_mongo.py
connection_tests/test_mysql.py
connection_tests/test_elasticsearch.py
connection_tests/test_kafka.py
connection_tests/test_all.py

tests/test_all_services.py

docker-compose.yml
.env
.gitignore
.dockerignore
requirements.txt
doc/README.md
doc/run.md
doc/project_state.md
```
