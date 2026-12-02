/*
 * G016 | 101. 对称二叉树 | 简单 | 力扣 Hot 100 · LeetCode 101 · 官方分类「二叉树」
 * https://leetcode.cn/problems/symmetric-tree/
 *
 * 给你一个二叉树的根节点 root ， 检查它是否轴对称。
 *
 * 示例 1：
 *
 * 配图：https://pic.leetcode.cn/1698026966-JDYPDU-image.png
 *
 * 输入：root = [1,2,2,3,4,4,3]
 * 输出：true
 *
 * 示例 2：
 *
 * 配图：https://pic.leetcode.cn/1698027008-nPFLbM-image.png
 *
 * 输入：root = [1,2,2,null,3,null,3]
 * 输出：false
 *
 * 提示：
 *
 * - 树中节点数目在范围 [1, 1000] 内
 * - -100 <= Node.val <= 100
 *
 * 进阶：你可以运用递归和迭代两种方法解决这个问题吗？
 */

public class G016_L101_Solution {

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

    public boolean isSymmetric(TreeNode root) {
        return false;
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
        G016_L101_Solution obj = new G016_L101_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{1,2,2,3,4,4,3});
        System.out.println("isSymmetric = " + obj.isSymmetric(root));
    }
}
