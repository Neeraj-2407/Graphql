from schema_inventory import schema

# ============================
# MUTATION TEST
# ============================
mutation = """
mutation {
  setInventoryQuantity(
    inventoryItemId: 1
    locationId: 1
    quantity: 27
  ) {
    message
    quantity
  }
}
""" 

mutation_result = schema.execute(mutation)

print("MUTATION DATA:", mutation_result.data)
print("MUTATION ERRORS:", mutation_result.errors)


# ============================
# QUERY TEST
# ============================
query = """
{
  inventoryItems {
    inventoryItemId
    itemName
    inventory {
      locationId
      locationName
      quantity
    }
  }
}
"""

query_result = schema.execute(query)

print("QUERY DATA:", query_result.data)
print("QUERY ERRORS:", query_result.errors)
