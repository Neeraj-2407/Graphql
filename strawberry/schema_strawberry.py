import strawberry
from db import get_connection


# ============================
# TYPE
# ============================
@strawberry.type
class Product:
    productid: int
    productType: str
    productPrice: int
    productBrand: str


# ============================
# QUERY
# ============================
@strawberry.type
class Query:

    @strawberry.field
    def products(self) -> list[Product]:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT productid, product_type, product_price, product_brand
            FROM products
        """)

        rows = cursor.fetchall()
        conn.close()

        return [
            Product(
                productid=row[0],
                productType=row[1],
                productPrice=row[2],
                productBrand=row[3]
            )
            for row in rows
        ]


# ============================
# MUTATION
# ============================
@strawberry.type
class Mutation:

    @strawberry.mutation
    def createProduct(
        self,
        productid: int,
        productType: str,
        productPrice: int,
        productBrand: str
    ) -> Product:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM products WHERE productid = ?",
            (productid,)
        )

        if cursor.fetchone()[0] > 0:
            conn.close()
            raise Exception("Duplicate productid")

        cursor.execute("""
            INSERT INTO products (productid, product_type, product_price, product_brand)
            VALUES (?, ?, ?, ?)
        """, (productid, productType, productPrice, productBrand))

        conn.commit()
        conn.close()

        return Product(
            productid=productid,
            productType=productType,
            productPrice=productPrice,
            productBrand=productBrand
        )


    @strawberry.mutation
    def updateProduct(
        self,
        productid: int,
        productPrice: int | None = None,
        productBrand: str | None = None
    ) -> Product:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT productid, product_type, product_price, product_brand
            FROM products
            WHERE productid = ?
        """, (productid,))

        row = cursor.fetchone()

        if not row:
            conn.close()
            raise Exception("Product not found")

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

        return Product(
            productid=row[0],
            productType=row[1],
            productPrice=row[2],
            productBrand=row[3]
        )


# ============================
# SCHEMA
# ============================
schema = strawberry.Schema(
    query=Query,
    mutation=Mutation
)