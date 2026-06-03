import graphene
from db import get_connection


# ============================
# TYPES
# ============================
class InventoryLevel(graphene.ObjectType):
    location_id = graphene.Int()
    location_name = graphene.String()
    quantity = graphene.Int()


class InventoryItem(graphene.ObjectType):
    inventory_item_id = graphene.Int()
    item_name = graphene.String()
    inventory = graphene.List(InventoryLevel)


# ============================
# QUERY
# ============================
class Query(graphene.ObjectType):
    inventory_items = graphene.List(InventoryItem)

    def resolve_inventory_items(root, info):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT inventory_item_id, item_name FROM inventory_items")
        items = cursor.fetchall()

        result = []

        for item in items:
            item_id = item[0]

            cursor.execute("""
                SELECT l.location_id, l.location_name, il.quantity
                FROM inventory_levels il
                JOIN locations l ON il.location_id = l.location_id
                WHERE il.inventory_item_id = ?
            """, (item_id,))

            inventory_data = [
                InventoryLevel(
                    location_id=row[0],
                    location_name=row[1],
                    quantity=row[2]
                )
                for row in cursor.fetchall()
            ]

            result.append(
                InventoryItem(
                    inventory_item_id=item[0],
                    item_name=item[1],
                    inventory=inventory_data
                )
            )

        conn.close()
        return result


# ============================
# MUTATION
# ============================
class SetInventoryQuantity(graphene.Mutation):
    class Arguments:
        inventory_item_id = graphene.Int(required=True)
        location_id = graphene.Int(required=True)
        quantity = graphene.Int(required=True)

    message = graphene.String()
    quantity = graphene.Int()

    def mutate(root, info, inventory_item_id, location_id, quantity):
        conn = get_connection()
        cursor = conn.cursor()

        # check if record exists
        cursor.execute("""
            SELECT quantity
            FROM inventory_levels
            WHERE inventory_item_id = ? AND location_id = ?
        """, (inventory_item_id, location_id))

        row = cursor.fetchone()

        if row:
            # update
            cursor.execute("""
                UPDATE inventory_levels
                SET quantity = ?
                WHERE inventory_item_id = ? AND location_id = ?
            """, (quantity, inventory_item_id, location_id))
        else:
            # insert if not exists
            cursor.execute("""
                INSERT INTO inventory_levels (inventory_item_id, location_id, quantity)
                VALUES (?, ?, ?)
            """, (inventory_item_id, location_id, quantity))

        conn.commit()
        conn.close()

        return SetInventoryQuantity(
            message="Inventory updated successfully",
            quantity=quantity
        )


class Mutation(graphene.ObjectType):
    set_inventory_quantity = SetInventoryQuantity.Field()


# ============================
# SCHEMA
# ============================
schema = graphene.Schema(query=Query, mutation=Mutation)