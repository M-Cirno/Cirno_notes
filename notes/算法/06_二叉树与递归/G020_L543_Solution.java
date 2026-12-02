/*
 * G020 | 543. 二叉树的直径 | 简单 | 力扣 Hot 100 · LeetCode 543 · 官方分类「二叉树」
 * https://leetcode.cn/problems/diameter-of-binary-tree/
 *
 * 给你一棵二叉树的根节点，返回该树的 直径 。
 *
 * 二叉树的 直径 是指树中任意两个节点之间最长路径的 长度 。这条路径可能经过也可能不经过根节点 root 。
 *
 * 两节点之间路径的 长度 由它们之间边数表示。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/03/06/diamtree.jpg
 *
 * 输入：root = [1,2,3,4,5]
 * 输出：3
 * 解释：3 ，取路径 [4,2,1,3] 或 [5,2,1,3] 的长度。
 *
 * 示例 2：
 *
 * 输入：root = [1,2]
 * 输出：1
 *
 * 提示：
 *
 * - 树中节点数目在范围 [1, 10^4] 内
 * - -100 <= Node.val <= 100
 */

public class G020_L543_Solution {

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

    public int diameterOfBinaryTree(TreeNode root) {
        return 0;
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
        G020_L543_Solution obj = new G020_L543_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{1,2,3,4,5});
        System.out.println("diameterOfBinaryTree = " + obj.diameterOfBinaryTree(root));
    }
}
