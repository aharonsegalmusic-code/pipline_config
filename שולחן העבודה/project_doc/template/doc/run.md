# how to run the project

infrastructure runs via docker-compose. python code and tests run locally against it.
terminal on windows: use git bash for all commands below.

---

## local setup

```bash
# create a virtual environment
python -m venv venv

# activate it in git bash
source venv/Scripts/activate

# install all dependencies
pip install -r requirements.txt
```

---

## start infrastructure

```bash
docker compose up -d mongo mysql elasticsearch kafka
```

wait about 20 seconds for everything to be ready before running tests.

---

## run connection tests

```bash
# test all infrastructure at once
python connection_tests/test_all.py

# or test individually
python connection_tests/test_mongo.py
python connection_tests/test_mysql.py
python connection_tests/test_elasticsearch.py
python connection_tests/test_kafka.py
```

---

## run service-level connection tests

```bash
python consumer_only/test_connections.py
python producer_only/test_connections.py
python producer_consumer/test_connections.py
python consumer_only_api/test_connections.py
python producer_only_api/test_connections.py
python producer_consumer_api/test_connections.py
```

---

## run all-services test

```bash
python tests/test_all_services.py
```

---

## start application services (docker)

```bash
# start everything
docker compose up -d

# view logs for one service
docker compose logs -f consumer_only
```

---

## api health endpoints

```bash
curl http://localhost:8001/api/health   # consumer_only_api
curl http://localhost:8002/api/health   # producer_only_api
curl http://localhost:8003/api/health   # producer_consumer_api
```

---

## mysql init (if not using docker-compose auto-init)

```bash
mysql -u root -p < db_setup/init_db.sql
```

---

## ui dashboards

| service       | url                       |
|---------------|---------------------------|
| kafka-ui      | http://localhost:8090      |
| mongo-express | http://localhost:8081      |
| cloudbeaver   | http://localhost:8978      |
| kibana        | http://localhost:5601      |
