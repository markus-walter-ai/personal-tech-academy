"""Deterministic knowledge graph, validation and static-site staging."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import os
import re
import shutil
import sys
import tomllib
from urllib.parse import quote

import networkx as nx
import yaml
from jsonschema import Draft202012Validator

# Folder names are levels/NN-<name>. LEARNING_DESIGN.md v3, section 7.
LEVELS = {1: "Understand", 2: "Trace", 3: "Decide", 4: "Build", 5: "Operate"}
LABELS = LEVELS
# After Trace the path branches: Decide (3) needs only Trace; Build (4) -> Operate (5) is optional.
LEVEL_PARENT = {1: None, 2: 1, 3: 2, 4: 2, 5: 4}
# An overview topic (level_model: overview) is an umbrella over technology subtopics:
# it has only Understand and Decide. Decide then builds on the subtopics' Level 2.
OVERVIEW_PARENT = {1: None, 3: 1}


def level_parents(data):
    return OVERVIEW_PARENT if data.get("level_model") == "overview" else LEVEL_PARENT
ASSETS = {"exercises.yml": "exercise", "interview-questions.yml": "question",
          "assessment.yml": "question"}


class KnowledgeError(ValueError):
    """Invalid source data; never publish an invalid graph."""


class UniqueLoader(yaml.SafeLoader):
    """Fail on duplicate mapping keys instead of silently losing data."""


def unique_mapping(loader, node):
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, (str, int, float, bool, type(None))):
            raise KnowledgeError("Unsupported YAML mapping key")
        if key in result:
            raise KnowledgeError(f"Duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node)
    return result


UniqueLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping
)


def read_yaml(path):
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)
    except (OSError, yaml.YAMLError, KnowledgeError) as exc:
        raise KnowledgeError(f"{path}: {exc}") from exc


def validate_record(validator, record, path):
    errors = sorted(validator.iter_errors(record), key=lambda e: str(e.json_path))
    if errors:
        raise KnowledgeError(f"{path}: " + "; ".join(
            f"{e.json_path}: {e.message}" for e in errors
        ))


def require_file(path):
    if not path.is_file() or path.is_symlink() or not path.stat().st_size:
        raise KnowledgeError(f"Missing or empty file: {path}")


@dataclass(frozen=True)
class Topic:
    data: dict
    directory: Path  # Relative to docs/

    @property
    def id(self):
        return self.data["id"]

    @property
    def title(self):
        return self.data["title"]

    @property
    def page(self):
        return self.directory / "index.md"

    @property
    def free_form(self):
        """A teaching topic without levels (CONTENT_RULES.md); its content is learning node 0."""
        return bool(self.data.get("reader_question")) and not self.data["available_levels"]

    def level_dir(self, level):
        return self.directory / "levels" / f"{level:02d}-{LEVELS[level].lower()}"


@dataclass
class Knowledge:
    topics: dict[str, Topic]
    graph: nx.MultiDiGraph
    hierarchy: nx.DiGraph
    learning: nx.DiGraph

    def sorted_ids(self, ids):
        return sorted(ids, key=lambda x: (self.topics[x].title.casefold(), x))

    def children(self, topic_id):
        return self.sorted_ids(self.hierarchy.successors(topic_id))

    def roots(self):
        return self.sorted_ids(n for n, degree in self.hierarchy.in_degree() if degree == 0)


def scan(docs, schemas):
    """Scan only docs/, validate records, then validate cross-record semantics."""
    require_file(docs / "index.md")
    if docs.is_symlink() or any(p.is_symlink() for p in docs.rglob("*")):
        raise KnowledgeError("Symlinks are not allowed in docs/")
    if (docs / "_academy").exists():
        raise KnowledgeError("docs/_academy is reserved for generated pages")
    validators = {}
    for kind in ("topic", "exercise", "question"):
        schema = json.loads((schemas / f"{kind}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validators[kind] = Draft202012Validator(schema)
    topics = {}
    records = {}
    questions = {}
    for path in sorted(docs.rglob("topic.yml")):
        data = read_yaml(path)
        validate_record(validators["topic"], data, path)
        topic = Topic(data, path.parent.relative_to(docs))
        if topic.directory == Path("."):
            raise KnowledgeError("docs/index.md is the synthetic root; no root topic.yml")
        if topic.id in topics:
            raise KnowledgeError(f"Duplicate topic ID: {topic.id}")
        require_file(docs / topic.page)
        levels = data["available_levels"]
        parents = level_parents(data)
        if len(set(levels)) != len(levels) or any(
                n not in parents or (parents[n] is not None and parents[n] not in levels) for n in levels):
            raise KnowledgeError(f"{topic.id}: available levels must be cumulative along the "
                                 "learning path (1 -> 2 -> 3, and 2 -> 4 -> 5; overview topics: 1 -> 3)")
        topics[topic.id] = topic
        level_root = docs / topic.directory / "levels"
        declared = {topic.level_dir(n).name for n in levels}
        actual = {p.name for p in level_root.iterdir() if p.is_dir()} if level_root.is_dir() else set()
        if actual != declared:
            raise KnowledgeError(f"{topic.id}: level directories mismatch: expected {sorted(declared)}, got {sorted(actual)}")
        for level in sorted(levels):
            folder = docs / topic.level_dir(level)
            require_file(folder / "index.md")
            for filename, kind in ASSETS.items():
                source = folder / filename
                if not source.exists():  # quiz, exercise and interview are optional
                    continue
                require_file(source)
                items = read_yaml(source)
                if not isinstance(items, list) or not items:
                    raise KnowledgeError(f"{source}: expected nonempty record list")
                for record in items:
                    validate_record(validators[kind], record, source)
                    rid = record["id"]
                    if rid in records:
                        raise KnowledgeError(f"Duplicate exercise/question ID: {rid}")
                    if (record["topic_id"], record["level"]) != (topic.id, level):
                        raise KnowledgeError(f"{source}: {rid} has incorrect topic or level")
                    if filename == "interview-questions.yml" and record["type"] != "interview":
                        raise KnowledgeError(f"{source}: expected interview question")
                    if kind == "question":
                        questions[rid] = record
                    solution = (folder / record["solution_path"]).resolve()
                    if not solution.is_relative_to((folder / "solutions").resolve()):
                        raise KnowledgeError(f"{source}: solution must stay in level/solutions")
                    require_file(solution)
                    records[rid] = record
    if not topics:
        raise KnowledgeError("No topic.yml found")
    for rid, record in questions.items():
        for target in record["follow_up_questions"]:
            if target not in questions:
                raise KnowledgeError(f"{rid}: missing follow-up question {target}")
    return build_graph(topics)


def build_graph(topics):
    """All typed edges are source -> target; learning edges are prerequisite -> dependent."""
    graph = nx.MultiDiGraph()
    hierarchy = nx.DiGraph()
    learning = nx.DiGraph()
    for tid, topic in sorted(topics.items()):
        graph.add_node(tid)
        hierarchy.add_node(tid)
        parents = level_parents(topic.data)
        if topic.free_form:
            learning.add_node((tid, 0))
        for level in LEVELS:
            learning.add_node((tid, level))
            if parents.get(level) is not None:
                learning.add_edge((tid, parents[level]), (tid, level))

    def edge(source, target, relation, **attrs):
        if target not in topics:
            raise KnowledgeError(f"{source}: missing {relation} target {target}")
        if source == target:
            raise KnowledgeError(f"{source}: self-reference ({relation})")
        for old in graph.get_edge_data(source, target, default={}).values():
            if old == dict(relation=relation, **attrs):
                raise KnowledgeError(f"{source}: duplicate {relation} edge to {target}")
        graph.add_edge(source, target, relation=relation, **attrs)

    for tid, topic in sorted(topics.items()):
        d = topic.data
        parent = d["parent"]
        if parent is not None:
            edge(tid, parent, "parent")
            hierarchy.add_edge(parent, tid)
        for prereq in d["prerequisites"]:
            target = prereq["topic_id"]
            minimum = prereq.get("min_level", 0)
            start = 0 if topic.free_form else prereq.get("for_level", 1)
            if target in topics and topics[target].free_form != (minimum == 0):
                raise KnowledgeError(f"{tid}: prerequisite {target}: omit min_level for a free-form "
                                     "topic and set it for a topic with levels")
            edge(tid, target, "prerequisite", min_level=minimum, for_level=start)
            learning.add_edge((target, minimum), (tid, start))
        for relation in d["relations"]:
            edge(tid, relation["topic_id"], relation["type"])
    for name, g in (("parent", hierarchy), ("learning prerequisite", learning)):
        if not nx.is_directed_acyclic_graph(g):
            raise KnowledgeError(f"Cyclic {name} graph: {nx.find_cycle(g)}")
    return Knowledge(topics, graph, hierarchy, learning)


def md(text):
    """Render metadata as text rather than markup."""
    return re.sub(r"([\\\[\]<>*_#])", r"\\\1", str(text).replace("\n", " "))


def link(source, target, title):
    relative = os.path.relpath(target, source.parent).replace(os.sep, "/")
    return f"[{md(title)}]({quote(relative, safe='/.-_')})"


def append_page(stage, page, lines):
    with (stage / page).open("a", encoding="utf-8") as handle:
        handle.write("\n\n---\n\n" + "\n".join(lines) + "\n")


def label_level(topic, level):
    return f"Level {level} – {LABELS[level]}"


def breadcrumb(k, topic, source):
    chain = [topic.id]
    while k.topics[chain[-1]].data["parent"] is not None:
        chain.append(k.topics[chain[-1]].data["parent"])
    return " / ".join([link(source, Path("index.md"), "Academy")] + [
        link(source, k.topics[tid].page, k.topics[tid].title) for tid in reversed(chain)
    ])


def level_links(topic, source):
    return [
        f"- {link(source, topic.level_dir(n) / 'index.md', label_level(topic, n))} (Content available)"
        for n in LEVELS if n in topic.data["available_levels"]
    ]


def prerequisites(k, topic, source, level=None):
    rows = []
    for p in sorted(topic.data["prerequisites"], key=lambda p: (p.get("for_level", 1), p["topic_id"], p.get("min_level", 0))):
        start, minimum = p.get("for_level", 1), p.get("min_level", 0)
        if level is not None and start > level:
            continue
        target = k.topics[p["topic_id"]]
        if target.free_form:
            rows.append(f"- {link(source, target.page, target.title)}")
            continue
        present = minimum in target.data["available_levels"]
        page = target.level_dir(minimum) / "index.md" if present else target.page
        status = "" if present else " (Target level is planned)"
        rows.append(f"- {link(source, page, target.title)} · at least Level {minimum} · from Level {start}{status}")
    return rows or ["- No prerequisites listed."]


KEY_IDEA = re.compile(r'^!!! tip "Key idea"\n\n((?:    [^\n]*\n?)+)', re.M)
DEFINITION = re.compile(r'^!!! note "Definition: ([^"\n]+)"\n\n((?:    [^\n]*\n|\n(?=    ))+)', re.M)


def block_text(body):
    return " ".join(line.strip() for line in body.splitlines() if line.strip())


def key_idea_summary(text):
    """Collect (section, key idea) pairs in page order."""
    pairs = []
    for match in KEY_IDEA.finditer(text):
        before = text[:match.start()]
        heading = re.findall(r"^## (.+)$", before, re.M)
        pairs.append((heading[-1].strip() if heading else "Page", block_text(match.group(1))))
    return pairs


def insert_summary(path):
    """Prepend a collapsible summary of the key ideas right after the page title."""
    text = path.read_text(encoding="utf-8")
    pairs = key_idea_summary(text)
    if len(pairs) < 2 or not text.startswith("# "):
        return
    title, rest = text.split("\n", 1)
    lines = ['??? abstract "Summary: the key ideas of this page"', ""]
    def label(section):
        section = re.sub(r"^Step \d+:\s*", "", section)
        return section if section.endswith("?") else section + "."
    lines += [f"    {n}. **{md(label(section))}** {idea}" for n, (section, idea) in enumerate(pairs, 1)]
    path.write_text(title + "\n\n" + "\n".join(lines) + "\n" + rest, encoding="utf-8")


def glossary(k, stage):
    """One generated page with every definition box, grouped by term."""
    page = Path("_academy/glossary.md")
    terms = {}
    for tid in k.sorted_ids(k.topics):
        topic = k.topics[tid]
        pages = [(p, topic.data["title"]) for p in content_pages(topic, stage)] + [
            (topic.level_dir(n) / "index.md", f"{topic.data['title']}, {label_level(topic, n)}")
            for n in sorted(topic.data["available_levels"])]
        for source, label in pages:
            text = (stage / source).read_text(encoding="utf-8")
            for term, body in DEFINITION.findall(text):
                terms.setdefault(term.strip(), []).append((block_text(body), source, label))
    lines = ["# Glossary", "",
             "Every term defined in a lesson, with its plain-language definition and where it is taught.", ""]
    for term in sorted(terms, key=str.lower):
        lines += [f"## {md(term)}", ""]
        for definition, source, label in terms[term]:
            lines += [f"{definition}", "", f"*Taught in:* {link(page, source, label)}", ""]
    return lines


QUESTION_BLOCK = re.compile(r'^\?\?\? question "([^"\n]+)"\n((?:\n|    [^\n]*\n)+)', re.M)


def content_pages(topic, stage):
    """The topic page, plus the extra Markdown pages of a free-form topic."""
    extra = []
    if topic.free_form:
        extra = sorted(p.relative_to(stage) for p in (stage / topic.directory).glob("*.md")
                       if p.name not in ("index.md", "questions.md", "review.md"))
    return [topic.page, *extra]


def page_title(path):
    match = re.search(r"^# (.+)$", path.read_text(encoding="utf-8"), re.M)
    return match.group(1).strip() if match else path.stem


def has_question_page(topic, stage):
    return bool(topic.data["available_levels"]) or (topic.free_form and any(
        QUESTION_BLOCK.search((stage / p).read_text(encoding="utf-8")) for p in content_pages(topic, stage)))


def question_page(topic):
    return topic.directory / "questions.md"


def question_bank(k, topic, stage):
    """One generated page per topic with every check question, quiz, interview and exercise."""
    page = question_page(topic)
    lines = [f"# {md(topic.data['title'])}: all questions", "",
             "Every check question and practice task of this topic in one place. "
             "Answer first, then open the answer.", "",
             link(page, topic.page, "Back to the topic overview"), ""]
    for source in content_pages(topic, stage) if topic.free_form else []:
        for title, body in QUESTION_BLOCK.findall((stage / source).read_text(encoding="utf-8")):
            lines += [f'??? question "{title}"', "", body.strip("\n"), ""]
    for level in sorted(topic.data["available_levels"]):
        folder = topic.level_dir(level)
        lines += [f"## {link(page, folder / 'index.md', label_level(topic, level))}", ""]
        text = (stage / folder / "index.md").read_text(encoding="utf-8")
        blocks = QUESTION_BLOCK.findall(text)
        if blocks:
            lines += ["### Check questions from the lesson", ""]
            for title, body in blocks:
                lines += [f'??? question "{title}"', "", body.strip("\n"), ""]
        recorded = []
        for filename in ("assessment.yml", "interview-questions.yml"):
            if (stage / folder / filename).exists():
                recorded += read_yaml(stage / folder / filename)
        if recorded:
            lines += ["### Quiz and interview", ""]
            for record in recorded:
                question = str(record["question"]).replace('"', "'")
                solution = link(page, folder / record["solution_path"], "Full answer")
                lines += [f'??? question "{question}"', "", "    An answer should cover:", ""]
                lines += [f"    - {md(c['concept'])}" for c in record["expected_concepts"]]
                lines += ["", f"    {solution}", ""]
        exercises = stage / folder / "exercises.yml"
        for record in read_yaml(exercises) if exercises.exists() else []:
            lines += [f"### Exercise: {md(record['title'])} ({record['minutes']} min)", "",
                      md(record["objective"]).rstrip(".") + ".", ""]
            lines += [f"{n}. {md(step)}" for n, step in enumerate(record["instructions"], 1)]
            lines += ["", '??? question "Success criteria"', ""]
            lines += [f"    - {md(c)}" for c in record["success_criteria"]]
            lines += ["", "    " + link(page, folder / record["solution_path"], "Full solution"), ""]
    return lines


def topic_overview(k, topic, stage):
    page = topic.page
    lines = ["## Navigation and related knowledge", "", breadcrumb(k, topic, page), ""]
    if topic.data["available_levels"]:
        lines += ["### Learning levels", "", *level_links(topic, page), ""]
    if has_question_page(topic, stage):
        lines += [f"- {link(page, question_page(topic), 'All questions of this topic')}", ""]
    lines += ["### Prerequisites", "", *prerequisites(k, topic, page),
             "", "### Subtopics", ""]
    lines += [f"- {link(page, k.topics[x].page, k.topics[x].title)}"
              for x in k.children(topic.id)] or ["- No subtopics listed."]
    lines += ["", "### Related topics", ""]
    related = sorted((t, d["relation"]) for _, t, d in k.graph.out_edges(topic.id, data=True)
                     if d["relation"] not in {"parent", "prerequisite"})
    lines += [f"- {link(page, k.topics[t].page, k.topics[t].title)} · {r}"
              for t, r in related] or ["- No related links listed."]
    lines += ["", "### Backlinks", ""]
    incoming = sorted((s, d["relation"]) for s, _, d in k.graph.in_edges(topic.id, data=True)
                      if d["relation"] != "parent")
    lines += [f"- {link(page, k.topics[s].page, k.topics[s].title)} · {r}"
              for s, r in incoming] or ["- No incoming links."]
    lines += ["", link(page, Path("_academy/dependencies.md"), "Dependency Explorer")]
    return lines


def level_overview(k, topic, level):
    page = topic.level_dir(level) / "index.md"
    lines = ["## Learning navigation", "", breadcrumb(k, topic, page), "",
             *level_links(topic, page), "",
             f"- {link(page, question_page(topic), 'All questions of this topic')}", "",
             "### Learning prerequisites", "",
             *prerequisites(k, topic, page, level)]
    parents = level_parents(topic.data)
    parent = parents[level]
    if parent is not None:
        lines += ["", link(page, topic.level_dir(parent) / "index.md", "Previous level")]
    for child in sorted(n for n, p in parents.items() if p == level):
        if child in topic.data["available_levels"]:
            lines += ["", link(page, topic.level_dir(child) / "index.md",
                               f"Next: {label_level(topic, child)}")]
    return lines


def tree_lines(k, source, tid, depth=0):
    topic = k.topics[tid]
    yield "    " * depth + f"- {link(source, topic.page, topic.title)}"
    for child in k.children(tid):
        yield from tree_lines(k, source, child, depth + 1)


def build_navigation(k, stage):
    """Explicit semantic sidebar; physical location is not the hierarchy."""
    included = {Path("index.md"), Path("_academy/dependencies.md")}

    def section(tid):
        topic = k.topics[tid]
        included.add(topic.page)
        items = [topic.page.as_posix()]
        for level in sorted(topic.data["available_levels"]):
            page = topic.level_dir(level) / "index.md"
            included.add(page)
            items.append({label_level(topic, level): page.as_posix()})
        for page in content_pages(topic, stage)[1:]:
            included.add(page)
            items.append({page_title(stage / page): page.as_posix()})
        if has_question_page(topic, stage):
            included.add(question_page(topic))
            items.append({"All questions": question_page(topic).as_posix()})
        items.extend(section(child) for child in k.children(tid))
        return {topic.title: items}

    included.add(Path("_academy/glossary.md"))
    nav = [{"Home": "index.md"}, *(section(tid) for tid in k.roots()),
           {"Glossary": "_academy/glossary.md"},
           {"Dependency Explorer": "_academy/dependencies.md"}]
    other = sorted(p.relative_to(stage) for p in stage.rglob("*.md")
                   if p.relative_to(stage) not in included
                   and "solutions" not in p.relative_to(stage).parts)
    if other:
        nav.append({"More content": [p.as_posix() for p in other]})
    return nav


def toml_value(value):
    """Encode the simple nav structure as TOML inline arrays and tables."""
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(x) for x in value) + "]"
    if isinstance(value, dict):
        return "{ " + ", ".join(toml_value(k) + " = " + toml_value(v)
                                 for k, v in value.items()) + " }"
    raise TypeError(type(value))


def generate(root, k):
    """Create disposable staged docs and config; never modify docs/ or base TOML."""
    docs = root / "docs"
    build = root / "build"
    stage = build / "knowledge-docs"
    config_path = root / "zensical.generated.toml"
    if build.is_symlink() or stage.is_symlink() or config_path.is_symlink():
        raise KnowledgeError("Generated output paths must not be symlinks")
    base = (root / "zensical.toml").read_text(encoding="utf-8")
    project = tomllib.loads(base)["project"]
    if project.get("docs_dir") != "docs" or "nav" in project:
        raise KnowledgeError("Base config must use docs_dir=docs and omit explicit nav")
    if stage.exists():
        shutil.rmtree(stage)
    shutil.copytree(docs, stage)
    generated = stage / "_academy"
    generated.mkdir()
    for tid in k.sorted_ids(k.topics):
        topic = k.topics[tid]
        questions = has_question_page(topic, stage)
        if questions and (stage / question_page(topic)).exists():
            raise KnowledgeError(f"{topic.id}: questions.md is generated; remove the source file")
        if questions:
            bank = "\n".join(question_bank(k, topic, stage)) + "\n"
        for page in content_pages(topic, stage) if topic.free_form else []:
            insert_summary(stage / page)
        append_page(stage, topic.page, topic_overview(k, topic, stage))
        for level in sorted(topic.data["available_levels"]):
            insert_summary(stage / topic.level_dir(level) / "index.md")
            append_page(stage, topic.level_dir(level) / "index.md", level_overview(k, topic, level))
        if questions:
            (stage / question_page(topic)).write_text(bank, encoding="utf-8")
    home = Path("index.md")
    lines = ["## Topic map", ""]
    for tid in k.roots():
        lines.extend(tree_lines(k, home, tid))
    lines += ["", link(home, Path("_academy/dependencies.md"), "Dependency Explorer")]
    append_page(stage, home, lines)

    page = Path("_academy/dependencies.md")
    lines = ["# Dependency Explorer", "",
             "Topic relationships and learning prerequisites from the metadata. "
             "Prerequisites that have no content yet are marked. This does not show personal progress.", ""]
    for tid in k.sorted_ids(k.topics):
        topic = k.topics[tid]
        lines += [f"## {link(page, topic.page, topic.title)}", "",
                  *prerequisites(k, topic, page), ""]
    lines += ["## Possible learning order", "",
              "Available levels in dependency order, without personal priorities. "
              "A level with missing prerequisites is not ready to study.", ""]
    for tid, level in nx.lexicographical_topological_sort(k.learning):
        topic = k.topics[tid]
        if level == 0:
            lines.append(f"- {link(page, topic.page, topic.title)}")
            continue
        if level not in topic.data["available_levels"]:
            continue
        missing = [(t, n) for t, n in nx.ancestors(k.learning, (tid, level))
                   if n and n not in k.topics[t].data["available_levels"]]
        status = " – missing content: " + ", ".join(
            f"{md(k.topics[t].title)} L{n}" for t, n in sorted(missing)) if missing else ""
        lines.append(f"- {link(page, topic.level_dir(level) / 'index.md', topic.title + ' L' + str(level))}{status}")
    (stage / page).write_text("\n".join(lines) + "\n", encoding="utf-8")
    (stage / "_academy/glossary.md").write_text("\n".join(glossary(k, stage)) + "\n", encoding="utf-8")
    payload = {
        "version": 1,
        "nodes": [{"id": t.id, "title": t.title, "path": t.page.as_posix(),
                   "available_levels": sorted(t.data["available_levels"])}
                  for t in (k.topics[x] for x in sorted(k.topics))],
        "edges": sorted([dict(source=s, target=t, **d)
                         for s, t, d in k.graph.edges(data=True)],
                        key=lambda e: json.dumps(e, sort_keys=True)),
        "learning_edges": [{"prerequisite": list(s), "dependent": list(t)}
                           for s, t in sorted(k.learning.edges())],
    }
    (generated / "graph.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    config = re.sub(r'(?m)^docs_dir\s*=\s*"docs"\s*$', 'docs_dir = "build/knowledge-docs"', base, count=1)
    config = config.replace("[project]\n", "[project]\nnav = " + toml_value(build_navigation(k, stage)) + "\n", 1)
    parsed = tomllib.loads(config)["project"]
    if parsed.get("docs_dir") != "build/knowledge-docs" or not parsed.get("nav"):
        raise KnowledgeError("Failed to generate Zensical config")
    config_path.write_text(config, encoding="utf-8")
    return stage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        knowledge = scan(root / "docs", root / "schemas")
        if not args.validate_only:
            generate(root, knowledge)
    except (KnowledgeError, OSError, ValueError) as exc:
        print(f"Knowledge engine failed: {exc}", file=sys.stderr)
        return 1
    print(f"Validated {len(knowledge.topics)} topics, {knowledge.graph.number_of_edges()} typed edges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
