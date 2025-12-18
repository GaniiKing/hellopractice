class Node:
    def __init__(self,val):
        self.val = val
        self.left = None
        self.right = None

class BST:
    def __init__(self):
        self.root = None

    def insert(self,root,key):
        if root is None:
            return Node(key)
        if key < root.val:
            root.left = self.insert(root.left,key)
        if key > root.val:
            root.right = self.insert(root.right , key)
        return root
    
    def build_from_list(self,arr):
        for num in arr :
            self.root = self.insert(self.root,num)
        return self.root
    
    def inorder(self,root,result):
        if root:
            self.inorder(root.left,result)
            result.append(root.val)
            self.inorder(root.right,result)
        return result
    
    def preorder(self,root,result):
        if root:
            result.append(root.val)
            self.preorder(root.left,result)
            self.preorder(root.right,result)
        return result
    
    def postorder(self, root, result):
        if root:
            self.postorder(root.left,result)
            self.postorder(root.right,result)
            result.append(root.val)
        return result
    def print_tree(self, root, level=0, prefix="Root: "):
        if root is not None:
            print("    " * level + prefix + str(root.val))
            self.print_tree(root.left, level + 1, "L--- ")
            self.print_tree(root.right, level + 1, "R--- ")

    def getCount(self,root,l,h):
        if root is None:
            return 0
        
        if root.val <= h and root.val >= l:
            return 1 + self.getCount(root.right,l,h) \
                + self.getCount(root.left , l,h)
        
        elif root.val < l:
            return self.getCount(root.left , l ,h)
        
        else:
            return self.getCount(root.right,l,h)
        
    def searcinBST(self,root,key):
        if root is None:
            return False
        if root.val == key:
            return True

        if root.val < key :
            return self.searcinBST(root.right,key)

        return self.searcinBST(root.left,key)   

    def LCA(self,root,n1,n2):
        if root is None:
            return None

        if root.val > n1.val and root.val > n2.val:
            return self.LCA(root.left,n1,n2)
        if root.val < n1.val and root.val < n2.val:
            return self.LCA(root.right,n1,n2)

        return root.val

    def findklargest(self,root,k):
        stack = []
        curr = root
        count = 0

        while curr is not None or stack:

            while curr is not None:
                stack.append(curr)
                curr = curr.right
            
            curr = stack.pop()
            count += 1
            if count==k:
                return curr.val
            curr = curr.left

        return -1
    
    def getMinimum(self,root):
        if root is None:
            return -1
        
        curr = root

        while curr.left is not None:
            curr = curr.left

        return curr.val
    
    
    def inordersucessor(self,root,target):
        list_inor = self.inorder(root=root,result=[])
        for i in range(len(list_inor)):
            if list_inor[i] == target:
                return list_inor[i+1]
        return -1
    
    def MedianofBST(self,root):
        if root:
            inor_list = self.inorder(root,result=[])
            print(inor_list)
            if len(inor_list)%2 == 0:
                return inor_list[int(len(inor_list)/2)-1]
            elif len(inor_list)%2!=0:
                return inor_list[int((len(inor_list)+1)/2)-1]
    
    def constructBST(self,root,nodes,index):
        if root:
            self.constructBST(root.left,nodes,index)
            root.val = nodes[index[0]]
            index[0]+=1
            self.constructBST(root.right,nodes,index)
        return root
    
    def binarytreetoBST(self,root):
        nodes = self.inorder(root,result=[])
        nodes.sort()
        index=[0]
        root = self.constructBST(root,nodes,index)
        return root
    

    
        



arr = [10, 5, 15, 3, 7, 13, 20]
# arr = [1, 4, 5, 8]
bst = BST()
root = bst.build_from_list(arr)
print("BST CONSTRUCTED SUCCESSFULLY")
# print("Inorder   :", bst.inorder(root, []))
# print("Preorder  :", bst.preorder(root, []))
# print("Postorder :", bst.postorder(root, []))
# print(bst.getCount(root,5,20))
# print(bst.searcinBST(root,12))
# n1 = root.left.left
# n2 = root.right.left

# print(bst.LCA(root,n1,n2))

# print(bst.findklargest(root,4))
# print(bst.getMinimum(root))
print(bst.MedianofBST(root))






#### different sums on BST

