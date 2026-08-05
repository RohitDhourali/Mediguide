import json
from neo4j import GraphDatabase

driver = GraphDatabase.driver(
    "bolt://localhost:7687",
    auth=("neo4j", "12345678")
)

# -----------------------------
# Import Nodes
# -----------------------------
with open("src/graph_rag/data/nodes.json", "r", encoding="utf-8") as f:
    nodes = json.load(f)

with driver.session() as session:

    for node in nodes:

        query = f"""
        MERGE (n:{node['type']} {{name:$name}})
        """

        session.run(query, name=node["name"])

print(f"Imported {len(nodes)} nodes!")

# -----------------------------
# Import Relationships
# -----------------------------
with open("src/graph_rag/data/edges.json", "r", encoding="utf-8") as f:
    edges = json.load(f)

with driver.session() as session:

    for edge in edges:

        query = f"""
        MATCH (a {{name:$source}})
        MATCH (b {{name:$target}})
        MERGE (a)-[r:{edge['relation']}]->(b)
        """

        session.run(
            query,
            source=edge["source"],
            target=edge["target"]
        )

print(f"Imported {len(edges)} relationships!")

driver.close()