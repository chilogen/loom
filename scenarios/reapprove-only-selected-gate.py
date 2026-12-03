# Scenario: reapproving one stale requirement gate on the page leaves the other gate waiting for its own human judgment, in either order
# Checks: design/project.md "The framework development practice is the framework repository's own extension" and REQ-1's independently judged design and scenario gates; guards FIX-7

from lib import *

framework()
port = loom(
    "open", "--no-browser", "--port", "0", "--print-port",
    env={"LOOM_ACTOR": "page-reviewer"},
).strip()
atexit.register(lambda: loom("open", "--stop"))


def get(path):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}") as response:
        return json.loads(response.read())


def cards(id_):
    return {
        card["gate"]: card
        for card in get("/judgments")["judgments"]
        if card["id"] == id_
    }


def choose(id_, option):
    body = json.dumps({"id": id_, "set": option["set"]}).encode()
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/judge", body,
        {"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        assert response.status == 200, response.read().decode()


observations = []
for number, (chosen, other) in enumerate(
    (("design", "scenarios"), ("scenarios", "design")), start=1,
):
    id_ = f"REQ-{number}"
    loom("new", "requirement", f"independent approval with {chosen} first")
    for section in ("design", "scenarios"):
        loom("write", id_, section, input=f"Original {section} for {id_}.\n")
    loom("write", id_, "trace", input="Greenfield: touches no existing files.\n")
    loom("set", id_, "traced=yes")
    loom(
        "set", id_, "design_by=initial-reviewer", "scenarios_by=initial-reviewer",
        env={"LOOM_GATE_BY": "initial-reviewer"},
    )
    loom("set", id_, "status=building")
    assert not cards(id_), f"{id_}: both original judgments should be current"
    for section in ("design", "scenarios"):
        loom("write", id_, section, input=f"Revised {section} for {id_}.\n")

    before = cards(id_)
    assert set(before) == {"design", "scenarios"}, before
    option = before[chosen]["options"][0]
    other_option = before[other]["options"][0]
    choose(id_, option)
    remaining = set(cards(id_))
    after = get(f"/doc/{id_}")
    print(f"{id_}: chose {chosen}; remaining cards: {sorted(remaining)}", flush=True)
    observations.append((id_, chosen, other, option, remaining, after))

    choose(id_, other_option)
    assert not cards(id_), f"{id_}: both separately chosen judgments should be current"


for id_, chosen, other, option, remaining, after in observations:
    assert remaining == {other}, (
        f"{id_}: choosing only {chosen} must leave {other} waiting for approval; "
        f"remaining cards were {sorted(remaining)}"
    )
    assert after["status"] == "building", after
    assert after["meta"][f"{chosen}_by"] == "page-reviewer", after
    assert after["meta"][f"{other}_by"] == "initial-reviewer", after
    contains(option["writes"], f"{chosen}_by=")
    absent(option["writes"], f"{other}_by=")
