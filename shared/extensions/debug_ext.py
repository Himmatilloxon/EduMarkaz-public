# backend/extensions/debug_ext.py
import inspect
from strawberry.extensions import SchemaExtension

class LogListReturns(SchemaExtension):
    def resolve(self, _next, root, info, *args, **kwargs):
        result = _next(root, info, *args, **kwargs)

        async def log_and_return(value):
            kind = type(value).__name__
            if isinstance(value, list):
                print(f"[GQL-RET] {info.parent_type.name}.{info.field_name} returned LIST(len={len(value)})")
            else:
                print(f"[GQL-RET] {info.parent_type.name}.{info.field_name} returned {kind}")
            return value

        if inspect.isawaitable(result):
            async def wrapper():
                value = await result
                return await log_and_return(value)
            return wrapper()
        else:
            return log_and_return(result)
