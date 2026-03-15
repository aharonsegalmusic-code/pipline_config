# how to use this template

## what is in template/

all 6 service templates are in `template/`. each one is a fully wired boilerplate for a different service pattern:

- `consumer_only` — kafka consumer loop, writes to all dbs
- `producer_only` — reads dbs, publishes to kafka on interval
- `producer_consumer` — consumes kafka, processes, republishes
- `consumer_only_api` — fastapi version of consumer_only
- `producer_only_api` — fastapi version of producer_only
- `producer_consumer_api` — fastapi version of producer_consumer
- `streamlit_dashboard` — data dashboard connected to all dbs
- `connection_tests` — standalone scripts to test each db/kafka connection

---

## how to start a new service

**1. decide what type of service you need:**

| service does | use template |
|---|---|
| reads files/db → publishes kafka | `producer_only` |
| consumes kafka → writes to dbs | `consumer_only` |
| consumes kafka → processes → republishes | `producer_consumer` |
| http api that reads/writes dbs | `consumer_only_api` |
| run-once script | `producer_only` (simplified) |

**2. copy the matching template to root and rename it:**
```bash
cp -r template/consumer_only 2_my_service
```

**3. rename the files inside to match the service name:**
- `consumer_only_config.py` → `my_service_config.py`
- `consumer_only_orchestrator.py` → `my_service_orchestrator.py`

**4. remove connections you don't need:**

open `connections.py` and remove any client the service won't use.
remove the matching env vars from the config and from docker-compose.

for example, if the service doesn't use mysql:
- delete `mysql_client` from `connections.py`
- delete mysql vars from `*_config.py`
- delete mysql env block from docker-compose

**5. fill in the logic:**
- `logic.py` — data transformation
- `dal.py` — database reads/writes
- `orchestrator` — the main loop flow

---

## naming convention

services are named with their stage number first:
```
1_file_ingestor
2_data_storer
3_transcriber
4_analyzer
5_query_api
```

---

## what stays at root (don't move these)

- `shared/` — connection clients used by all services
- `docker-compose.yml` — add each new service here
- `db_setup/` — sql init + es index mappings
- `requirements.txt` — all dependencies for the whole project
- `doc/` — documentation
