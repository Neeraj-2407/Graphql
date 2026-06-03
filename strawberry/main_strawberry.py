from schema_strawberry import schema


# ============================
# CREATE TEST
# ============================
create_query = """
mutation {
  createProduct(
    productid: 700
    productType: "Shoes"
    productPrice: 2500
    productBrand: "Nike"
  ) {
    productid
    productType
    productPrice
    productBrand
  }
}
"""

result = schema.execute_sync(create_query)
print("CREATE DATA:", result.data)
print("CREATE ERRORS:", result.errors)


# ============================
# UPDATE TEST
# ============================
update_query = """
mutation {
  updateProduct(
    productid: 293
    productPrice: 999
    productBrand: "Adidas"
  ) {
    productid
    productType
    productPrice
    productBrand
  }
}
"""

result = schema.execute_sync(update_query)
print("UPDATE DATA:", result.data)
print("UPDATE ERRORS:", result.errors)


# ============================
# QUERY TEST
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

result = schema.execute_sync(query)
print("FINAL DATA:", result.data)
print("FINAL ERRORS:", result.errors)