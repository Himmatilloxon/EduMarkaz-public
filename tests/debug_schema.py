# debug_schema.py
from edumanage_backend.app.main_schema import schema

def walk_type(gql_type, seen=None, indent=0):
    """Recursively walk GraphQL object types and their fields"""
    if seen is None:
        seen = set()
    if not hasattr(gql_type, "fields"):
        return
    if gql_type in seen:
        return
    seen.add(gql_type)

    prefix = "  " * indent
    print(f"{prefix}Type: {gql_type.name}")
    for name, field in gql_type.fields.items():
        print(f"{prefix}  Field: {name} -> {field.type}")
        inner = getattr(field.type, "of_type", None) or field.type
        if hasattr(inner, "fields"):
            walk_type(inner, seen, indent + 1)

if __name__ == "__main__":
    print("=== FULL TYPE WALK ===")
    walk_type(schema._schema.query_type)
