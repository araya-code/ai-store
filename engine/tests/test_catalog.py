import pytest

from aistore_engine import catalog, runtimes
from conftest import make_hw, make_model, variant

TIERS = ("eco", "balanced", "high", "max")
FOUR_TIERS = make_model("m", variants=[
    variant("eco", "eco", vram=2, ram=4),
    variant("balanced", "balanced", vram=6, ram=8),
    variant("high", "high", vram=12, ram=16),
    variant("max", "max", vram=20, ram=24),
])


def test_real_catalog_loads():
    models = catalog.raw()["models"]
    assert len(models) > 20
    ids = [m["id"] for m in models]
    assert len(ids) == len(set(ids))
    assert catalog.get(ids[0])["id"] == ids[0]
    assert catalog.get("no-such-model") is None
    assert catalog.pipelines()
    assert catalog.pipeline("meeting-notes")["steps"]
    assert catalog.pipeline("no-such-pipeline") is None


def test_real_catalog_available_models_are_installable():
    for m in catalog.raw()["models"]:
        if not m.get("available"):
            continue
        assert m["runtime"] in runtimes.RUNTIME_FOR, m["id"]
        assert m["license"], m["id"]
        assert m["variants"], m["id"]
        for v in m["variants"]:
            assert v["tier"] in TIERS, (m["id"], v["id"])
            assert v["files"], (m["id"], v["id"])
            assert v.get("disk_gb") is not None, (m["id"], v["id"])


@pytest.mark.parametrize("vram, ram, expected", [
    (4, 8, "eco"), (8, 16, "balanced"), (16, 32, "high"), (24, 64, "max")])
def test_pick_variant_takes_highest_tier_that_fits(vram, ram, expected):
    picked = catalog.pick_variant(FOUR_TIERS, make_hw(vram=vram, ram=ram))
    assert picked["id"] == expected
    assert picked["verdict"]["level"] in ("great", "ok")


def test_pick_variant_prefers_a_fitting_tight_one_over_a_lower_great_one():
    assert catalog.pick_variant(FOUR_TIERS, make_hw(vram=12, ram=32))["id"] == "high"


def test_pick_variant_when_nothing_fits_takes_the_slow_one():
    model = make_model("m", cpu_ok=True, variants=[
        variant("small", "balanced", vram=6, ram=8), variant("big", "max", vram=40, ram=48)])
    picked = catalog.pick_variant(model, make_hw(vram=2, ram=16))
    assert (picked["id"], picked["verdict"]["level"]) == ("small", "slow")


def test_pick_variant_without_variants():
    assert catalog.pick_variant({"variants": []}, make_hw()) is None


def test_enriched_adds_verdicts_ratings_and_install_record(use_catalog):
    use_catalog(FOUR_TIERS)
    catalog.state.installed.save({"m": {"variant": "eco"}})
    catalog.state.reviews.save({"m": [{"stars": 5}, {"stars": 4}]})
    m = catalog.enriched(make_hw(vram=8, ram=16))["models"][0]
    assert m["recommended_variant"] == "balanced"
    assert m["installed"] == {"variant": "eco"}
    assert m["rating"] == {"count": 2, "avg": 4.5}
    assert [v["verdict"]["level"] for v in m["variants"]] == ["great", "great", "no", "no"]
