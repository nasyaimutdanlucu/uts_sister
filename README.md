UTS Pub-Sub Log Aggregator

Sebuah layanan PUB-Sub log aggregator yang menerima event/log dari publisher, dan dilanjutkan dengan proses dari subscriber/aggregator yang bersifat idempotent.

-Endpoint POST /publish: Menerima batch atau single event; validasi skema
-GET /events: Mengembalikan daftar event unik yang telah diproses
-GET /stats: Menampilkan: received, unique_processed, duplicate_dropped, topics, uptime
-queue: Melakukan dedup berdasarkan (topic, event_id)
-aggregator(subscriber): Memproses event dari internal

Cara build:
docker build --no-cache -t utsku .

Cara run:
docker run --rm -p 8080:8080 -v ${PWD}/data:/app/data --name utsku utsku