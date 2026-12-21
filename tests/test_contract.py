"""Offline checks for API responses, catalog data and examples."""

import csv
import json
import unittest
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import yaml
from jsonschema import Draft202012Validator

from backend.app.main import app, catalog, health, scalation_image


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "api/examples"
SPEC = yaml.safe_load((ROOT / "api/openapi.yaml").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "data/morph-catalog.seed.json").read_text(encoding="utf-8"))
SCHEMAS = SPEC["components"]["schemas"]
CROSS = SPEC["paths"]["/api/v1/crosses"]["post"]


def validator(name):
    """Keep local OpenAPI references resolvable inside the schema document."""
    return Draft202012Validator({
        "components": SPEC["components"],
        "$ref": f"#/components/schemas/{name}",
    })


def body(node):
    return node["content"]["application/json"]


def fixture(filename):
    return json.loads((EXAMPLES / filename).read_text(encoding="utf-8"))


class ContractTest(unittest.TestCase):
    def test_schemas_and_health(self):
        for name, schema in SCHEMAS.items():
            with self.subTest(schema=name):
                Draft202012Validator.check_schema(schema)
        route = "/api/v1/health"
        runtime = app.openapi()
        self.assertIn(route, runtime["paths"])
        example = body(SPEC["paths"][route]["get"]["responses"]["200"])["example"]
        self.assertEqual(health().model_dump(), example)
        self.assertEqual(fixture("health.response-200.json"), example)
        validator("Health").validate(example)

    def test_catalog(self):
        validator("Catalog").validate(CATALOG)
        self.assertEqual(CATALOG["species"], "Pogona vitticeps")
        sources = {s["id"] for s in CATALOG["sources"]}
        self.assertEqual(len(sources), len(CATALOG["sources"]))
        for record in CATALOG["loci"] + CATALOG["appearance_options"]:
            self.assertLessEqual(set(record["sources"]), sources)
        for option in CATALOG["appearance_options"]:
            self.assertEqual(option["calculatorStatus"], "appearance_only")
            self.assertEqual(option["inheritanceModel"], "not_calculated")
        loci = {row["id"]: row for row in CATALOG["loci"]}
        self.assertEqual(len(loci), len(CATALOG["loci"]))
        active = {key for key, row in loci.items() if row["calculatorStatus"] == "mvp"}
        self.assertEqual(active, {"hypo", "trans", "scalation"})
        self.assertEqual(active, set(SCHEMAS["Genotype"]["required"]))
        self.assertEqual(set(loci) - active, {"zero", "witblits"})
        for key in active:
            options = loci[key]["genotypeOptions"]
            pair_name = SCHEMAS["Genotype"]["properties"][key]["$ref"].split("/")[-1]
            pairs = [opt["alleles"] for opt in options if opt["id"] != "unknown"]
            self.assertCountEqual(pairs, SCHEMAS[pair_name]["examples"])
            self.assertEqual([opt["alleles"] for opt in options if opt["id"] == "unknown"], [None])
            for pair in pairs:
                validator(pair_name).validate(pair)

    def test_collection(self):
        self.assertEqual(catalog().model_dump(), CATALOG)
        loci = {row["id"]: row for row in CATALOG["loci"]}
        cards = CATALOG["collection"]
        self.assertCountEqual([row["id"] for row in cards], ["hypo", "trans", "leatherback", "silkback"])
        for card in cards:
            locus = loci[card["locusId"]]
            self.assertEqual(locus["calculatorStatus"], "mvp")
            self.assertIn(card["source_id"], locus["sources"])
            self.assertIn(card["id"], locus["visualEffects"])
        self.assertEqual(set(CATALOG["glossary"]), {
            "morph", "phenotype", "genotype", "locus", "allele", "carrier",
            "recessive", "incompleteDominance",
        })

    def test_photo_credits(self):
        with (ROOT / "data/asset-register.csv").open(encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), len({row["asset_id"] for row in rows}))
        for row in rows:
            with self.subTest(asset=row["asset_id"]):
                self.assertTrue((ROOT / row["local_path"]).is_file())
                for key in ("creator", "license", "attribution_text", "trait_claim"):
                    self.assertTrue(row[key].strip())
                for key in ("source_url", "license_url", "permission_reference", "trait_evidence_source"):
                    self.assertTrue(row[key].startswith("https://"))

    def test_comparison(self):
        photo = CATALOG["scalationComparison"]
        with (ROOT / "data/asset-register.csv").open(encoding="utf-8") as file:
            assets = {row["asset_id"]: row for row in csv.DictReader(file)}
        asset = assets["scalation-3a"]
        self.assertEqual(photo["credit"], asset["attribution_text"])
        self.assertEqual(photo["licenseUrl"], asset["license_url"])
        sources = {row["id"]: row["url"] for row in CATALOG["sources"]}
        self.assertEqual(sources[photo["source_id"]], asset["trait_evidence_source"])
        response = scalation_image()
        self.assertEqual(response.media_type, "image/jpeg")
        self.assertEqual(response.path, ROOT / asset["local_path"])
        for path in ["/api/v1/catalog", photo["url"]]:
            actual = app.openapi()["paths"][path]["get"]
            spec = SPEC["paths"][path]["get"]
            self.assertEqual(actual["operationId"], spec["operationId"])
            self.assertEqual(set(actual["responses"]), set(spec["responses"]))

    def test_unavailable_catalog(self):
        expected = fixture("unavailable.response-503.json")
        with TemporaryDirectory() as folder, patch("backend.app.main.DATA", Path(folder)):
            for response in [catalog(), scalation_image()]:
                self.assertEqual(response.status_code, 503)
                self.assertEqual(json.loads(response.body), expected)
            for invalid in ["{", "{}"]:
                (Path(folder) / "morph-catalog.seed.json").write_text(invalid)
                self.assertEqual(catalog().status_code, 503)
            self.assertEqual(health().status, "ok")

    def test_invalid_catalog_references(self):
        duplicate = deepcopy(CATALOG)
        duplicate["loci"].append(duplicate["loci"][0])
        missing = deepcopy(CATALOG)
        missing["collection"][0]["source_id"] = "missing"
        deferred = deepcopy(CATALOG)
        deferred["collection"][0]["locusId"] = "zero"
        with TemporaryDirectory() as folder, patch("backend.app.main.DATA", Path(folder)):
            for data in [duplicate, missing, deferred]:
                (Path(folder) / "morph-catalog.seed.json").write_text(json.dumps(data))
                response = catalog()
                self.assertEqual(response.status_code, 503)
                validator("ErrorResponse").validate(json.loads(response.body))

    def test_known_examples(self):
        requests = body(CROSS["requestBody"])["examples"]
        responses = body(CROSS["responses"]["200"])["examples"]
        self.assertEqual(requests.keys(), responses.keys())
        for name, request in requests.items():
            with self.subTest(case=name):
                data = fixture(f"{name}.request.json")
                result = fixture(f"{name}.response-200.json")
                self.assertEqual(data, request["value"])
                self.assertEqual(result, responses[name]["value"])
                validator("CrossRequest").validate(data)
                validator("CrossResponse").validate(result)
                self.assertEqual(data["catalog_version"], CATALOG["catalog_version"])
                for key in ("catalog_version", "model_version"):
                    self.assertEqual(result[key], CATALOG[key])
                for rows in [*result["loci"].values(), result["phenotypes"]]:
                    parts = [row["probability"] for row in rows]
                    self.assertEqual(sum(Fraction(**p) for p in parts), 1)

    def test_silkback_notice(self):
        result = fixture("classicLeatherbacks.response-200.json")
        notice, = result["warnings"]
        self.assertEqual(notice["code"], "SILKBACK_POSSIBLE")
        self.assertEqual(notice["probability"], {"numerator": 1, "denominator": 4})
        sources = {s["id"]: s for s in CATALOG["sources"]}
        source = sources[notice["source_id"]]
        self.assertEqual(source["url"], "https://doi.org/10.1242/jeb.234427")
        self.assertEqual(fixture("hypoCarriers.response-200.json")["warnings"], [])

    def test_invalid_inputs(self):
        schema = validator("CrossRequest")
        original = fixture("hypoCarriers.request.json")
        for patch in ({"hypo": None}, {"hypo": "unknown"}, {"trans": ["T"]},
                      {"zero": ["Z", "z"]}, {"witblits": ["W", "w"]},
                      {"palette": "red"}, {"scalation": ["S", "?"]}):
            with self.subTest(patch=patch):
                data = deepcopy(original)
                data["parents"]["a"]["genotype"].update(patch)
                self.assertFalse(schema.is_valid(data))

    def test_error_examples(self):
        errors = body(CROSS["responses"]["422"])["examples"]
        expected = {f"{name}.response-422.json": item["value"] for name, item in errors.items()}
        expected["catalogMismatch.response-409.json"] = body(CROSS["responses"]["409"])["example"]
        unavailable = SPEC["components"]["responses"]["Unavailable"]
        expected["unavailable.response-503.json"] = body(unavailable)["example"]
        for filename, example in expected.items():
            self.assertEqual(fixture(filename), example)
            validator("ErrorResponse").validate(example)
