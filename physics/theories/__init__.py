"""The tree of theories (milestone A3 of docs/project/plans/action_language.md, section 6).

- tree.py: the nodes (a theory and its action), the edges (a limit, its small parameters, each with its first omitted
  term and a source), the named gaps beside the root, and walk(node, states), which climbs from a node to the root and
  refuses where a parameter is not small (A19.7).
- mapping.py: every assumption of Tiers 0, 1, 2 and 10 placed on an edge, an idealization, a principle or the
  engine's method; the fitted laws marked as not derived from the root.
"""

TIER = (19, "")  # the tree spans the ladder, so it reads from its top
