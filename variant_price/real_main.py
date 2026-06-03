from real_schema import schema

# ============================
# QUERY TEST
# ============================
query = """
{
  products {
    productid
    productName
    productBrand
    variants {
      variantid
      productid
      productPrice
      size
      color
    }
  }
}
"""

result = schema.execute(query)
print("QUERY DATA:", result.data)
print("QUERY ERRORS:", result.errors)


# ============================
# MUTATION TEST
# ============================
mutation = """
mutation {
  updateVariantPrice(
    productid: 2
    variantid: 105
    price: 2899
  ) {
    variant {
      variantid
      productid
      productPrice
      size
      color
    }
    message
  }
}
"""

result = schema.execute(mutation)
print("MUTATION DATA:", result.data)
print("MUTATION ERRORS:", result.errors)