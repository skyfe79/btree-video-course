class BTreeNode:
    def __init__(self, t, leaf=False):
        self.t = t                # Minimum degree
        self.leaf = leaf          # Is this a leaf node?
        self.keys = []            # List of keys
        self.children = []        # List of child nodes

    def search(self, k):
        # Step 1: Find the first key greater than or equal to k
        i = 0
        while i < len(self.keys) and k > self.keys[i]:
            i += 1

        # Step 2: Check if we found the key
        if i < len(self.keys) and self.keys[i] == k:
            return (self, i)  # Found! Return node and index
        
        # Step 3: If this is a leaf, the key isn't here
        if self.leaf:
            return None
            
        # Step 4: Descend to the appropriate child
        return self.children[i].search(k)

class BTree:
    def __init__(self, t):
        self.root = BTreeNode(t, True)
        self.t = t

    def split_child(self, x, i):
        t = self.t
        y = x.children[i]         # y is the full child node
        z = BTreeNode(t, y.leaf)  # z is the new sibling node
        
        # 1. Slide the parent's children over to make room for z
        x.children.insert(i + 1, z)
        
        # 2. Slide the parent's keys over and insert the median of y
        x.keys.insert(i, y.keys[t - 1])
        
        # 3. Move the largest t-1 keys from y to z
        z.keys = y.keys[t:]       # keys from index t to end
        y.keys = y.keys[:t - 1]   # keys from start to index t-1
        
        # 4. If not a leaf, move the corresponding children too
        if not y.leaf:
            z.children = y.children[t:]
            y.children = y.children[:t]

    def insert_non_full(self, x, k):
        i = len(x.keys) - 1
        
        if x.leaf:
            # Case 1: We are at a leaf. Insert strictly sorted.
            x.keys.append(None) # Make space
            while i >= 0 and k < x.keys[i]:
                x.keys[i + 1] = x.keys[i]
                i -= 1
            x.keys[i + 1] = k
        else:
            # Case 2: We are an internal node. Find the child.
            while i >= 0 and k < x.keys[i]:
                i -= 1
            i += 1
            
            # PROACTIVE SPLITTING!
            if len(x.children[i].keys) == (2 * self.t) - 1:
                self.split_child(x, i)
                # After split, determine which of the two new children to use
                if k > x.keys[i]:
                    i += 1
            
            self.insert_non_full(x.children[i], k)

    def insert(self, k):
        root = self.root
        # If root is full, the tree grows in height
        if len(root.keys) == (2 * self.t) - 1:
            s = BTreeNode(self.t, leaf=False)
            self.root = s
            s.children.append(root)  # Old root becomes child of new root
            self.split_child(s, 0)   # Split the old root
            self.insert_non_full(s, k)
        else:
            self.insert_non_full(root, k)

    def get_predecessor(self, node):
        # node IS the left child. Keep going right until leaf.
        curr = node
        while not curr.leaf:
            curr = curr.children[-1]
        return curr.keys[-1]     # Return largest key

    def get_successor(self, node):
        # node IS the right child. Keep going left until leaf.
        curr = node
        while not curr.leaf:
            curr = curr.children[0]
        return curr.keys[0]      # Return smallest key

        

    def delete_entry(self, node, k):
        i = 0
        while i < len(node.keys) and k > node.keys[i]:
            i += 1
        
        # Case: Key found in this node
        if i < len(node.keys) and node.keys[i] == k:
            
            # Case 1: Node is a Leaf
            if node.leaf:
                node.keys.pop(i)
                return

            # Case 2: Node is Internal
            left_child = node.children[i]
            right_child = node.children[i+1]

            # Case 2a: Left child has enough keys?
            if len(left_child.keys) >= self.t:
                pred_key = self.get_predecessor(left_child)
                node.keys[i] = pred_key # Replace
                self.delete_entry(left_child, pred_key)
            
            # Case 2b: Right child has enough keys?
            elif len(right_child.keys) >= self.t:
                succ_key = self.get_successor(right_child)
                node.keys[i] = succ_key # Replace
                self.delete_entry(right_child, succ_key)
            
            else:
                # Case 2c: Merge
                self.merge(node, i)
                self.delete_entry(left_child, k)

        # Case: Key not found, recurse
        else:
            if node.leaf:
                print(f"Key {k} not found")
                return

            # Is the child we are about to visit too poor?
            flag = (i == len(node.keys))  # Save before fill!
            if len(node.children[i].keys) < self.t:
                self.fill(node, i)

                # After fill, if we were at the last child and merged left
                if flag and i > len(node.keys):
                    i -= 1

            self.delete_entry(node.children[i], k)

    def borrow_from_prev(self, x, i):
        child = x.children[i]
        sibling = x.children[i - 1]

        # 1. Move parent key down to child (insert at front)
        child.keys.insert(0, x.keys[i - 1])
        
        # 2. Move sibling's last key up to parent
        x.keys[i - 1] = sibling.keys.pop()

        # 3. If not leaf, move sibling's last child to child's front
        if not child.leaf:
            child.children.insert(0, sibling.children.pop())
            
    def borrow_from_next(self, x, i):
        child = x.children[i]
        sibling = x.children[i + 1]

        # 1. Move parent key down to child (append to end)
        child.keys.append(x.keys[i])

        # 2. Move sibling's first key up to parent
        x.keys[i] = sibling.keys.pop(0)

        # 3. If not leaf, move sibling's first child to child's end
        if not child.leaf:
            child.children.append(sibling.children.pop(0))

    def merge(self, x, i):
        child = x.children[i]
        sibling = x.children[i + 1]
        t = self.t

        # 1. Pull the median key from the parent into child
        child.keys.append(x.keys.pop(i))

        # 2. Copy all keys from sibling to child
        child.keys.extend(sibling.keys)

        # 3. Copy all children from sibling to child
        if not child.leaf:
            child.children.extend(sibling.children)

        # 4. Remove the empty sibling node from parent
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
                # Merge with right sibling
                self.merge(x, i)
            else:
                # Merge with left sibling (special case for last child)
                self.merge(x, i - 1)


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
                self.root = BTreeNode(self.t, True) # Tree is empty



def print_tree(node, level=0):
    """
    Helper function to visualize the B-Tree in the console.
    Indentation represents depth.
    """
    print("  " * level + f"Level {level}: {node.keys}")
    if not node.leaf:
        for child in node.children:
            print_tree(child, level + 1)


if __name__ == "__main__":
    print("=== B-Tree Laboratory Start ===")
    
    # --- Experiment 1: Initialization ---
    # We choose t=3. 
    # Max keys = 2*3 - 1 = 5
    # Min keys = 3 - 1 = 2 (except root)
    print("\n[Step 1] Initializing B-Tree with t=3...")
    btree = BTree(3)

    # --- Experiment 2: Filling a Node ---
    print("\n[Step 2] Inserting 10, 20, 30, 40, 50 (Filling the root)...")
    keys_to_insert = [10, 20, 30, 40, 50]
    for k in keys_to_insert:
        btree.insert(k)
    
    print_tree(btree.root)
    # Expected: Level 0: [10, 20, 30, 40, 50] (Full Node)

    # --- Experiment 3: The First Split ---
    print("\n[Step 3] Inserting 60. This triggers the Root Split!")
    btree.insert(60)
    print_tree(btree.root)
    # Expected: 
    # Level 0: [30] (Median moved up)
    #   Level 1: [10, 20]
    #   Level 1: [40, 50, 60]

    # --- Experiment 4: Building Height ---
    print("\n[Step 4] Inserting many keys to grow the tree height...")
    more_keys = [70, 80, 90, 15, 25, 35, 45, 55, 65, 75, 85, 95]
    for k in more_keys:
        btree.insert(k)
    
    print_tree(btree.root)
    # Visualize how the tree balanced itself.

    # --- Experiment 5: Search ---
    print("\n[Step 5] Searching for keys...")
    
    found = btree.root.search(25)
    print(f"Searching for 25: {'Found' if found else 'Not Found'}")
    
    not_found = btree.root.search(999)
    print(f"Searching for 999: {'Found' if not_found else 'Not Found'}")

    # --- Experiment 6: Deletion (Leaf Case) ---
    print("\n[Step 6] Deleting 95 (Simple Leaf Delete)...")
    btree.delete(95)
    print_tree(btree.root)
    # Verify 95 is gone and tree structure is intact.

    # --- Experiment 7: Deletion (Internal Node / Merge) ---
    # This is the complex one. We will delete 30 (The Root Key).
    # This forces a predecessor swap and likely a merge/borrow operation.
    print("\n[Step 7] Deleting 30 (The Root Key!)...")
    btree.delete(30)
    print_tree(btree.root)
    
    # --- Experiment 8: Stress Test (Emptying the Tree) ---
    print("\n[Step 8] Deleting everything else...")
    all_keys = [10, 20, 40, 50, 60, 70, 80, 90, 15, 25, 35, 45, 55, 65, 75, 85]
    for k in all_keys:
        btree.delete(k)
        
    print("Final Tree State:")
    print_tree(btree.root)
    # Expected: Empty keys or an empty root node.
    
    print("\n=== Lab Complete ===")