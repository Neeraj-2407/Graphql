import graphene
from db import get_connection


# ============================
# GRAPHQL TYPE
# ============================
class Product(graphene.ObjectType):
    productid = graphene.Int()
    product_type = graphene.String()
    product_price = graphene.Int()
    product_brand = graphene.String()


# ============================
# QUERY
# ============================
class Query(graphene.ObjectType):
    products = graphene.List(Product)

    def resolve_products(root, info):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT productid, product_type, product_price, product_brand
            FROM products
        """)

        result = [
            Product(
                productid=row[0],
                product_type=row[1],
                product_price=row[2],
                product_brand=row[3]
            )
            for row in cursor.fetchall()
        ]

        conn.close()
        return result


# ============================
# CREATE MUTATION
# ============================
class CreateProduct(graphene.Mutation):
    class Arguments:
        productid = graphene.Int(required=True)
        productType = graphene.String(required=True)
        productPrice = graphene.Int(required=True)
        productBrand = graphene.String(required=True)

    product = graphene.Field(Product)
    message = graphene.String()

    def mutate(root, info, productid, productType, productPrice, productBrand):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM products WHERE productid = ?",
            (productid,)
        )

        if cursor.fetchone()[0] > 0:
            conn.close()
            return CreateProduct(product=None, message="Duplicate productid")

        cursor.execute("""
            INSERT INTO products (productid, product_type, product_price, product_brand)
            VALUES (?, ?, ?, ?)
        """, (productid, productType, productPrice, productBrand))

        conn.commit()
        conn.close()

        return CreateProduct(
            product=Product(
                productid=productid,
                product_type=productType,
                product_price=productPrice,
                product_brand=productBrand
            ),
            message="Created successfully"
        )


# ============================
# UPDATE MUTATION
# ============================
class UpdateProduct(graphene.Mutation):
    class Arguments:
        productid = graphene.Int(required=True)
        productPrice = graphene.Int(required=False)
        productBrand = graphene.String(required=False)

    product = graphene.Field(Product)
    message = graphene.String()

    def mutate(root, info, productid, productPrice=None, productBrand=None):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT productid FROM products WHERE productid = ?",
            (productid,)
        )

        if not cursor.fetchone():
            conn.close()
            return UpdateProduct(product=None, message="Product not found")

        if productPrice is not None:
            cursor.execute("""
                UPDATE products
                SET product_price = ?
                WHERE productid = ?
            """, (productPrice, productid))

        if productBrand is not None:
            cursor.execute("""
                UPDATE products
                SET product_brand = ?
                WHERE productid = ?
            """, (productBrand, productid))

        conn.commit()

        cursor.execute("""
            SELECT productid, product_type, product_price, product_brand
            FROM products
            WHERE productid = ?
        """, (productid,))

        row = cursor.fetchone()
        conn.close()

        return UpdateProduct(
            product=Product(
                productid=row[0],
                product_type=row[1],
                product_price=row[2],
                product_brand=row[3]
            ),
            message="Updated successfully"
        )


# ============================
# DELETE MUTATION (NEW)
# ============================
class DeleteProduct(graphene.Mutation):
    class Arguments:
        productid = graphene.Int(required=True)

    message = graphene.String()

    def mutate(root, info, productid):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM products WHERE productid = ?",
            (productid,)
        )

        if cursor.fetchone()[0] == 0:
            conn.close()
            return DeleteProduct(message="Product not found")

        cursor.execute(
            "DELETE FROM products WHERE productid = ?",
            (productid,)
        )

        conn.commit()
        conn.close()

        return DeleteProduct(message=f"Product {productid} deleted successfully")


# ============================
# SCHEMA
# ============================
class Mutation(graphene.ObjectType):
    create_product = CreateProduct.Field()
    update_product = UpdateProduct.Field()
    delete_product = DeleteProduct.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)