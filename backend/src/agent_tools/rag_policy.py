import chromadb
from chromadb.utils import embedding_functions
import os

# Create Chroma client + collection with default embedding
chroma_client = chromadb.PersistentClient(path="./chroma_db")
policy_collection = chroma_client.get_or_create_collection(
    name="return_policies"
    # Using default embedding function to avoid type issues
)

# Seed policies (only if empty)
def seed_policies():
    if policy_collection.count() == 0:
        policies = [
            "Items can be returned within 30 days of delivery if they are unused and in original packaging.",
            "Defective or damaged items are eligible for return within 30 days of delivery, regardless of category.",
            "Electronics must be returned within 15 days and should not have any physical damage caused by the customer.",
            "Clothing items can be exchanged or returned within 30 days if unworn and with tags.",
            "Items marked as 'Final Sale' cannot be returned or exchanged.",
            "Refunds will be processed back to the original payment method within 7 business days after approval.",
            "If the customer provides a reasonable explanation, such as the item being defective, wrong, or not as described, the return request will generally be approved.",
            "Items that have been damaged by the customer are not eligible for return.",
            "Returns after 30 days from delivery date are not accepted unless the item is defective.",
            "Items without original packaging may be returned but may incur a restocking fee."
        ]
        
        policy_collection.add(
            documents=policies,
            ids=[f"policy_{i}" for i in range(len(policies))]
        )
        print(f"Seeded {len(policies)} policies into the collection")

# Query top-k relevant policies
def get_relevant_policies(query: str, k: int = 2):
    try:
        results = policy_collection.query(
            query_texts=[query],
            n_results=k
        )
        documents = results.get("documents", [[]])
        return documents[0] if documents and documents[0] else []
    except Exception as e:
        print(f"Error querying policies: {e}")
        return []

# Initialize database
if __name__ == "__main__":
    seed_policies()
    test_query = "I dropped my phone and it broke"
    results = get_relevant_policies(test_query)
    print(f"Query: {test_query}")
    print(f"Results: {results}")
else:
    # Ensure policies are seeded when module is imported
    seed_policies()
