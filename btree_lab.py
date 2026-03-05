from btree import BTree

def print_tree(node, level=0):
    print("  " * level + f"Level {level}: {node.keys}")
    if not node.leaf:
        for child in node.children:
            print_tree(child, level + 1)

if __name__ == "__main__":
    print("--- Experiment 1: Initialization ---")
    btree = BTree(3)

    print("\n--- Experiment 2: Filling the Root ---")
    keys = [10, 20, 30, 40, 50]
    for k in keys:
        btree.insert(k)
    print_tree(btree.root)

    print("\n--- Experiment 3: The Split ---")
    btree.insert(60)
    print_tree(btree.root)

    print("\n--- Experiment 4: Search ---")
    result = btree.root.search(40)
    print(f"Searching for 40: {'Found' if result else 'Not Found'}")

    result = btree.root.search(99)
    print(f"Searching for 99: {'Found' if result else 'Not Found'}")

    print("\n--- Experiment 5: Delete Root (30) ---")
    btree.delete(30)
    print_tree(btree.root)

    print("\n--- Experiment 6: Collapse ---")
    btree.delete(40)  # Triggers Case 2c Merge
    print_tree(btree.root)

    print("\n--- Simple leaf deletion ---")
    btree.delete(50)  # Simple leaf deletion
    btree.delete(60)  # Simple leaf deletion
    print_tree(btree.root)