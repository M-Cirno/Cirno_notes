/*
 * G051 | 114. 二叉树展开为链表 | 中等 | 力扣 Hot 100 · LeetCode 114 · 官方分类「二叉树」
 * https://leetcode.cn/problems/flatten-binary-tree-to-linked-list/
 *
 * 给你二叉树的根结点 root ，请你将它展开为一个单链表：
 *
 * - 展开后的单链表应该同样使用 TreeNode ，其中 right 子指针指向链表中下一个结点，而左子指针始终为 null 。
 * - 展开后的单链表应该与二叉树 [先序遍历](https://baike.baidu.com/item/%E5%85%88%E5%BA%8F%E9%81%8D%E5%8E%86/6442839?fr=aladdin) 顺序相同。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/01/14/flaten.jpg
 *
 * 输入：root = [1,2,5,3,4,null,6]
 * 输出：[1,null,2,null,3,null,4,null,5,null,6]
 *
 * 示例 2：
 *
 * 输入：root = []
 * 输出：[]
 *
 * 示例 3：
 *
 * 输入：root = [0]
 * 输出：[0]
 *
 * 提示：
 *
 * - 树中结点数在范围 [0, 2000] 内
 * - -100 <= Node.val <= 100
 *
 * 进阶：你可以使用原地算法（O(1) 额外空间）展开这棵树吗？
 */

public class G051_L114_Solution {

    public static class TreeNode {
        int val;
        TreeNode left;
        TreeNode right;
        TreeNode() {}
        TreeNode(int val) { this.val = val; }
        TreeNode(int val, TreeNode left, TreeNode right) {
            this.val = val; this.left = left; this.right = right;
        }
    }

    public void flatten(TreeNode root) {
    }

    private static TreeNode buildTree(Integer... vals) {
        if (vals.length == 0 || vals[0] == null) return null;
        TreeNode root = new TreeNode(vals[0]);
        java.util.Queue<TreeNode> q = new java.util.LinkedList<>();
        q.offer(root);
        int i = 1;
        while (i < vals.length && !q.isEmpty()) {
            TreeNode cur = q.poll();
            if (i < vals.length && vals[i] != null) {
                cur.left = new TreeNode(vals[i]); q.offer(cur.left);
            }
            i++;
            if (i < vals.length && vals[i] != null) {
                cur.right = new TreeNode(vals[i]); q.offer(cur.right);
            }
            i++;
        }
        return root;
    }

    public static void main(String[] args) {
        G051_L114_Solution obj = new G051_L114_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{1,2,5,3,4,null,6});
        obj.flatten(root);
    }
}
