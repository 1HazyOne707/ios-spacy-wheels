from setuptools import Extension, setup

setup(
    name="tess-ios-stack-smoke",
    version="0.0.1",
    description="Integration test harness for the Tess iOS spaCy dependency stack",
    packages=["tess_ios_stack_smoke"],
    ext_modules=[
        Extension(
            "tess_ios_stack_smoke._simulator_marker",
            ["tess_ios_stack_smoke/_simulator_marker.c"],
        )
    ],
    install_requires=[
        "spacy==3.8.13",
        "thinc==8.3.13",
        "blis==1.3.3",
        "cymem==2.0.13",
        "murmurhash==1.0.15",
        "preshed==3.0.13",
        "srsly==2.5.3",
        "pydantic-core==2.46.4",
        "MarkupSafe==3.0.3",
        "regex==2025.11.3",
        "numpy==2.5.2.post1",
        "en-core-web-sm==3.8.0",
    ],
)
