import json

# -------------------------------
# Load Dataset
# -------------------------------
with open("output/drug_records.json", "r", encoding="utf-8") as f:
    drugs = json.load(f)

# -------------------------------
# Store extracted graph
# -------------------------------
nodes = []
edges = []

# -------------------------------
# Helper function
# Avoid duplicate nodes
# -------------------------------
def add_node(node_type, name):
    if not name:
        return

    node = {
        "type": node_type,
        "name": name.strip()
    }

    if node not in nodes:
        nodes.append(node)


# -------------------------------
# Extract Nodes and Relationships
# -------------------------------
for drug in drugs:

    # Drug Name
    drug_name = drug.get("drug_name", "").strip()

    if not drug_name:
        continue

    add_node("Drug", drug_name)

    fields = drug.get("fields", {})

    # ---------------------------
    # Drug Class
    # ---------------------------
    drug_class = fields.get("drug_class", "").strip()

    if drug_class:
        add_node("DrugClass", drug_class)

        edges.append({
            "source": drug_name,
            "relation": "BELONGS_TO_CLASS",
            "target": drug_class
        })

    # ---------------------------
    # Indications
    # ---------------------------
    indications = fields.get("indications", "")

    for disease in indications.split(","):

        disease = disease.strip()

        if disease:

            add_node("Disease", disease)

            edges.append({
                "source": drug_name,
                "relation": "TREATS",
                "target": disease
            })

    # ---------------------------
    # Dosage
    # ---------------------------
    dosage = fields.get("dosage_schedule", "").strip()

    if dosage:

        add_node("Dosage", dosage)

        edges.append({
            "source": drug_name,
            "relation": "HAS_DOSAGE",
            "target": dosage
        })

    # ---------------------------
    # Side Effects
    # ---------------------------
    effects = fields.get("adverse_effects", "")

    for effect in effects.split(","):

        effect = effect.strip()

        if effect:

            add_node("SideEffect", effect)

            edges.append({
                "source": drug_name,
                "relation": "HAS_SIDE_EFFECT",
                "target": effect
            })

    # ---------------------------
    # Contraindications
    # ---------------------------
    contraindications = fields.get("contraindications_precautions", "")

    for item in contraindications.split(","):

        item = item.strip()

        if item:

            add_node("Contraindication", item)

            edges.append({
                "source": drug_name,
                "relation": "CONTRAINDICATED_IN",
                "target": item
            })

# -------------------------------
# Save Nodes
# -------------------------------
with open("src/graph_rag/data/nodes.json", "w", encoding="utf-8") as f:
    json.dump(nodes, f, indent=4)

# -------------------------------
# Save Relationships
# -------------------------------
with open("src/graph_rag/data/edges.json", "w", encoding="utf-8") as f:
    json.dump(edges, f, indent=4)

print(f"Extracted {len(nodes)} nodes")
print(f"Extracted {len(edges)} relationships")
print("Saved to nodes.json and edges.json")