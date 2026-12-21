#!/usr/bin/env python3
"""Check explanation data and write it into the project-explanation page.

Used by /explain-project. Reads the data JSON, checks that every cross-reference
resolves (classes, models, participants, operations, schema references, Javadoc
paths), and only when nothing is wrong writes the page and, when the data has an
OpenAPI document, a separate <page>_openapi.json beside it.

Usage: python3 fill-explanation.py <template.html> <data.json> <output.html>
Exit codes: 0 written, 1 problems found (nothing written), 2 bad usage or input.
"""
import json
import os
import sys

PLACEHOLDER = '{"placeholder": true}'
CLASS_KINDS = {"class", "interface", "abstract", "enum", "record", "annotation"}
RELATION_TYPES = {"extends", "implements", "composition", "aggregation", "association", "dependency"}
MODEL_RELATIONS = {"has-one", "has-many", "references", "contains", "extends"}
STEP_KINDS = {"call", "return", "async", "self", "note", "frame", "else", "frameEnd"}
FRAME_TYPES = {"alt", "opt", "loop", "par", "critical", "break"}
HTTP_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def unique_ids(items, what, problems):
    """Index items by id, reporting missing or repeated ids."""
    index = {}
    for position, item in enumerate(items):
        item_id = item.get("id")
        if not item_id:
            problems.append(f"{what} #{position + 1} has no id")
        elif item_id in index:
            problems.append(f"{what} id '{item_id}' is used twice")
        else:
            index[item_id] = item
    return index


def check_classes(data, problems):
    section = data.get("classes") or {}
    classes = unique_ids(section.get("items") or [], "class", problems)
    for class_id, item in classes.items():
        if not item.get("name") or not item.get("package"):
            problems.append(f"class '{class_id}' needs a name and a package")
        if item.get("kind", "class") not in CLASS_KINDS:
            problems.append(f"class '{class_id}' has unknown kind '{item.get('kind')}'")
    for relation in section.get("relations") or []:
        for end in ("from", "to"):
            if relation.get(end) not in classes:
                problems.append(f"class relation {relation.get('from')} -> {relation.get('to')}: '{relation.get(end)}' is not a class in the data")
        if relation.get("type", "association") not in RELATION_TYPES:
            problems.append(f"class relation {relation.get('from')} -> {relation.get('to')} has unknown type '{relation.get('type')}'")
    return classes


def check_models(data, classes, problems):
    models = unique_ids((data.get("models") or {}).get("items") or [], "model", problems)
    for model_id, model in models.items():
        if model.get("classId") and model["classId"] not in classes:
            problems.append(f"model '{model_id}': classId '{model['classId']}' is not a class in the data")
        for user in model.get("usedBy") or []:
            if user not in classes:
                problems.append(f"model '{model_id}': usedBy '{user}' is not a class in the data")
        for field in model.get("fields") or []:
            if field.get("ref") and field["ref"] not in models and field["ref"] not in classes:
                problems.append(f"model '{model_id}' field '{field.get('name')}': ref '{field['ref']}' is neither a model nor a class")
        for relation in model.get("relations") or []:
            if relation.get("to") not in models:
                problems.append(f"model '{model_id}': relation to '{relation.get('to')}' is not a model in the data")
            if relation.get("type") not in MODEL_RELATIONS:
                problems.append(f"model '{model_id}': relation type '{relation.get('type')}' is not one of {sorted(MODEL_RELATIONS)}")
    return models


def check_flows(flows, what, classes, problems):
    index = unique_ids(flows, what, problems)
    for flow_id, flow in index.items():
        parts = unique_ids(flow.get("participants") or [], f"{what} '{flow_id}' participant", problems)
        for part in parts.values():
            if part.get("classId") and part["classId"] not in classes:
                problems.append(f"{what} '{flow_id}': participant '{part['id']}' has classId '{part['classId']}' that is not a class in the data")
        depth = 0
        for number, step in enumerate(flow.get("steps") or [], start=1):
            kind = step.get("kind", "call")
            where = f"{what} '{flow_id}' step {number}"
            if kind not in STEP_KINDS:
                problems.append(f"{where}: unknown kind '{kind}'")
                continue
            if kind == "frame":
                depth += 1
                if step.get("type", "opt") not in FRAME_TYPES:
                    problems.append(f"{where}: frame type '{step.get('type')}' is not one of {sorted(FRAME_TYPES)}")
                continue
            if kind == "else":
                if depth == 0:
                    problems.append(f"{where}: 'else' outside a frame")
                continue
            if kind == "frameEnd":
                depth -= 1
                if depth < 0:
                    problems.append(f"{where}: 'frameEnd' without a frame")
                    depth = 0
                continue
            if step.get("from") not in parts:
                problems.append(f"{where}: from '{step.get('from')}' is not a participant")
            if step.get("to") and step["to"] not in parts:
                problems.append(f"{where}: to '{step.get('to')}' is not a participant")
            if step.get("classId") and step["classId"] not in classes:
                problems.append(f"{where}: classId '{step['classId']}' is not a class in the data")
        if depth:
            problems.append(f"{what} '{flow_id}': {depth} frame(s) never closed with 'frameEnd'")
    return index


def walk_refs(node, found):
    """Collect every $ref string in an OpenAPI document."""
    if isinstance(node, dict):
        if isinstance(node.get("$ref"), str):
            found.append(node["$ref"])
        for value in node.values():
            walk_refs(value, found)
    elif isinstance(node, list):
        for value in node:
            walk_refs(value, found)


def resolve(document, ref):
    if not ref.startswith("#/"):
        return None
    node = document
    for key in ref[2:].split("/"):
        key = key.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or key not in node:
            return None
        node = node[key]
    return node


def check_openapi(data, classes, problems):
    document = data.get("openapi")
    if not document:
        return set()
    if not str(document.get("openapi", "")).startswith("3."):
        problems.append("openapi: the 'openapi' field must be a 3.x version, such as '3.0.3'")
    if not (document.get("info") or {}).get("title") or not (document.get("info") or {}).get("version"):
        problems.append("openapi: info.title and info.version are required")
    operations = set()
    for path, item in (document.get("paths") or {}).items():
        if not path.startswith("/"):
            problems.append(f"openapi: path '{path}' must start with '/'")
        for method, operation in (item or {}).items():
            if method not in HTTP_METHODS:
                continue
            op_id = operation.get("operationId")
            if not op_id:
                problems.append(f"openapi: {method.upper()} {path} has no operationId")
            elif op_id in operations:
                problems.append(f"openapi: operationId '{op_id}' is used twice")
            else:
                operations.add(op_id)
            if not operation.get("responses"):
                problems.append(f"openapi: {method.upper()} {path} has no responses")
            handler = operation.get("x-handler")
            if handler and handler not in classes:
                problems.append(f"openapi: {method.upper()} {path} x-handler '{handler}' is not a class in the data")
    refs = []
    walk_refs(document, refs)
    for ref in sorted(set(refs)):
        if resolve(document, ref) is None:
            problems.append(f"openapi: $ref '{ref}' does not resolve")
    return operations


def check_rest(data, classes, operations, out_dir, problems):
    for flow in data.get("apiFlows") or []:
        endpoint = flow.get("endpoint") or {}
        op_id = endpoint.get("operationId")
        if op_id and op_id not in operations:
            problems.append(f"API flow '{flow.get('id')}': operationId '{op_id}' is not in the OpenAPI document")
    for entry in data.get("entryPoints") or []:
        if entry.get("classId") and entry["classId"] not in classes:
            problems.append(f"entry point '{entry.get('name')}': classId '{entry['classId']}' is not a class in the data")
    for block in (data.get("architecture") or {}).get("blocks") or []:
        if block.get("type") == "diagram" and not (block.get("mermaid") or "").strip():
            problems.append(f"architecture diagram '{block.get('title')}' has no Mermaid source")
        if block.get("type") == "classes":
            for class_id in block.get("items") or []:
                if class_id not in classes:
                    problems.append(f"architecture block '{block.get('title')}': '{class_id}' is not a class in the data")
    for module in (data.get("javadoc") or {}).get("modules") or []:
        path = module.get("path") or ""
        if not os.path.isfile(os.path.join(out_dir, path)):
            problems.append(f"javadoc module '{module.get('name')}': '{path}' does not exist next to the page")


def main(argv):
    if len(argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    template_path, data_path, out_path = argv[1:]
    try:
        with open(data_path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as error:
        print(f"error: cannot read {data_path}: {error}", file=sys.stderr)
        return 2
    try:
        with open(template_path, encoding="utf-8") as handle:
            template = handle.read()
    except OSError as error:
        print(f"error: cannot read the template: {error}", file=sys.stderr)
        return 2
    if template.count(PLACEHOLDER) != 1:
        print(f"error: the template must contain the line {PLACEHOLDER} exactly once", file=sys.stderr)
        return 2
    if os.path.exists(out_path):
        print(f"error: {out_path} already exists; every run writes a new page", file=sys.stderr)
        return 2

    problems = []
    classes = check_classes(data, problems)
    check_models(data, classes, problems)
    check_flows(data.get("sequences") or [], "sequence", classes, problems)
    check_flows(data.get("apiFlows") or [], "API flow", classes, problems)
    operations = check_openapi(data, classes, problems)
    check_rest(data, classes, operations, os.path.dirname(os.path.abspath(out_path)), problems)
    if problems:
        print(f"{len(problems)} problem(s) found; nothing was written. Fix the data and run again:", file=sys.stderr)
        for problem in problems:
            print(f"- {problem}", file=sys.stderr)
        return 1

    line = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(template.replace(PLACEHOLDER, line))
    written = [out_path]
    if data.get("openapi"):
        spec_path = os.path.splitext(out_path)[0] + "_openapi.json"
        with open(spec_path, "w", encoding="utf-8") as handle:
            json.dump(data["openapi"], handle, ensure_ascii=False, indent=2)
        written.append(spec_path)
    counts = {
        "classes": len(classes),
        "relations": len((data.get("classes") or {}).get("relations") or []),
        "models": len((data.get("models") or {}).get("items") or []),
        "sequences": len(data.get("sequences") or []),
        "API flows": len(data.get("apiFlows") or []),
        "operations": len(operations),
    }
    print("written: " + ", ".join(written))
    print("contents: " + ", ".join(f"{value} {name}" for name, value in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
