from jobfeed.feed import load, search, fresher_feed

JOBS = load("data/jobs.json")

def test_default_is_fresher_only_and_newest_first():
    out = search(JOBS)
    assert len(out) == len(fresher_feed(JOBS)) > 0
    dates = [j["posted_on"] for j in out]
    assert dates == sorted(dates, reverse=True)

def test_city_filter_uses_aliases_and_case():
    for q in ("bangalore", "BENGALURU", " Bangalore "):
        out = search(JOBS, city=q)
        assert out and all(j["city"] == "Bengaluru" for j in out)

def test_role_filter_is_case_insensitive_substring():
    out = search(JOBS, role_contains="ANALYST")
    assert out and all("analyst" in j["title"].lower() for j in out)

def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))

def test_no_duplicates_in_results():
    out = search(JOBS, fresher_only=False)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in out]
    assert len(keys) == len(set(keys))
