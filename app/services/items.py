from app.schemas.items import ItemCreate, ItemUpdate

_items: dict[int, dict] = {}
_next_id = 1


def list_items() -> list[dict]:
    return list(_items.values())


def get_item(item_id: int) -> dict | None:
    return _items.get(item_id)


def create_item(payload: ItemCreate) -> dict:
    global _next_id
    item = {"id": _next_id, "name": payload.name, "price": payload.price}
    _items[_next_id] = item
    _next_id += 1
    return item


def update_item(item_id: int, payload: ItemUpdate) -> dict | None:
    if item_id not in _items:
        return None
    item = {"id": item_id, "name": payload.name, "price": payload.price}
    _items[item_id] = item
    return item


def delete_item(item_id: int) -> bool:
    return _items.pop(item_id, None) is not None
