Penjelasan:
Dalam karakteristik sistem terdistribusi dan trade-off, akan diimplementasikan asyncio dan FastApi dan menggunakan at-least-once sehingga diperlukan idempotency karena akan terdapat duplikasi maka pada implementasi membuat dedup_store.py. Dan menggunakan arsitektur Publish-Subscribe dengan /publish yang menjadi publisher dan aggregator sebagai subscriber. Menggunakan skema penamaan pada implementasi yaitu {"topic:", "event_id"} dan juga menggunakan timestamp, serta menggunakan SQLite untuk mitigasi.
Pada implementasi, eventual consistency sudah berhasil ketika event yang duplikat ketika container yang dijalankan ulang karena menggunakan idempotency dan dedup. Dan dengan menggunakan get endpoint /stats yang berfungsi menghitung received_by_aggregator, unique_processed dan duplicate_dropped.

Link Youtube: https://youtu.be/gpQFVbykJLc?si=KdqLbznCvXuNHyvb

Build:
docker build --no-cache -t utsku .

Run:
docker run --rm -p 8080:8080 -v ${PWD}/data:/app/data --name utsku utsku