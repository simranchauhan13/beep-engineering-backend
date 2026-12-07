# Beep Engineering Task — Backend Track

A small fresher job feed with a searchable JSON HTTP API.

## Run tests

```bash
python -m pip install pytest
python -m pytest -q
```

## Run the API

No third-party runtime packages are required.

```bash
python server.py
```

The server listens at `http://127.0.0.1:8000`.

Example request:

```text
GET http://127.0.0.1:8000/jobs?city=Pune&q=analyst
```

Optional query parameters:

- `city`: city name (known aliases such as `Bangalore` are normalized)
- `q`: case-insensitive substring matched against the job title
- `fresher_only`: defaults to `true`; set to `false` to include all experience levels

Results are deduplicated and sorted by `posted_on` newest first. The underlying dataset is fictional and supplied for this hiring exercise.
