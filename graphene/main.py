from schema import schema

# ============================
# CREATE TEST
# ============================
create_query = """
mutation {
  createProduct(
    productid: 700,
    productType: "Shoes",
    productPrice: 2500,
    productBrand: "Nike"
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
# UPDATE TEST
# ============================
update_query = """
mutation {
  updateProduct(
    productid: 293,
    productPrice: 999,
    productBrand: "Adidas"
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
# DELETE TEST (NEW)
# ============================
delete_query = """
mutation {
  deleteProduct(productid: 306) {
    message
  }
}
"""

result = schema.execute(delete_query)
print("DELETE RESULT:", result.data)
print("DELETE ERRORS:", result.errors)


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

result = schema.execute(query)

print("FINAL DATA:", result.data)
print("FINAL ERRORS:", result.errors)