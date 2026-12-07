import platform
import sys
import sysconfig
from importlib.metadata import version

import blis
import cymem
import murmurhash
import numpy
import pydantic_core
import preshed
import regex
import spacy
import srsly
import thinc
from markupsafe import escape

print(f"RUNTIME python={sys.version}")
print(f"RUNTIME sys_platform={sys.platform}")
print(f"RUNTIME machine={platform.machine()}")
print(f"RUNTIME sysconfig_platform={sysconfig.get_platform()}")
print(f"RUNTIME ios={platform.ios_ver()}")
assert sys.platform == "ios", f"expected iOS runtime, got {sys.platform}"

expected = {
    "spacy": "3.8.13",
    "thinc": "8.3.13",
    "blis": "1.3.3",
    "cymem": "2.0.13",
    "murmurhash": "1.0.15",
    "preshed": "3.0.13",
    "srsly": "2.5.3",
    "pydantic-core": "2.46.4",
    "markupsafe": "3.0.3",
    "regex": "2025.11.3",
    "numpy": "2.5.2.post1",
    "en-core-web-sm": "3.8.0",
}
for distribution, wanted in expected.items():
    actual = version(distribution)
    assert actual == wanted, f"{distribution}: expected {wanted}, got {actual}"
    print(f"VERSION {distribution}=={actual}")

assert str(escape("<Tess>")) == "&lt;Tess&gt;"

nlp = spacy.load("en_core_web_sm")
doc = nlp("Apple is looking at buying a startup in the UK.")
assert [token.text for token in doc[:3]] == ["Apple", "is", "looking"]
entities = {(entity.text, entity.label_) for entity in doc.ents}
assert ("Apple", "ORG") in entities, entities
assert ("UK", "GPE") in entities, entities

print("MODEL en_core_web_sm loaded")
print("TOKENS " + " | ".join(token.text for token in doc))
print("ENTITIES " + " | ".join(f"{text}:{label}" for text, label in sorted(entities)))
print("PASS full spaCy iOS stack")
