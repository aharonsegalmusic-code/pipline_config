# shared folder for all connections/setups
- mongo
- mysql
- elasticsearch
- redis
- kafka consumer
- kafka publisher
- logger

---

# all services are configed the same 

- `config` loads env vars (with defaults so it works locally too) and prints what it got
- `connections` uses the config to open the actual clients — mongo, mysql, es, redis, kafka
- `orchestrator` receives those connections, then starts the loop

# code flow
config -> connections -> orchestrator.start()
