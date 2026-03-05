class BPlusNode:
    def __init__(self, t, leaf=False):
        self.t = t
        self.leaf = leaf
        self.keys = []
        self.children = [] # Only for internal nodes
        self.next = None   # Only for leaf nodes! -> The Golden Chain

    def search(self, k):
        # B+ Tree: ALL data lives in leaves. Always go down.
        node = self
        while not node.leaf:
            i = 0
            while i < len(node.keys) and k >= node.keys[i]:
                i += 1
            node = node.children[i]

        # Now at the leaf — check if key exists
        for i, key in enumerate(node.keys):
            if key == k:
                return (node, i)
        return None


class BPlusTree:
    def __init__(self, t):
        self.root = BPlusNode(t, True)
        self.t = t

    def split_child(self, x, i):
        t = self.t
        y = x.children[i]
        z = BPlusNode(t, y.leaf)

        x.children.insert(i + 1, z)

        # Check node type
        if y.leaf:
            # --- LEAF SPLIT (COPY UP) ---
            mid_index = t
            mid_key = y.keys[mid_index]

            x.keys.insert(i, mid_key) # Parent gets a COPY

            z.keys = y.keys[mid_index:] # Right child INCLUDES mid_key
            y.keys = y.keys[:mid_index]

            # LINK THE LEAVES
            z.next = y.next
            y.next = z
        else:
            # --- INTERNAL SPLIT (PUSH UP) ---
            mid_index = t - 1
            mid_key = y.keys[mid_index]

            x.keys.insert(i, mid_key) # Parent gets the key

            z.keys = y.keys[mid_index + 1:] # Right child EXCLUDES mid_key
            y.keys = y.keys[:mid_index]

            z.children = y.children[t:]
            y.children = y.children[:t]

    def insert_non_full(self, x, k):
        if x.leaf:
            # Insert into leaf in sorted order
            i = len(x.keys) - 1
            x.keys.append(None)
            while i >= 0 and k < x.keys[i]:
                x.keys[i + 1] = x.keys[i]
                i -= 1
            x.keys[i + 1] = k
        else:
            # Find the correct child
            # B+ Tree rule: k >= separator → go RIGHT
            i = 0
            while i < len(x.keys) and k >= x.keys[i]:
                i += 1

            # PROACTIVE SPLITTING!
            if len(x.children[i].keys) == (2 * self.t) - 1:
                self.split_child(x, i)
                # After split, which child gets the new key?
                if k >= x.keys[i]:
                    i += 1

            self.insert_non_full(x.children[i], k)

    def insert(self, k):
        root = self.root
        # If root is full, the tree grows in height
        if len(root.keys) == (2 * self.t) - 1:
            s = BPlusNode(self.t, leaf=False)
            self.root = s
            s.children.append(root)
            self.split_child(s, 0)
            self.insert_non_full(s, k)
        else:
            self.insert_non_full(root, k)

    def borrow_from_prev(self, x, i):
        child = x.children[i]
        sibling = x.children[i - 1]

        if child.leaf:
            # LEAF: Move key directly between leaves
            child.keys.insert(0, sibling.keys.pop())
            # Update separator to child's new first key
            x.keys[i - 1] = child.keys[0]
        else:
            # INTERNAL: Same as B-Tree (key rotates through parent)
            child.keys.insert(0, x.keys[i - 1])
            x.keys[i - 1] = sibling.keys.pop()
            if sibling.children:
                child.children.insert(0, sibling.children.pop())

    def borrow_from_next(self, x, i):
        child = x.children[i]
        sibling = x.children[i + 1]

        if child.leaf:
            # LEAF: Move key directly between leaves
            child.keys.append(sibling.keys.pop(0))
            # Update separator to sibling's new first key
            x.keys[i] = sibling.keys[0]
        else:
            # INTERNAL: Same as B-Tree (key rotates through parent)
            child.keys.append(x.keys[i])
            x.keys[i] = sibling.keys.pop(0)
            if sibling.children:
                child.children.append(sibling.children.pop(0))

    def merge(self, x, i):
        child = x.children[i]
        sibling = x.children[i + 1]

        if child.leaf:
            # LEAF MERGE: Just concatenate keys
            # KEY DIFFERENCE: Separator is NOT pulled down!
            # (It was just a copy anyway)
            child.keys.extend(sibling.keys)
            child.next = sibling.next  # Maintain the Golden Chain!
            x.keys.pop(i)              # Remove separator from parent
        else:
            # INTERNAL MERGE: Pull separator down (same as B-Tree)
            child.keys.append(x.keys.pop(i))
            child.keys.extend(sibling.keys)
            child.children.extend(sibling.children)

        # Remove the empty sibling from parent
        x.children.pop(i + 1)

    def fill(self, x, i):
        # Case 1: Try to borrow from left sibling
        if i != 0 and len(x.children[i - 1].keys) >= self.t:
            self.borrow_from_prev(x, i)

        # Case 2: Try to borrow from right sibling
        elif i != len(x.keys) and len(x.children[i + 1].keys) >= self.t:
            self.borrow_from_next(x, i)

        # Case 3: Merge
        else:
            if i != len(x.keys):
                self.merge(x, i)
            else:
                # Last child — merge with left sibling
                self.merge(x, i - 1)

    def delete_entry(self, node, k):
        # B+ Tree: ALWAYS delete from the leaf!
        # Internal keys are just signposts — we never delete them directly.

        if node.leaf:
            if k in node.keys:
                node.keys.remove(k)
            else:
                print(f"Key {k} not found")
            return

        # Find the child to descend to
        i = 0
        while i < len(node.keys) and k >= node.keys[i]:
            i += 1

        # Is the child we are about to visit too poor?
        flag = (i == len(node.keys))
        if len(node.children[i].keys) < self.t:
            self.fill(node, i)

            # After fill, if we were at the last child and merged left
            if flag and i > len(node.keys):
                i -= 1

        self.delete_entry(node.children[i], k)

    def delete(self, k):
        if not self.root.keys:
            print("Tree is empty")
            return

        self.delete_entry(self.root, k)

        # If the root becomes empty (due to a merge),
        # the first child becomes the new root.
        if len(self.root.keys) == 0:
            if not self.root.leaf:
                self.root = self.root.children[0]
            else:
                self.root = BPlusNode(self.t, True)

    def range_search(self, start_key, end_key):
        results = []

        # 1. Navigate down to the starting leaf
        curr = self.root
        while not curr.leaf:
            i = 0
            while i < len(curr.keys) and start_key >= curr.keys[i]:
                i += 1
            curr = curr.children[i]

        # 2. We are at the leaf. Iterate linearly.
        while curr:
            for key in curr.keys:
                if key >= start_key:
                    if key > end_key:
                        return results # Done!
                    results.append(key)

            # 3. Jump to the next leaf via the pointer
            curr = curr.next

        return results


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
