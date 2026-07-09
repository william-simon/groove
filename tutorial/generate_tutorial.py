#!/usr/bin/env python3
"""Generate the browser tutorial grammars and Markdown lessons."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
SECTIONS = ROOT / "sections"


@dataclass(frozen=True)
class Graph:
    role: str
    graph_id: str
    labels: list[list[str]]
    edges: list[tuple[int, int, str]] = field(default_factory=list)


@dataclass(frozen=True)
class Rule:
    name: str
    labels: list[list[str]]
    edges: list[tuple[int, int, str]] = field(default_factory=list)
    priority: int | None = None


@dataclass(frozen=True)
class Lesson:
    slug: str
    title: str
    summary: str
    body: str
    rules: list[Rule]
    graph: Graph
    type_graph: Graph | None = None
    control: str | None = None
    properties: dict[str, str] = field(default_factory=dict)


def main() -> int:
    for lesson in lessons():
        write_lesson(lesson)
    return 0


def lessons() -> list[Lesson]:
    base_graph = Graph(
        "graph",
        "start",
        [
            ["type:Robot", "flag:free"],
            ["type:Location", "flag:depot"],
            ["type:Location", "flag:shelf"],
            ["type:Package", "flag:waiting"],
        ],
        [(0, 1, "at"), (3, 2, "at"), (1, 2, "route"), (2, 1, "route")],
    )
    move = Rule("move", [["type:Robot"], ["type:Location"], ["type:Location"]], [
        (0, 1, "del:at"),
        (0, 2, "new:at"),
        (1, 2, "route"),
    ])
    pickup = Rule("pickup", [["type:Robot", "flag:free"], ["type:Package", "flag:waiting"], ["type:Location"]], [
        (0, 2, "at"),
        (1, 2, "at"),
        (0, 0, "del:flag:free"),
        (0, 0, "new:flag:loaded"),
        (1, 1, "del:flag:waiting"),
        (0, 1, "new:carries"),
    ])
    drop = Rule("dropoff", [["type:Robot", "flag:loaded"], ["type:Package"], ["type:Location", "flag:depot"]], [
        (0, 2, "at"),
        (0, 1, "del:carries"),
        (0, 0, "del:flag:loaded"),
        (0, 0, "new:flag:free"),
        (1, 1, "new:flag:delivered"),
    ])
    reject_loaded = Rule("pickup-blocked-when-loaded", [["type:Robot", "flag:loaded"], ["type:Package", "flag:waiting"]], [
        (0, 1, "not:carries"),
    ])
    remove_delivered = Rule("archive-delivered", [["type:Package", "flag:delivered"]], [(0, 0, "del:")])
    charge = Rule("charge", [["type:Robot", "flag:lowBattery"], ["type:Location", "flag:charger"]], [
        (0, 1, "at"),
        (0, 0, "del:flag:lowBattery"),
        (0, 0, "new:flag:charged"),
    ], priority=5)
    mark_busy = Rule("mark-busy", [["type:Robot"], ["type:Package"]], [(0, 1, "carries"), (0, 0, "new:flag:busy")])
    condition_two_packages = Rule("has-two-waiting-packages", [["type:Package", "flag:waiting"], ["type:Package", "flag:waiting"]], [(0, 1, "!=")])
    parameter_rule = Rule("select-delivery", [["type:Robot", "par:0"], ["type:Package", "par:1", "flag:waiting"]], [(0, 1, "new:selected")])
    wildcard_rule = Rule("follow-any-link", [["type:Robot"], ["type:Location"], ["type:Location"]], [
        (0, 1, "del:at"),
        (0, 2, "new:at"),
        (1, 2, "{route|shortcut}"),
    ])
    count_rule = Rule("all-packages-at-depot", [["forall:"], ["type:Package"], ["type:Location", "flag:depot"]], [
        (1, 0, "at"),
        (1, 2, "at"),
    ])
    safety_rule = Rule("unsafe-two-robots-carry-package", [["type:Robot"], ["type:Robot"], ["type:Package"]], [
        (0, 2, "carries"),
        (1, 2, "carries"),
        (0, 1, "!="),
    ])
    type_graph = Graph(
        "type",
        "type",
        [
            ["type:Robot", "flag:free", "flag:loaded", "flag:lowBattery", "flag:charged", "flag:busy"],
            ["type:Location", "flag:depot", "flag:shelf", "flag:charger"],
            ["type:Package", "flag:waiting", "flag:delivered"],
        ],
        [(0, 1, "out=1:at"), (2, 1, "out=1:at"), (0, 2, "carries"), (1, 1, "route")],
    )
    graph_with_charger = Graph(
        "graph",
        "start",
        base_graph.labels + [["type:Location", "flag:charger"], ["type:Robot", "flag:lowBattery"]],
        base_graph.edges + [(4, 1, "route"), (1, 4, "route"), (5, 4, "at")],
    )
    graph_two_packages = Graph(
        "graph",
        "start",
        base_graph.labels + [["type:Package", "flag:waiting"]],
        base_graph.edges + [(4, 2, "at")],
    )
    all_rules = [move, pickup, drop]
    return [
        lesson("01-opening", "Welcome: Opening a Grammar", "Load the first tutorial grammar and identify the main Simulator panes.", base_graph, [], "Open the grammar and inspect the start graph. The tutorial uses one small warehouse domain throughout: robots, locations, packages, routes, and delivery status flags."),
        lesson("02-host-graphs", "Host Graphs: Nodes, Edges, Types, Flags", "Read a graph as a set of labelled nodes and directed labelled edges.", base_graph, [], "Inspect the `start` graph. Node labels beginning with `type:` classify nodes; labels beginning with `flag:` mark state. Edges such as `at` and `route` connect nodes."),
        lesson("03-first-rule", "First Rule: Creating Structure", "Use `new:` labels to create a package request.", base_graph, [Rule("new-request", [["type:Location", "flag:shelf"], ["type:Package", "new:", "new:flag:waiting"]], [(1, 0, "new:at")])], "Select the rule and compare its reader context with its green creator elements. Apply it once and watch the host graph gain a new waiting package."),
        lesson("04-rewriting", "Rewriting Graphs: Moving a Robot", "Move a robot by deleting one `at` edge and creating another.", base_graph, [move], "The rule preserves the robot and both locations, deletes the old position edge, and creates the new one. Try different matches when more than one route is available."),
        lesson("05-nondeterminism", "Multiple Matches and Nondeterminism", "See how several possible matches create branching behavior.", graph_two_packages, all_rules, "Run single steps from the start state. The same pickup and move rules may be applicable in different places, so exploration branches."),
        lesson("06-negative-conditions", "Negative Application Conditions", "Use `not:` to block rules in unwanted contexts.", graph_two_packages, [move, pickup, reject_loaded], "The `pickup-blocked-when-loaded` rule is a small inspectable NAC example. Negative elements describe graph structure that must be absent for a match."),
        lesson("07-deletion-safety", "Dangling Edges and Deletion Safety", "Delete delivered packages and observe why incident edges matter.", base_graph, [pickup, drop, remove_delivered], "Apply pickup and dropoff before trying `archive-delivered`. The lesson highlights that deleting nodes with remaining incident edges is guarded by GROOVE's dangling-edge checks."),
        lesson("08-type-graphs", "Type Graphs and Multiplicities", "Add a type graph to constrain allowed nodes and edges.", base_graph, all_rules, "The active type graph documents allowed `at`, `route`, and `carries` edges. Open the Type tab and compare it with the host graph.", type_graph=type_graph, properties={"typeGraph": "type"}),
        lesson("09-state-space", "State Space Exploration", "Generate a small labelled transition system from the grammar.", graph_two_packages, all_rules, "Use Explore to build the state space. States are graphs; transitions are rule applications. Try BFS and DFS and compare the order in which states appear.", properties={"explorationStrategy": "bfs final 0"}),
        lesson("10-invariants", "Forbidden Patterns and Invariants", "Represent bad shapes as condition-style rules.", graph_two_packages, [pickup, drop, condition_two_packages], "The condition rule is non-modifying: it describes a graph shape rather than changing it. Use it as a stepping stone toward invariants and forbidden patterns."),
        lesson("11-priorities", "Rule Priorities", "Give charging precedence over ordinary movement.", graph_with_charger, [move, charge], "The `charge` rule has a higher priority metadata value. When it is applicable, lower-priority transformer rules are postponed."),
        lesson("12-control", "Control Programs: Sequencing Rules", "Constrain the order of otherwise applicable rules.", graph_two_packages, all_rules, "The control program sequences pickup, movement, and dropoff. Open the Control tab and compare controlled exploration with unconstrained stepping.", control="pickup; move*; dropoff;", properties={"controlProgram": "delivery"}),
        lesson("13-recipes", "Recipes: Atomic Workflows", "Group several rule steps into one logical transition.", graph_two_packages, all_rules, "A recipe hides internal steps behind one delivery transition. Toggle recipe-step display in the Simulator to compare detailed and summarized LTS views.", control="recipe deliver() { pickup; move*; dropoff; }\ndeliver();", properties={"controlProgram": "delivery"}),
        lesson("14-attributes", "Attributes and Expressions", "Introduce integer data nodes, tests, and updates.", graph_with_charger, [Rule("use-battery", [["type:Robot"], ["int:1"], ["int:0"]], [(0, 1, "del:battery"), (0, 2, "new:battery")])], "The grammar uses simple integer data nodes for battery values. Inspect how data values are represented as labelled nodes and attached with ordinary edges."),
        lesson("15-parameters", "Rule Parameters and Variables", "Expose selected graph elements as rule parameters.", graph_two_packages, [parameter_rule], "Parameter labels such as `par:0` and `par:1` make transition labels more informative and prepare rules for use from control programs."),
        lesson("16-wildcards-regexp", "Wildcards and Regular Expressions", "Use a regular-expression edge label to match alternate paths.", graph_with_charger, [wildcard_rule], "The movement rule accepts either `route` or `shortcut`. Regular-expression labels compactly describe families of graph edges or paths."),
        lesson("17-quantifiers-counting", "Quantifiers and Counting", "Inspect a minimal universal/counting-style condition.", graph_two_packages, [count_rule], "The rule introduces a universal level. Use it as an inspectable starting point for conditions like all packages are delivered or no location exceeds capacity."),
        lesson("18-model-checking-safety", "Model Checking a Safety Property", "Prepare a safety condition over the explored state space.", graph_two_packages, all_rules + [safety_rule], "The safety rule describes an unsafe shape: two robots carrying the same package. Explore first, then use it as a property candidate."),
        lesson("19-model-checking-progress", "Model Checking a Progress Property", "Connect exploration results to eventual delivery goals.", graph_two_packages, all_rules + [count_rule], "This lesson frames progress as reachability of a delivered configuration. Explore the state space and inspect whether delivery states are reachable from every branch."),
        lesson("20-capstone", "Capstone: Extend the Warehouse", "A compact model to modify and re-explore.", graph_with_charger, all_rules + [charge, parameter_rule, wildcard_rule], "Add a second robot, another package, or a shortcut edge. Re-run exploration and compare how the state space changes."),
    ]


def lesson(slug: str, title: str, summary: str, graph: Graph, rules: list[Rule], body: str, **kwargs) -> Lesson:
    intro = f"# {title}\n\n{summary}\n\n## Try This\n\n{body}\n\n## What To Notice\n\nKeep the graph small, step one rule at a time, then run a bounded exploration when the section asks for it.\n"
    return Lesson(slug, title, summary, intro, rules, graph, **kwargs)


def write_lesson(lesson: Lesson) -> None:
    section_dir = SECTIONS / lesson.slug
    grammar_dir = section_dir / f"{lesson.slug}.gps"
    grammar_dir.mkdir(parents=True, exist_ok=True)
    (section_dir / "SECTION.md").write_text(lesson.body, encoding="utf-8")
    (grammar_dir / "start.gst").write_text(gxl(lesson.graph), encoding="utf-8")
    if lesson.type_graph:
        (grammar_dir / "type.gty").write_text(gxl(lesson.type_graph), encoding="utf-8")
    if lesson.control:
        (grammar_dir / "delivery.gcp").write_text(lesson.control + "\n", encoding="utf-8")
    for rule in lesson.rules:
        (grammar_dir / f"{rule.name}.gpr").write_text(gxl(Graph("rule", rule.name, rule.labels, rule.edges), rule.priority), encoding="utf-8")
    props = {"grammarVersion": "3.11", "grooveVersion": "7.5.3", "startGraph": "start"}
    props.update(lesson.properties)
    (grammar_dir / "system.properties").write_text("".join(f"{k}={v}\n" for k, v in props.items()), encoding="utf-8")


def gxl(graph: Graph, priority: int | None = None) -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', '<gxl xmlns="http://www.gupro.de/GXL/gxl-1.0.dtd">']
    lines.append(f'  <graph edgemode="directed" edgeids="false" role="{graph.role}" id="{graph.graph_id}">')
    if priority is not None:
        lines.extend(["    <attr name=\"priority\">", f"      <string>{priority}</string>", "    </attr>"])
    for index, labels in enumerate(graph.labels):
        x = 80 + (index % 4) * 160
        y = 80 + (index // 4) * 120
        lines.extend([f'    <node id="n{index}">', '      <attr name="layout">', f"        <string>{x} {y} 80 40</string>", "      </attr>", "    </node>"])
        for label in labels:
            lines.extend(edge(index, index, label))
    for source, target, label in graph.edges:
        lines.extend(edge(source, target, label))
    lines.extend(["  </graph>", "</gxl>", ""])
    return "\n".join(lines)


def edge(source: int, target: int, label: str) -> list[str]:
    return [f'    <edge to="n{target}" from="n{source}">', '      <attr name="label">', f"        <string>{escape(label)}</string>", "      </attr>", "    </edge>"]


if __name__ == "__main__":
    raise SystemExit(main())
