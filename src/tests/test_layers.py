import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]

PACKAGES = {
    "web": ["model", "module", "route", "mapper"],
    "domain": ["model", "service"],
    "datasource": ["model", "repository", "mapper", "storage", "service"],
    "di": [],
}

FORBIDDEN_IMPORTS = {
    "domain": {"web", "datasource", "di", "flask"},
    "datasource": {"web", "di"},
    "web": {"datasource", "di"},
}


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


def test_layers_and_packages_exist():
    for layer, packages in PACKAGES.items():
        assert (SRC / layer / "__init__.py").is_file()
        for package in packages:
            assert (SRC / layer / package / "__init__.py").is_file(), package


def test_models_interface_and_implementation_are_in_separate_files():
    files = [
        "domain/model/game.py",
        "domain/service/game_service.py",
        "datasource/service/game_service_impl.py",
        "datasource/model/game.py",
    ]
    assert len({(SRC / file).resolve() for file in files}) == len(files)
    assert all((SRC / file).is_file() for file in files)


def test_layers_do_not_import_forbidden_layers():
    for layer, forbidden in FORBIDDEN_IMPORTS.items():
        for path in (SRC / layer).rglob("*.py"):
            assert not _imports(path) & forbidden, (
                f"{path} импортирует {_imports(path) & forbidden}"
            )
