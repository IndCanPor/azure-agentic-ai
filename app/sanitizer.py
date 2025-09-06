import ast

ALLOWED_TOPLEVEL_IMPORTS = {
    "json","time","sys","typing","dataclasses","logging",
    "azure","azure.identity","azure.mgmt","azure.storage",
}
# Hard blocks
BLOCKED_MODULES = {
    "os","subprocess","socket","requests","http","urllib","shutil","ftplib","paramiko",
    "pathlib","tempfile","pickle","multiprocessing"
}

def sanitize_or_raise(code: str):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise ValueError(f"Generated code is not valid Python: {e}")

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                _check_import(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            _check_import(module)

def _check_import(module: str):
    # Block specific modules outright
    top = module.split(".")[0]
    if top in BLOCKED_MODULES:
        raise ValueError(f"Blocked import: {module}")
    # Allow azure.* and selected stdlib only
    if module.startswith("azure.") or module in ALLOWED_TOPLEVEL_IMPORTS:
        return
    # allow bare 'azure'
    if module == "azure":
        return
    # allow 'json' 'time' etc already listed
    if module in ALLOWED_TOPLEVEL_IMPORTS:
        return
    # else reject
    raise ValueError(f"Import not allowed: {module}")
