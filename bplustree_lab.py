from bplustree import BPlusTree


def print_tree(node, level=0):
    """Helper function to visualize the B+ Tree."""
    prefix = "  " * level
    tag = "Leaf" if node.leaf else "Internal"
    print(f"{prefix}Level {level} [{tag}]: {node.keys}")
    if not node.leaf:
        for child in node.children:
            print_tree(child, level + 1)


def print_leaf_chain(tree):
    """Print the Golden Chain: all leaves linked left to right."""
    node = tree.root
    while not node.leaf:
        node = node.children[0]

    parts = []
    while node:
        parts.append(str(node.keys))
        node = node.next
    print("Leaf Chain: " + " -> ".join(parts))


if __name__ == "__main__":
    print("=== B+ Tree Laboratory Start ===")

    # --- Experiment 1: Initialization ---
    print("\n[Step 1] Initializing B+ Tree with t=3...")
    print("  Max keys per node = 2*3 - 1 = 5")
    print("  Min keys (non-root) = 3 - 1 = 2")
    bptree = BPlusTree(3)

    # --- Experiment 2: Filling a Node ---
    print("\n[Step 2] Inserting 10, 20, 30, 40, 50 (Filling the root leaf)...")
    for k in [10, 20, 30, 40, 50]:
        bptree.insert(k)
    print_tree(bptree.root)
    print_leaf_chain(bptree)
    # Expected: Level 0 [Leaf]: [10, 20, 30, 40, 50]

    # --- Experiment 3: The First Split (COPY UP!) ---
    print("\n[Step 3] Inserting 60. This triggers the first LEAF SPLIT!")
    print("  Notice: The median key stays in BOTH the parent AND the right leaf.")
    bptree.insert(60)
    print_tree(bptree.root)
    print_leaf_chain(bptree)
    # Expected:
    #   Level 0 [Internal]: [40]         <- 40 is COPIED up
    #     Level 1 [Leaf]: [10, 20, 30]
    #     Level 1 [Leaf]: [40, 50, 60]   <- 40 REMAINS here too!

    # --- Experiment 4: Building Height ---
    print("\n[Step 4] Inserting many keys to grow the tree...")
    for k in [70, 80, 90, 15, 25, 35, 45, 55, 65, 75, 85, 95]:
        bptree.insert(k)
    print_tree(bptree.root)
    print_leaf_chain(bptree)

    # --- Experiment 5: Search ---
    print("\n[Step 5] Searching for keys...")
    found = bptree.root.search(25)
    print(f"  Searching for 25: {'Found' if found else 'Not Found'}")
    not_found = bptree.root.search(999)
    print(f"  Searching for 999: {'Found' if not_found else 'Not Found'}")

    # --- Experiment 6: Range Search (B+ Tree Superpower!) ---
    print("\n[Step 6] Range Search [20, 60] — The Golden Chain in action!")
    result = bptree.range_search(20, 60)
    print(f"  Keys in range [20, 60]: {result}")

    # --- Experiment 7: Deletion (Simple Leaf) ---
    print("\n[Step 7] Deleting 95 (Simple Leaf Delete)...")
    bptree.delete(95)
    print_tree(bptree.root)
    print_leaf_chain(bptree)

    # --- Experiment 8: Deletion (Triggers Rebalancing) ---
    print("\n[Step 8] Deleting 30 (May trigger borrow or merge)...")
    bptree.delete(30)
    print_tree(bptree.root)
    print_leaf_chain(bptree)

    # --- Experiment 9: Stress Test (Emptying the Tree) ---
    print("\n[Step 9] Deleting everything else...")
    remaining = [10, 20, 40, 50, 60, 70, 80, 90, 15, 25, 35, 45, 55, 65, 75, 85]
    for k in remaining:
        bptree.delete(k)
    print("Final Tree State:")
    print_tree(bptree.root)
    print_leaf_chain(bptree)

    print("\n=== Lab Complete ===")
