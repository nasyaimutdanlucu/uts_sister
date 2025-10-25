Penjelasan:

Link Youtube:

Build:
docker build --no-cache -t utsku .

Run:
docker run --rm -p 8080:8080 -v ${PWD}/data:/app/data --name utsku utsku