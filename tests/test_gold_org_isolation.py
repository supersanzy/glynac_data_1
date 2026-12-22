import re
import unittest
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GOLD_CONFIG_DIR = PROJECT_ROOT / "config" / "gold"


def extract_group_by_clauses(sql):
    """Extract every GROUP BY clause, including clauses inside CTEs."""
    clauses = []
    pattern = re.compile(r"\bGROUP\s+BY\b", re.IGNORECASE)

    for match in pattern.finditer(sql):
        start = match.end()
        depth = 0
        end = len(sql)
        i = start

        while i < len(sql):
            char = sql[i]

            if char == "(":
                depth += 1
            elif char == ")":
                if depth == 0:
                    end = i
                    break
                depth -= 1
            elif depth == 0:
                clause_match = re.match(
                    r"\s+(HAVING|ORDER\s+BY|LIMIT|SETTINGS|UNION|FORMAT)\b",
                    sql[i:],
                    re.IGNORECASE,
                )

                if clause_match:
                    end = i
                    break

            i += 1

        clauses.append(sql[start:end].strip())

    return clauses


def split_grouping_expressions(clause):
    """Split GROUP BY expressions while respecting parentheses."""
    expressions = []
    current = []
    depth = 0

    for char in clause:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1

        if char == "," and depth == 0:
            expressions.append("".join(current).strip())
            current = []
        else:
            current.append(char)

    if current:
        expressions.append("".join(current).strip())

    return expressions


def grouping_includes_org_id(clause):
    """Check whether a GROUP BY clause includes org_id."""
    expressions = split_grouping_expressions(clause)

    return any(
        re.search(
            r"(?<!\w)(?:[a-zA-Z_]\w*\.)?org_id(?!\w)",
            expression,
            re.IGNORECASE,
        )
        for expression in expressions
    )


class TestGoldOrganisationIsolation(unittest.TestCase):

    def test_all_gold_aggregations_group_by_org_id(self):
        """Every GROUP BY in every Gold YAML must include org_id."""

        config_files = sorted(GOLD_CONFIG_DIR.glob("*.yaml"))

        self.assertTrue(config_files, "No Gold YAML configurations found.")

        for config_path in config_files:
            with self.subTest(config=config_path.name):
                with config_path.open("r", encoding="utf-8") as file:
                    config = yaml.safe_load(file)

                query = config.get("query", "")

                self.assertTrue(
                    query.strip(),
                    f"{config_path.name} has no SQL query.",
                )

                clauses = extract_group_by_clauses(query)

                self.assertTrue(
                    clauses,
                    f"{config_path.name} has no GROUP BY clause.",
                )

                for index, clause in enumerate(clauses, start=1):
                    self.assertTrue(
                        grouping_includes_org_id(clause),
                        (
                            f"{config_path.name}: GROUP BY clause {index} "
                            f"does not include org_id.\nClause: {clause}"
                        ),
                    )

    def test_guard_detects_missing_org_id(self):
        """The guard must reject a GROUP BY without org_id."""

        unsafe_query = """
            SELECT processing_date, sum(amount)
            FROM silver.payments
            GROUP BY processing_date
        """

        clauses = extract_group_by_clauses(unsafe_query)

        self.assertTrue(clauses)
        self.assertFalse(grouping_includes_org_id(clauses[0]))

    def test_guard_accepts_qualified_org_id(self):
        """Qualified references such as oi.org_id must be accepted."""

        safe_query = """
            SELECT oi.org_id, sum(oi.quantity)
            FROM silver.order_items AS oi
            GROUP BY oi.org_id, oi.processing_date
        """

        clauses = extract_group_by_clauses(safe_query)

        self.assertTrue(clauses)
        self.assertTrue(grouping_includes_org_id(clauses[0]))


if __name__ == "__main__":
    unittest.main()
