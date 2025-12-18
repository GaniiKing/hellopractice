class Node{
    int val;
    Node left,right;

    Node(int val){
        this.val = val;
        left = null;
        right = null;
    }
}


class BST{
    Node root;



    BST() {
        root = null;
    }


    Node buildfromList(int[] arr){
        for (int sum : arr){
            root = insert(root,sum);
        }
        return root;
    }



    Node insert(Node root, int key){
        if (root == null){
            return new Node(key);
        }

        if(root.val > key){
            //left
            root.left = insert(root.left, key);
        }

        else {
            root.right = inser(root.right,key);
        }
        return root;
    }


}