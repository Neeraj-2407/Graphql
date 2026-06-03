# import pyodbc

# conn = pyodbc.connect(
#     "DRIVER={ODBC Driver 17 for SQL Server};"
#     "SERVER=DESKTOP-N8HQ6N0;"
#     "DATABASE=demo;"
#     "UID=neeraj;"
#     "PWD=15"
# )

# cursor = conn.cursor()
# print("Connected successfully!")

import pyodbc
import graphene
from fastapi import FastAPI, WebSocket

# ============================
# DB CONNECTION
# ============================
def get_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=DESKTOP-N8HQ6N0;"
        "DATABASE=demo;"
        "UID=neeraj;"
        "PWD=15;"
    )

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

        result = []
        for row in cursor.fetchall():
            result.append(Product(
                productid=row[0],
                product_type=row[1],
                product_price=row[2],
                product_brand=row[3]
            ))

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

        # check duplicate
        cursor.execute("SELECT COUNT(*) FROM products WHERE productid = ?", (productid,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            return CreateProduct(product=None, message="Duplicate productid")

        cursor.execute("""
            INSERT INTO products (productid, product_type, product_price, product_brand)
            VALUES (?, ?, ?, ?)
        """, (productid, productType, productPrice, productBrand))

        conn.commit()
        print("New product added")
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

        # check existence
        cursor.execute("""
            SELECT productid FROM products WHERE productid = ?
        """, (productid,))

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
# MUTATION CLASS
# ============================
class Mutation(graphene.ObjectType):
    create_product = CreateProduct.Field()
    update_product = UpdateProduct.Field()

# ============================
# SCHEMA
# ============================
schema = graphene.Schema(query=Query, mutation=Mutation)

# ============================
# TEST CREATE
# ============================
create_query = """
mutation {
  createProduct(
    productid: 545,
    productType: "Bag",
    productPrice: 1099,
    productBrand: "skybags"
  ) {
    product {
      productid
      productType
      productPrice
      productBrand
    }
    message
  }
}
"""

result = schema.execute(create_query)
print("CREATE RESULT:", result.data)
print("CREATE ERRORS:", result.errors)

# ============================
# TEST UPDATE
# ============================
update_query = """
mutation {
  updateProduct(
    productid: 293,
    productPrice: 799,
  ) {
    product {
      productid
      productType
      productPrice
      productBrand
    }
    message
  }
}
"""

result = schema.execute(update_query)
print("UPDATE RESULT:", result.data)
print("UPDATE ERRORS:", result.errors)

# ============================
# UPDATE BRANDS (BULK)
# ============================
conn = get_connection()
cursor = conn.cursor()

brand_updates = [
    ("Nike", 246),
    ("Adidas", 293),
    ("Puma", 306),
    ("Titan", 397),
    ("HRX",600)
]

for brand, pid in brand_updates:
    cursor.execute(
        "UPDATE products SET product_brand = ? WHERE productid = ?",
        (brand, pid)
    )

conn.commit()
conn.close()

print("Brands updated!")

# ============================
# FINAL QUERY
# ============================
query = """
{
  products {
    productid
    productType
    productPrice
    productBrand
  }
}
"""

result = schema.execute(query)

print("FINAL DATA:", result.data)
print("FINAL ERRORS:", result.errors)



app = FastAPI()

clients = []

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.append(websocket)

    try:
        while True:
            await websocket.receive_text()
    except:
        clients.remove(websocket)

async def notify_clients(data):
    for client in clients:
        await client.send_text(data)