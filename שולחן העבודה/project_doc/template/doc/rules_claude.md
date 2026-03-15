start session claude --dangerously-skip-permissions
Use  ->  /btw <- to ask a quick side question without interrupting Claude's current work    
# project generation rules for educational backend templates

this file defines the rules you must follow when generating an educational project.
it is a rules document only and does not request any code by itself.
remember this is for educational purposes so keep everything at a learning-level standard.
prioritize simplicity and clarity over industry high standards.

---

## ⚠ mandatory compliance — read this before writing any code

these rules are not suggestions. every section in this file is a requirement.
when a rule shows a specific library, class name, or pattern — use exactly that. do not substitute.

the most commonly missed rules — you MUST get these right:

| topic | required | forbidden |
|---|---|---|
| kafka library | `confluent_kafka` | `kafka-python`, `aiokafka`, anything else |
| binary file storage | gridfs (`gridfs.GridFS`) | storing raw bytes in a regular mongo document field |
| incoming data validation | pydantic `BaseModel` | no validation, manual dict checks |
| kafka consumer loop | `get_message()` in shared client | re-implementing poll loops in orchestrators |
| config pattern | `load()` + print in `__init__` | `validate()`, dotenv, any other pattern |
| elasticsearch version | `elasticsearch==8.13.2` python client, `8.13.4` docker image | version 9 or above — the API changed and `body=` was removed |

if you are about to write code that conflicts with any row in this table — stop and re-read the relevant section.

---

## 1 output rules
- claude code builds the entire project directly — folders, files, and all code
- start by creating the folder and file structure first
- then fill in the code file by file

---

## 2 language and tooling rules
- all application code must be written in python
- comments and documentation must be in english
- bash commands are allowed only in clearly marked markdown code blocks labeled `bash`
- do not include any hebrew text in any generated file
- always prefer the simplest, most beginner-friendly library for any task
  - use the kind of tools found on geeksforgeeks or w3schools tutorials
  - do not use complex industry-grade or cloud-based tools unless explicitly requested
  - examples of correct choices:
    - ocr: `pytesseract` not google cloud vision
    - audio to text: `speech_recognition` with `recognize_google` not whisper or deepgram
    - http requests: `requests` not httpx or aiohttp
    - image processing: `Pillow` not opencv unless needed
  - the code should look like something a student would write following a tutorial

---

## 3 python code style rules
- keep the code very simple and beginner friendly
- prefer clarity over performance and advanced tricks
- do not use advanced patterns
  - no complex abstractions
  - no design patterns beyond simple classes for connection wrappers and orchestrators
- the code must not look ai-generated
  - no overly verbose or decorative comments
  - no "helper" naming patterns like `_helper`, `_util`, `_handler` unless truly needed
  - no unnecessary wrapper functions or abstractions
  - no comments that just repeat what the code obviously does (like `# create logger` above `logger = get_logger()`)
  - keep it natural — like a student wrote it, not a machine
- async usage rule
  - default: do not use async functions — only regular synchronous functions using `def`
  - exception: if i explicitly request beanie you may use `async def` and `await` only in the service(s) that require beanie
  - keep all other services fully synchronous
  - do not introduce async just for style or symmetry
  - if there is a strictly needed reason to use async then make 2 files — one with async and one without — the file without async is the default
- do not use type hints anywhere
  - no `: str`, `: list`, and no `-> something`
  - exception: pydantic models require type hints for field definitions — that is ok
- use capital letters only where python or libraries require or convention suggests
  - example `FastAPI` import is ok
  - for custom class names you may keep them lowercase for simplicity
- comments in code must follow these strict rules
  - only lowercase letters are allowed in comments
  - comment lines must not end with punctuation dots
- variable and parameter naming must be clear and descriptive
  - no unclear shortened names like `fs`, `es`, `f`, `r`, `db`
  - use full descriptive names that explain what the variable is
  - examples of bad names: `fs`, `es`, `f`, `r`, `msg`
  - examples of good names: `gridfs_storage`, `elasticsearch_client`, `file_handle`, `redis_client`, `kafka_message`
  - exception: loop variables like `i`, `j` in simple for loops are ok
  - exception: well-known standard abbreviations in their original context are ok (e.g. `os`, `sys`, `json`)

---

## 4 architecture rules

### 4.1 project root
- `docker-compose.yml` at root
- `.env` at root for docker-compose variable substitution
- `data/` folder at root for any shared static json or seed data
- `shared/` folder at root (see section 4.3)
- `tests/` folder at root (see section 4.4)
- `connection_tests/` folder at root (see section 4.5)
- `doc/` folder at root (see section 4.6)
- `requirements.txt` at root — single file with all dependencies for the whole project
- `0.general/` folder at root — personal templates and assets, completely unrelated to the project
  - must be in `.gitignore` and `.dockerignore`
  - never reference, read, copy, or use anything from this folder
  - never include it in any dockerfile, docker-compose, or code
  - pretend it does not exist

### 4.2 service structure
- if there are multiple services then the project must be structured as multiple services in separate folders
- each service must be usable and testable as an independent unit
- each service should be small and focused with these files
  - `main.py` for the entry point (minimal — just imports and calls)
  - `<name>_orchestrator.py` for the main logic flow — receives all dependencies via constructor
  - `<name>_config.py` for environment variable loading — simple class using `os.getenv()`
  - `router.py` for api endpoints (only if the service is a web api)
  - `Dockerfile` inside the service folder
  - `__init__.py` in each package folder (empty, no logic)
- wiring section — lives at the bottom of the orchestrator file, not in main.py
  - creates the logger via `shared/logger.py`
  - creates the config
  - creates each component passing dependencies in
  - assembles the orchestrator with all components
- `main.py` just imports the assembled orchestrator and calls it

### naming convention for services
- services that **only save or move data** without transforming it should be named by their data flow
  - examples: `file_to_mongo_es`, `data_to_redis`, `events_to_postgres`
  - these services just read from one place and write to another — no modification of the data itself
- services that **transform, modify, extract from, or enrich data** should use action words like processor, transcriber, analyzer, etc
  - examples: `audio_transcriber`, `text_processor`, `image_analyzer`
  - these services change the data, add to it, or extract new information from it
- do not use vague names like `file_processor` for a service that only saves data

### 4.3 shared folder
the `shared/` folder at root contains reusable modules used by multiple services:
- `logger.py` — creates a logger with `get_logger("service-name")`, replaces print() everywhere
- `kafka_consumer.py` — shared kafka consumer class
- `kafka_publisher.py` — shared kafka publisher class
- `mongo_connection.py` — shared mongo connection class
- `es_connection.py` — shared elasticsearch connection (only if project uses elasticsearch)
- any shared data models
- `__init__.py` (empty)

every service imports from shared — for example:
```python
from shared.logger import get_logger
from shared.kafka_publisher import KafkaPublisher
```

every dockerfile must copy the shared folder into the container:
```dockerfile
COPY shared/ ./shared/
```

if a service also needs connection modules specific to itself (for example a dashboard needing its own mongo/redis connections), it can have a `connection/` subfolder inside the service folder.

### 4.4 tests folder
- `tests/` folder at root
- for each logic/feature in the code make a file with a simple test for it
- tests are simple standalone scripts — not pytest style — just run directly with `python tests/test_name.py`
- each test demonstrates one feature/flow in a micro way in isolation
- example: if the program processes images, the test has one image going through the flow in simple steps — one function per process step
- each test file must have a clear docstring explaining the flow and what is happening
- if a library is used in the test then add a very short explanation of the library
- demo files rule: if the test needs input files (images, audio, json, etc.) — use real demo files provided by the user. never create dummy or fake files. if no demo files were provided, ask the user for them
- every test file must clearly separate simulation code from actual project code using big visible comments like this:

```python
# ============================================================
# SIMULATION SETUP — this code is not part of the main project
# it only exists to set up the test environment
# ============================================================
temp_file = tempfile.NamedTemporaryFile(suffix=".wav")
# ... setup code ...

# ============================================================
# ACTUAL PROJECT CODE — this is the real logic from the project
# from: file_ingestor/ingestor_orchestrator.py
# ============================================================
path = Path(temp_file.name)
metadata = {
    "file_name": path.name,
    "file_size": path.stat().st_size,
}
# ... actual logic ...

# ============================================================
# SIMULATION VERIFICATION — checking the results
# ============================================================
print("metadata:", metadata)
```

this makes it immediately clear what is the real code being demonstrated and what is just scaffolding

### 4.5 connection_tests folder
- `connection_tests/` folder at root
- purpose: verify that all infrastructure services (kafka, mongo, elasticsearch, redis, mysql, etc.) are reachable and configured correctly
- this folder is not part of the project runtime — it is a standalone diagnostic tool
- one file per infrastructure dependency:
  - `test_kafka.py` — connects to kafka, creates a test topic, produces and consumes a test message, then cleans up
  - `test_mongo.py` — connects to mongo, inserts a test document, reads it back, then deletes it
  - `test_elasticsearch.py` — connects to elasticsearch, indexes a test document, searches for it, then deletes it
  - (add more as needed per project: `test_redis.py`, `test_mysql.py`, etc.)
- one combined file: `test_all.py` — runs all connection checks in sequence, prints a summary of what passed and what failed
- each file must:
  - print clear success/failure messages
  - if a connection fails, print the error and a suggested fix (like "make sure mongo is running on port 27017")
  - clean up anything it creates (delete test documents, topics, etc.)
- these tests run locally against running infrastructure — run with `python connection_tests/test_mongo.py`
- the connection config in these files uses the same `os.getenv()` pattern with local defaults from the rules

### 4.6 doc folder
- `doc/` folder at root
- contains all markdown documentation files for the project:
  - `README.md` — project overview, flow diagram, service table, infra table, topics table, quick start, project structure
  - `run.md` — how to run the project
    - must include a "local setup" section explaining how to create a venv, activate it, and install requirements.txt
    - infrastructure (kafka, mongo, etc.) runs via docker-compose, but python code and tests run locally against it
    - terminal on windows is git bash — all commands should work in git bash
    - include activation command for git bash: `source venv/Scripts/activate`
  - `project_state.md` — tracks the current state of the project (files, services, infrastructure, task log)
  - any sql documentation files (if the project uses sql)
  - any other markdown documentation
- `doc/` must be in `.gitignore` and `.dockerignore`
- this folder is for documentation only — no code, no config, no runtime files
- `project_state.md` must be updated by claude code at the end of every task (see section 4.7)

### 4.7 project_state.md update rule
- at the end of every task, claude code must update `doc/project_state.md`
- update the following sections:
  - `current status` — last updated date, total tasks completed, total files
  - `task log` — add a new row for the completed task
  - `file list` — add any new files created in this task
  - `tech stack` — add any new tools introduced
  - `infrastructure` — add any new infrastructure services
  - `application services` — add any new app services
  - `kafka topics` — add any new topics
  - `project structure` — update the tree to reflect current state
  - `detailed summary` — update the description if the system changed

---

## 5 data access and sql rules

### general guidelines
- do not use orm features or magic methods
- always use plain sql strings for database operations
- keep sql very simple and readable
- sql keywords must be written in CAPITAL LETTERS
  - examples: SELECT, FROM, WHERE, INSERT INTO, VALUES, ORDER BY, GROUP BY

### sql style constraints
- only return the columns explicitly requested in the task
- do not add extra context columns unless explicitly asked
- aliases are allowed — use `AS` for readable column and table names
- subqueries are allowed where they make the query clearer
- CTEs (common table expressions) are encouraged — use the `WITH` syntax to define named subqueries at the top, then use them in the main query below. this is the preferred style for complex queries
- window functions are not allowed unless explicitly requested
- a query can use JOIN, WHERE, GROUP BY, HAVING, ORDER BY, subqueries, and CTEs freely

### commenting rules for sql
- always include a short clear comment explaining what the query does in order of execution
- example style
  - `# join cities to countries, left join official country languages, select city country language, order by country and city`
- comments should be simple readable and directly match the sql query logic
- do not describe internal ids or joins unless they appear in the output

---

## 6 sql documentation file rule
- if the project includes any sql in code
  - you must also include a dedicated markdown file for sql commands only
  - it must recreate the exact sql queries used in code
  - each query must be labeled like this
    - `note -- problem number and basic description`
  - then provide the complete working query inside a sql code block

---

## 7 error handling and extra code rules
- do not add any error handling unless explicitly requested
- assume all inputs and services work correctly
- exception: health check endpoints may use try/except to report service status
- the goal is bare minimum code — only what is strictly needed to fulfill the task
- if you add any code that is not part of the bare minimum mandatory logic — such as:
  - input filtering or validation (like glob patterns, type checks)
  - defensive defaults or safety checks
  - fallback values or retry logic
  - any extra robustness not explicitly asked for
- then you must:
  1. mark it with a visible comment block like this:
  ```python
  # --------------------------------------------------------
  # EXTRA: input filtering — not explicitly requested
  # reason: prevents processing non-wav files that might be in the folder
  # source: implied by task saying "list all .wav files"
  # --------------------------------------------------------
  wav_files = list(folder.glob("*.wav"))
  ```
  2. state the source — one of:
     - `explicitly requested` — the task instructions said to do this
     - `implied by task` — the task said something general that could mean this
     - `added by claude` — not in the instructions at all, added for safety/robustness
  3. explain briefly why it is there
- this applies to all code in the project — services, shared modules, tests, everything
- when in doubt, keep the code minimal and do not add extras

---

## 8 connection modules rules

### 8.1 shared connections vs service-specific connections
- reusable connection clients (kafka consumer, kafka publisher, mongo, elasticsearch) go in the `shared/` folder
- these shared clients receive their config via constructor parameters — they do not read env vars themselves
- each service's config class reads the env vars and passes them to the shared clients during wiring
- if a service needs a connection only it uses (like dashboard needing redis), it can have a `connection/` subfolder

### 8.2 environment variables
use `os.getenv("VAR_NAME", "local_default_value")` or `os.environ.get("VAR_NAME", "local_default_value")` to read config.
the local default value is what you use during local development.
in docker/production, the env var is set in docker-compose and overrides the default.

```python
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
MONGO_DB = os.getenv("MONGO_DB", "my_database")
```

do not use `dotenv_values`, do not use `.env.local` files, do not merge dicts.
just `os.getenv("KEY", "default")` and nothing else.

**config class attribute naming:** attributes on a config class must use UPPERCASE names that match the env var they load. config values are constants — they are set once at startup and never change, so UPPERCASE is the correct python convention.

```python
class IngestorConfig:
    def __init__(self):
        self.KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
        self.KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "file-events")
        self.ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
        self.LOG_INDEX = os.getenv("LOG_INDEX", "system-logs")
```

### 8.3 shared logger module
file: `shared/logger.py`

the logger writes to both stdout and elasticsearch. every log entry is also indexed in elasticsearch for monitoring via kibana. the ES handler is built into the logger class so any `logger.info()` or `logger.error()` call automatically goes to both stdout and ES — no extra code needed in the services.

```python
import logging
from elasticsearch import Elasticsearch
from datetime import datetime


class Logger:

    _logger = None

    @classmethod
    def get_logger(cls, name="podcast-system", es_host="http://localhost:9200",
                   log_index="system-logs", level=logging.DEBUG):
        if cls._logger:
            return cls._logger

        logger = logging.getLogger(name)
        logger.setLevel(level)

        if not logger.handlers:
            elasticsearch_client = Elasticsearch(es_host)

            class ESHandler(logging.Handler):
                def emit(self, record):
                    try:
                        elasticsearch_client.index(index=log_index, document={
                            "timestamp": datetime.utcnow().isoformat(),
                            "level": record.levelname,
                            "logger": record.name,
                            "message": record.getMessage()
                        })
                    except Exception as error:
                        print(f"es log failed: {error}")

            logger.addHandler(ESHandler())
            logger.addHandler(logging.StreamHandler())

        cls._logger = logger
        return logger
```

usage in any service:
```python
from shared.logger import Logger

logger = Logger.get_logger(
    name="file-to-mongo-es",
    es_host=config.es_host,
    log_index=config.log_index
)
logger.info("service started")
logger.error("failed to store file: %s", error_message)
```

rules:
- every success must be logged with `logger.info()`
- every failure must be logged with `logger.error()` including the error type and full message
- the `es_host` and `log_index` come from each service's config class
- the logger is a singleton — `get_logger()` returns the same instance after the first call
- all services import `Logger` from `shared.logger` and call `Logger.get_logger()`

### 8.4 shared kafka publisher
file: `shared/kafka_publisher.py`

> **required library: `confluent_kafka`** — do not use `kafka-python` or any other kafka library. the import must be `from confluent_kafka import Producer`.

```python
import json
from confluent_kafka import Producer


class KafkaPublisher:

    def __init__(self, bootstrap_servers, topic_name, logger):
        self.producer = Producer({"bootstrap.servers": bootstrap_servers})
        self.topic_name = topic_name
        self.logger = logger

    def publish(self, event):
        value = json.dumps(event).encode("utf-8")
        self.producer.produce(topic=self.topic_name, value=value)
        self.producer.flush()
        self.logger.info("published to %s", self.topic_name)
```

### 8.5 shared kafka consumer
file: `shared/kafka_consumer.py`

> **required library: `confluent_kafka`** — do not use `kafka-python` or any other kafka library. the import must be `from confluent_kafka import Consumer`.

```python
import json
from confluent_kafka import Consumer


class KafkaConsumerClient:

    def __init__(self, bootstrap_servers, group_id, logger):
        self.consumer = Consumer({
            "bootstrap.servers": bootstrap_servers,
            "group.id": group_id,
            "auto.offset.reset": "earliest"
        })
        self.logger = logger

    def subscribe(self, topics):
        if isinstance(topics, str):
            topics = [topics]
        self.consumer.subscribe(topics)
        self.logger.info("subscribed to %s", topics)

    def get_message(self):
        while True:
            kafka_message = self.consumer.poll(5)
            if kafka_message is None:
                self.logger.info("no message, polling again...")
                continue
            if kafka_message.error():
                self.logger.error("kafka error: %s", kafka_message.error())
                continue
            value = kafka_message.value()
            if not value:
                self.logger.warning("empty message received")
                continue
            return json.loads(value)

    def close(self):
        self.consumer.close()
```

`get_message()` blocks until a valid message arrives and returns a plain python dict. the poll loop, error checking, and json decoding all live here — orchestrators do not repeat this logic.

### 8.6 shared mongo connection
file: `shared/mongo_connection.py`

```python
from pymongo import MongoClient


class Mongo:
    def __init__(self, uri, db_name):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        self.db = self.client[db_name]

    def collection(self, name):
        return self.db[name]

    def close(self):
        self.client.close()
```

### 8.7 shared elasticsearch connection

> **version lock: elasticsearch 8 only**
> - python client: `elasticsearch==8.13.2` — pin this exact version in every requirements.txt
> - docker image: `docker.elastic.co/elasticsearch/elasticsearch:8.13.4`
> - kibana image: `docker.elastic.co/kibana/kibana:8.13.4`
> - do NOT use version 9 or above — the python client removed the `body=` parameter in v9 which breaks existing code
> - do NOT use unpinned `elasticsearch` in requirements.txt — it will install v9 and break

> **ES 8 api rules — the `body=` parameter was deprecated in v8 and removed in v9:**
> - `setup_index`: use `mappings=mapping["mappings"]` not `body=mapping`
> - `index`: use `document=doc` not `body=doc`
> - `update`: use `doc=fields` not `body={"doc": fields}`
> - `search`: use `**query` to unpack the body dict, or pass individual keyword args — not `body=query`
> - `get`: returns `result["_source"]` — access it directly
file: `shared/es_connection.py`

```python
from elasticsearch import Elasticsearch


class ElasticsearchClient:

    def __init__(self, host):
        self.client = Elasticsearch(host)

    def setup_index(self, index_name, mapping):
        if not self.client.indices.exists(index=index_name):
            self.client.indices.create(index=index_name, body=mapping)

    def index_document(self, index_name, doc_id, document):
        self.client.index(index=index_name, id=doc_id, document=document)

    def close(self):
        self.client.close()
```

`setup_index()` must be called once at service startup (in the wiring section) before any documents are indexed. it creates the index with explicit field type mappings only if it does not already exist. explicit mappings prevent elasticsearch from guessing field types via dynamic mapping, which causes issues with `keyword` vs `text` fields in filters and aggregations.

example mapping for the podcast-metadata index:
```python
mapping = {
    "mappings": {
        "properties": {
            "file_name":        {"type": "keyword"},
            "file_size":        {"type": "integer"},
            "created_at":       {"type": "keyword"},
            "modified_at":      {"type": "keyword"},
            "file_path":        {"type": "keyword"},
            "transcription":    {"type": "text"},
            "bds_percent":      {"type": "float"},
            "is_bds":           {"type": "boolean"},
            "bds_threat_level": {"type": "keyword"}
        }
    }
}
elasticsearch_client.setup_index(config.ES_INDEX, mapping)
```

### 8.8 shared redis connection
file: `shared/redis_connection.py`

```python
import redis


class RedisClient:

    def __init__(self, host, port, password=None):
        self.client = redis.Redis(
            host=host,
            port=port,
            password=password,
            decode_responses=True
        )

    def push(self, queue_name, value):
        self.client.lpush(queue_name, value)

    def peek(self, queue_name):
        return self.client.lindex(queue_name, 0)

    def pop(self, queue_name):
        return self.client.rpop(queue_name)

    def get_all(self, queue_name):
        return self.client.lrange(queue_name, 0, -1)

    def remove(self, queue_name, value):
        self.client.lrem(queue_name, 1, value)

    def set_value(self, key, value, ttl=None):
        self.client.set(key, value, ex=ttl)

    def get_value(self, key):
        return self.client.get(key)

    def delete_key(self, key):
        self.client.delete(key)

    def increment(self, key):
        return self.client.incr(key)

    def close(self):
        self.client.close()
```

queue behavior: `push()` uses LPUSH, `pop()` uses RPOP — together this gives FIFO (first in, first out) queue behavior. for stack (LIFO) behavior, use `push()` + LPOP instead.

the class also includes basic key-value methods (set_value, get_value, delete_key, increment) for caching and counters.

### 8.9 shared mysql connection
file: `shared/mysql_connection.py`

```python
import mysql.connector


class MySQLClient:

    def __init__(self, host, port, user, password, database):
        self.connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            connection_timeout=3
        )
        self.cursor = self.connection.cursor()

    def execute(self, query, params=None):
        self.cursor.execute(query, params)
        self.connection.commit()

    def fetch_all(self, query, params=None):
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def close(self):
        self.cursor.close()
        self.connection.close()
```

---

## 9 kafka patterns

### 9.1 consumer loop pattern in orchestrator
`get_message()` now lives in `KafkaConsumerClient` (see section 8.5). orchestrators do not repeat the poll loop. every kafka consumer service must follow this structure:

```python
def start(self, topic):
    self.kafka_consumer.subscribe(topic)
    self.logger.info("consumer started, waiting for messages...")
    while True:
        data = self.kafka_consumer.get_message()
        self.logger.info("pulled: %s", data.get("file_name", "unknown"))
        self.process(data)
```

### 9.2 producer send pattern
every kafka publish must follow this pattern via the shared publisher:

```python
event = {"key": "value"}
self.publisher.publish(event)
```

the shared publisher handles json encoding, producing, and flushing internally.

---

## 10 mongodb patterns

### 10.1 insert
```python
collection.insert_one(document_dict)
```

### 10.2 find one
```python
# exclude _id from results
result = collection.find_one({"order_id": some_id}, {"_id": 0})
```

### 10.3 find many
```python
cursor = collection.find(
    {"status": {"$ne": "DONE"}},
    {"_id": 0, "order_id": 1, "status": 1}
)
results = list(cursor)
```

### 10.4 update one
```python
collection.update_one(
    {"order_id": some_id},
    {"$set": {"status": "COMPLETED", "updated_at": timestamp}}
)
```

### 10.5 gridfs — store and retrieve binary files

> **required for all binary files** — audio, images, pdfs, or any raw bytes must be stored using gridfs. do NOT store binary data as a field in a regular mongo document (`{"file_bytes": ...}`). that approach breaks above mongodb's 16mb document limit and is not the correct pattern.

use gridfs when storing large binary files like audio, images, or pdfs in mongodb.

store a file:
```python
import gridfs

fs = gridfs.GridFS(mongo.db)
with open(file_path, "rb") as f:
    file_id = fs.put(f, filename=file_name, doc_id=unique_id)
```

retrieve a file:
```python
out = fs.find_one({"doc_id": unique_id})
data = out.read()
```

rules:
- always pass a custom identifier (like `doc_id`) as extra metadata when storing
- this lets you find the file later without relying on the gridfs internal `_id`
- use `fs.find_one()` with your custom field to retrieve
- always open files in binary mode (`"rb"`) when storing

rules:
- always use `{"_id": 0}` in projections to exclude mongo internal id
- always use `$set` for updates
- filter is always the first argument, update/projection is second

---

## 11 redis cache-aside pattern

whenever a service needs to cache data, use this exact pattern:

```python
import json

# check cache
cached = r.get(cache_key)
if cached:
    result = json.loads(cached)
    # use cached result
else:
    result = fetch_from_database()
    r.set(cache_key, json.dumps(result), ex=TTL_SECONDS)
    # use fresh result
```

for cache invalidation (when data changes):
```python
r.delete(cache_key)
```

rules:
- always serialize to json before storing in redis: `json.dumps()`
- always deserialize after reading: `json.loads()`
- always set a ttl with `ex=seconds`
- always use `r.delete(key)` when data becomes stale

---

## 12 fastapi patterns

### 12.1 app entry point
file: `<service>/main.py`

```python
from fastapi import FastAPI
from routes import router

app = FastAPI(
    title="my service",
    version="1.0.0"
)

app.include_router(
    router,
    prefix="/api",
    tags=["main"]
)


@app.get("/")
def root():
    return {"message": "service is running"}
```

### 12.2 router module
file: `<service>/router.py`

> **pydantic is required for validating incoming data** — any data entering the system (from kafka messages, http requests, or file events) must be validated against a pydantic `BaseModel`. do not trust raw dicts. define the model in the router file (not a separate models file) and use `model.model_dump()` to convert to dict.

```python
from fastapi import APIRouter, File, UploadFile
from pydantic import BaseModel
import json

router = APIRouter(
    prefix="/data",
    tags=["data"],
)


# pydantic model for validation
class Item(BaseModel):
    item_id: str
    name: str
    status: str = "PENDING"


@router.post("/upload")
def upload_file(file: UploadFile = File(...)):
    data = json.loads(file.file.read())
    return {"count": len(data)}


@router.get("/item/{item_id}")
def get_item(item_id):
    return item
```

### 12.3 health check endpoint
```python
@router.get("/health")
def health():
    return {"status": "healthy", "service": "my-service"}
```

rules:
- pydantic models are defined inside the router file, not in a separate models file
- file upload uses `UploadFile = File(...)`
- routers are mounted with `app.include_router(router, prefix=..., tags=[...])`
- pydantic type hints are the only allowed type hints in the project
- use `model.model_dump()` to convert pydantic model to dict

### 12.4 sql fastapi pattern (database + dal + router)

when a fastapi service queries a sql database, use this three-layer pattern:

#### database class
file: `<service>/database.py`

the database class handles all connection management — open, close, cursor, commit, rollback. no sql queries live here.

```python
import os
import mysql.connector
from mysql.connector import Error

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root_pwd")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "podcast_db")


class Database:

    def __init__(self):
        self.host = DB_HOST
        self.port = DB_PORT
        self.user = MYSQL_USER
        self.password = MYSQL_PASSWORD
        self.database = MYSQL_DATABASE

    def _get_connection(self):
        return mysql.connector.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
        )

    def query(self, sql, params=None):
        if params is None:
            params = ()
        conn = None
        cursor = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return rows
        except Error as error:
            print("database query error:", error)
            raise
        finally:
            if cursor is not None:
                try:
                    cursor.close()
                except Exception:
                    pass
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

    def execute(self, sql, params=None):
        if params is None:
            params = ()
        conn = None
        cursor = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(sql, params)
            conn.commit()
        except Error as error:
            print("database execute error:", error)
            if conn is not None:
                conn.rollback()
            raise
        finally:
            if cursor is not None:
                try:
                    cursor.close()
                except Exception:
                    pass
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass


db = Database()
```

#### table config
file: `<service>/table_config.py`

all CREATE TABLE statements live here. run at service startup to ensure tables exist. tables must have auto-increment primary keys and foreign key relationships where applicable.

```python
from database import db


def setup_tables():
    # main table with auto increment id
    db.execute("""
        CREATE TABLE IF NOT EXISTS podcast_files (
            id INT AUTO_INCREMENT PRIMARY KEY,
            doc_id VARCHAR(64) UNIQUE,
            file_name VARCHAR(255),
            file_size INT,
            created_at VARCHAR(50),
            modified_at VARCHAR(50),
            transcription TEXT
        )
    """)

    # related table with foreign key
    db.execute("""
        CREATE TABLE IF NOT EXISTS threat_analysis (
            id INT AUTO_INCREMENT PRIMARY KEY,
            file_id INT,
            bds_percent FLOAT,
            is_bds BOOLEAN,
            bds_threat_level VARCHAR(20),
            analyzed_at VARCHAR(50),
            FOREIGN KEY (file_id) REFERENCES podcast_files(id)
        )
    """)
```

rules:
- every table has `id INT AUTO_INCREMENT PRIMARY KEY`
- foreign keys use the auto-increment `id` from the parent table
- `doc_id` is UNIQUE but not the primary key — the auto-increment `id` is the pk
- `setup_tables()` is called once at startup in `main.py`

#### dal (data access layer)
file: `<service>/dal.py`

all sql queries live here. each function is one query. the function calls `db.query()` or `db.execute()` and returns the result. comments above each function explain the query logic.

```python
from database import db


# --- EXAMPLE QUERIES (templates — uncomment and adapt when data is available) ---


# # basic select with order by
# def get_all_files_sorted():
#     # select all files, order by file size descending
#     sql = """
#         SELECT doc_id, file_name, file_size
#         FROM podcast_files
#         ORDER BY file_size DESC
#     """.strip()
#     return db.query(sql)


# # where clause filtering
# def get_large_files(min_size):
#     # select files larger than a given size
#     sql = """
#         SELECT doc_id, file_name, file_size
#         FROM podcast_files
#         WHERE file_size > %s
#         ORDER BY file_size DESC
#     """.strip()
#     return db.query(sql, (min_size,))


# # join — combine files with their threat analysis
# def get_files_with_threats():
#     # join podcast_files to threat_analysis on file_id
#     sql = """
#         SELECT podcast_files.doc_id, podcast_files.file_name,
#                threat_analysis.bds_percent, threat_analysis.bds_threat_level
#         FROM podcast_files
#         JOIN threat_analysis ON threat_analysis.file_id = podcast_files.id
#         ORDER BY threat_analysis.bds_percent DESC
#     """.strip()
#     return db.query(sql)


# # left join — all files including those without analysis
# def get_all_files_with_optional_threats():
#     # left join so files without analysis still appear
#     sql = """
#         SELECT podcast_files.doc_id, podcast_files.file_name,
#                threat_analysis.bds_percent, threat_analysis.bds_threat_level
#         FROM podcast_files
#         LEFT JOIN threat_analysis ON threat_analysis.file_id = podcast_files.id
#         ORDER BY podcast_files.file_name
#     """.strip()
#     return db.query(sql)


# # group by with count
# def count_files_by_threat_level():
#     # count files per threat level
#     sql = """
#         SELECT threat_analysis.bds_threat_level, COUNT(podcast_files.id) AS file_count
#         FROM podcast_files
#         JOIN threat_analysis ON threat_analysis.file_id = podcast_files.id
#         GROUP BY threat_analysis.bds_threat_level
#         ORDER BY file_count DESC
#     """.strip()
#     return db.query(sql)


# # having — filter on aggregates
# def get_threat_levels_with_multiple_files():
#     # only return threat levels that have more than 1 file
#     sql = """
#         SELECT threat_analysis.bds_threat_level, COUNT(podcast_files.id) AS file_count
#         FROM podcast_files
#         JOIN threat_analysis ON threat_analysis.file_id = podcast_files.id
#         GROUP BY threat_analysis.bds_threat_level
#         HAVING COUNT(podcast_files.id) > 1
#     """.strip()
#     return db.query(sql)


# # subquery — files with above-average bds percent
# def get_above_average_threats():
#     # find files where bds_percent is above the average
#     sql = """
#         SELECT podcast_files.doc_id, podcast_files.file_name, threat_analysis.bds_percent
#         FROM podcast_files
#         JOIN threat_analysis ON threat_analysis.file_id = podcast_files.id
#         WHERE threat_analysis.bds_percent > (
#             SELECT AVG(bds_percent) FROM threat_analysis
#         )
#         ORDER BY threat_analysis.bds_percent DESC
#     """.strip()
#     return db.query(sql)


# # cte (common table expression) — rank files by danger
# def get_ranked_threats():
#     # define a cte with threat data, then select from it
#     sql = """
#         WITH threat_data AS (
#             SELECT podcast_files.doc_id, podcast_files.file_name,
#                    threat_analysis.bds_percent, threat_analysis.bds_threat_level
#             FROM podcast_files
#             JOIN threat_analysis ON threat_analysis.file_id = podcast_files.id
#         )
#         SELECT doc_id, file_name, bds_percent, bds_threat_level
#         FROM threat_data
#         WHERE bds_threat_level != 'none'
#         ORDER BY bds_percent DESC
#     """.strip()
#     return db.query(sql)


# # window function — row number ranking
# def get_files_ranked_by_size():
#     # rank files by size within each threat level
#     sql = """
#         SELECT podcast_files.doc_id, podcast_files.file_name, podcast_files.file_size,
#                threat_analysis.bds_threat_level,
#                ROW_NUMBER() OVER (
#                    PARTITION BY threat_analysis.bds_threat_level
#                    ORDER BY podcast_files.file_size DESC
#                ) AS size_rank
#         FROM podcast_files
#         JOIN threat_analysis ON threat_analysis.file_id = podcast_files.id
#     """.strip()
#     return db.query(sql)
```

#### router calling dal
file: `<service>/router.py`

the router imports dal functions and calls them. it formats the raw tuples into json-friendly dicts.

```python
from fastapi import APIRouter
from dal import get_all_files_sorted, get_files_with_threats

router = APIRouter()


# @router.get("/files/sorted")
# def files_sorted_route():
#     rows = get_all_files_sorted()
#     result = []
#     for row in rows:
#         result.append({
#             "doc_id": row[0],
#             "file_name": row[1],
#             "file_size": int(row[2])
#         })
#     return result


# @router.get("/files/with-threats")
# def files_with_threats_route():
#     rows = get_files_with_threats()
#     result = []
#     for row in rows:
#         result.append({
#             "doc_id": row[0],
#             "file_name": row[1],
#             "bds_percent": float(row[2]),
#             "bds_threat_level": row[3]
#         })
#     return result
```

rules:
- database class handles ALL connection management — dal never opens/closes connections
- dal functions contain ONLY sql queries — no connection logic, no formatting
- router handles ONLY http + response formatting — no sql, no connection logic
- `table_config.py` runs at startup to create tables
- every table has auto-increment id and foreign keys where applicable
- example queries are commented out as templates — uncomment and adapt when data is available
- one dal function = one sql query
- comments above each dal function explain the query in plain english

---

## 13 docker rules

### 13.1 per-service dockerfile
every service must have its own dockerfile inside its folder.
every dockerfile copies the shared folder.

for consumer/script services:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ ./shared/
COPY <service>/ ./
CMD ["python", "main.py"]
```

for fastapi services:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ ./shared/
COPY <service>/ ./
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

for streamlit services:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ ./shared/
COPY <service>/ ./
CMD ["streamlit", "run", "dashboard.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

if the service needs shared data files add:
```dockerfile
COPY data/ ./data/
```

### 13.2 requirements.txt — per-service files
each service folder has its own `requirements.txt` listing only the packages that service actually uses. the dockerfile copies and installs from the service's own file.

```
file_ingestor/requirements.txt         confluent-kafka, elasticsearch
file_to_mongo_es/requirements.txt      confluent-kafka, pymongo, elasticsearch
audio_transcriber/requirements.txt     confluent-kafka, elasticsearch, SpeechRecognition
content_analyzer/requirements.txt      confluent-kafka, elasticsearch
data_gateway/requirements.txt          fastapi, uvicorn, pymongo, elasticsearch
```

the dockerfile copies its own requirements file:
```dockerfile
COPY <service>/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
```

a root `requirements.txt` still exists with all packages combined — used only for running tests and connection_tests locally. it is not referenced by any dockerfile.

### 13.3 docker-compose style
the compose file must follow this structure and style:

```yaml
#############################################################################################################
##################################+---------------------------+##############################################
##################################|     ~  IMAGES   ~         |##############################################
##################################+---------------------------+##############################################
#############################################################################################################

services:
# +--------------------+
# |       MONGO        |
# +--------------------+
  mongo:
    image: mongo:7
    ...

# +--------------------+
# |   MONGO UI (WEB)   |
# +--------------------+
  mongo-express:
    ...

#############################################################################################################
##################################+---------------------------+##############################################
##################################|     ~   CODE   ~          |##############################################
##################################+---------------------------+##############################################
#############################################################################################################

# +------------------------+
# | service_name           |
# +------------------------+
  service_name:
    build:
      context: .
      dockerfile: service_name/Dockerfile
    ...
```

rules:
- ascii art separators between infrastructure (IMAGES) and application code (CODE) sections
- each service gets a box-style comment header
- `context: .` is always the project root so COPY paths work
- `dockerfile:` points to the service-specific dockerfile
- no `command:` override — CMD is in the dockerfile
- environment variables here override `os.getenv()` defaults in code
- all services must be on the same docker network
- infrastructure services come first, each with its UI companion
- application services come after the CODE separator
- `restart: "no"` for run-once scripts
- `restart: unless-stopped` for loop services and apis
- every infrastructure service gets a UI companion when available:
  - mongo -> mongo-express
  - kafka -> kafka-ui
  - mysql -> cloudbeaver
  - redis -> redisinsight
  - elasticsearch -> kibana

**kafka image:** always use `confluentinc/cp-kafka` (not bitnami/kafka). confluent is the primary maintainer of the kafka ecosystem and the confluent-kafka python library — using the same vendor for the broker and the client avoids version compatibility issues.

```yaml
kafka:
  image: confluentinc/cp-kafka:7.8.3
  environment:
    KAFKA_NODE_ID: 1
    KAFKA_PROCESS_ROLES: broker,controller
    KAFKA_LISTENERS: PLAINTEXT://:9092,CONTROLLER://:9093
    KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:9092
    KAFKA_CONTROLLER_LISTENER_NAMES: CONTROLLER
    KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT
    KAFKA_CONTROLLER_QUORUM_VOTERS: 1@kafka:9093
    CLUSTER_ID: MkU3OEVBNTcwNTJENDM2Qk
  ports:
    - "9092:9092"
  restart: unless-stopped
```

always use the latest stable versions of all infrastructure images at time of project creation.

### 13.4 .env file for docker-compose
the `.env` file at root is only for docker-compose `${VAR}` substitution.
it contains the values that docker-compose.yml references with `${...}` syntax.

```
MONGO_DB=my_database
```

---

## 14 docstring rules

every python file must have a short simple docstring at the very top.
do not put filename comments like `# file: something.py` at the top.
the docstring is the first thing in the file — before any imports.

### 14.1 first docstring — short summary
format — three lines max, plain and simple:
```python
"""
what this file does in one sentence
gets: what it receives or reads
gives: what it produces or sends
"""
```

example for a kafka consumer service:
```python
"""
consumes file events from kafka and stores audio in mongo gridfs and metadata in elasticsearch
gets: json messages from kafka topic file-events
gives: audio binary to mongodb gridfs, metadata to elasticsearch
"""
```

example for a config file:
```python
"""
loads environment variables for the file ingestor service
gets: env vars or defaults
gives: config values to other modules
"""
```

### 14.2 second docstring — flow, variables, and strategy
immediately after the first docstring (still before imports), add a second docstring that documents the internal flow, key variables/components, and the reasoning behind important decisions in this file.

format:
```python
"""
flow:
    1. receives message from kafka with file path and metadata
    2. reads the wav file from the shared volume
    3. computes sha-256 hash of file content as doc_id
    4. stores wav binary in mongodb gridfs with doc_id
    5. indexes metadata in elasticsearch with doc_id

components:
    kafka_consumer - confluent kafka consumer, polls file-events topic
    gridfs_storage - pymongo gridfs instance, stores binary audio files
    elasticsearch_client - elasticsearch connection, indexes metadata documents
    publisher - kafka publisher, sends confirmation to file-processed topic
    config - environment variables for all connection strings and topic names

strategy:
    - sha-256 hash of file bytes is used as doc_id so any service can recompute the same id
      independently from the file content — no coordination between services needed
    - file is read into memory once and reused for both hashing and gridfs storage
      to avoid reading the file twice
    - metadata is indexed in elasticsearch before storing the binary in gridfs
      so the document exists for queries even if gridfs storage is slow
"""
```

rules:
- the flow section lists the steps in order — what happens from start to finish
- the components section lists key variables/objects and what they are in plain english
- the strategy section explains WHY key decisions were made — not what the code does, but the reasoning behind it
  - why this data structure or format was chosen
  - why this service computes something itself instead of receiving it
  - why steps are done in a specific order
  - why a specific library or approach was chosen over alternatives
- strategy is especially important for orchestrator files where design decisions are made
- for simple files (config, __init__) the second docstring can be skipped
- only include strategy points that are non-obvious — do not explain things that are self-evident from the code

### 14.3 general docstring rules
- every `.py` file gets at least the first docstring
- keep it very short and simple
- no INPUT/OUTPUT/FLOW labels — just plain english
- no uppercase section headers inside the docstring
- do not repeat the filename in the docstring

---

## 15 readme rules

every project must have a `doc/README.md` with:
- project title and one-line description
- ascii flow diagram showing the full data pipeline
- table of services with ports and descriptions
- table of infrastructure with ports
- table of message broker topics with producer and consumer columns
- quick start section with docker compose command and example curl/api calls
- project structure tree showing all folders and key files

---

## 16 service types

projects can contain four types of services:

### 16.1 run-once script
- runs once when container starts then exits
- `restart: "no"` in compose
- `CMD ["python", "main.py"]`
- example: data seeder, migration script

### 16.2 loop service (consumer)
- runs in a while True loop polling kafka or another source
- `restart: unless-stopped` in compose
- `CMD ["python", "main.py"]`
- uses the orchestrator pattern with get_message + start methods

### 16.3 fastapi service
- http api
- `restart: unless-stopped` in compose
- `CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "XXXX"]`
- has `main.py` and `router.py`

### 16.4 streamlit dashboard
- web dashboard for visualization
- `restart: unless-stopped` in compose
- `CMD ["streamlit", "run", "dashboard.py", "--server.port", "8501", "--server.address", "0.0.0.0"]`
- has `dashboard.py` as the entry point
