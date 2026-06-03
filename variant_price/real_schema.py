import graphene
from real_db import get_connection


# ============================
# TYPES
# ============================
class Variant(graphene.ObjectType):
    variantid = graphene.Int()
    productid = graphene.Int()
    product_price = graphene.Int()
    size = graphene.String()
    color = graphene.String()


class Product(graphene.ObjectType):
    productid = graphene.Int()
    product_name = graphene.String()
    product_brand = graphene.String()
    variants = graphene.List(Variant)


# ============================
# QUERY
# ============================
class Query(graphene.ObjectType):
    products = graphene.List(Product)

    def resolve_products(root, info):
        conn = get_connection()
        cursor = conn.cursor()

        # get products
        cursor.execute("SELECT productid, product_name, product_brand FROM product1")
        products_data = cursor.fetchall()

        result = []

        for p in products_data:
            pid = p[0]

            # get variants for each product
            cursor.execute("""
                SELECT variantid, productid, product_price, size, color
                FROM product1_variants
                WHERE productid = ?
            """, (pid,))

            variants = [
                Variant(
                    variantid=v[0],
                    productid=v[1],
                    product_price=v[2],
                    size=v[3],
                    color=v[4]
                )
                for v in cursor.fetchall()
            ]

            result.append(
                Product(
                    productid=p[0],
                    product_name=p[1],
                    product_brand=p[2],
                    variants=variants
                )
            )

        conn.close()
        return result


# ============================
# MUTATION
# ============================
class UpdateVariantPrice(graphene.Mutation):
    class Arguments:
        productid = graphene.Int(required=True)
        variantid = graphene.Int(required=True)
        price = graphene.Int(required=True)

    variant = graphene.Field(Variant)
    message = graphene.String()

    def mutate(root, info, productid, variantid, price):
        conn = get_connection()
        cursor = conn.cursor()

        # check existence
        cursor.execute("""
            SELECT variantid, productid, product_price, size, color
            FROM product1_variants
            WHERE productid = ? AND variantid = ?
        """, (productid, variantid))

        row = cursor.fetchone()

        if not row:
            conn.close()
            return UpdateVariantPrice(
                variant=None,
                message="Variant not found"
            )

        # update price
        cursor.execute("""
            UPDATE product1_variants
            SET product_price = ?
            WHERE productid = ? AND variantid = ?
        """, (price, productid, variantid))

        conn.commit()

        # fetch updated
        cursor.execute("""
            SELECT variantid, productid, product_price, size, color
            FROM product1_variants
            WHERE productid = ? AND variantid = ?
        """, (productid, variantid))

        row = cursor.fetchone()
        conn.close()

        return UpdateVariantPrice(
            variant=Variant(
                variantid=row[0],
                productid=row[1],
                product_price=row[2],
                size=row[3],
                color=row[4]
            ),
            message="Price updated successfully"
        )


class Mutation(graphene.ObjectType):
    update_variant_price = UpdateVariantPrice.Field()


# ============================
# SCHEMA
# ============================
schema = graphene.Schema(query=Query, mutation=Mutation)