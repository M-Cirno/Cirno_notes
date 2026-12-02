/*
 * G017 | 104. 二叉树的最大深度 | 简单 | 力扣 Hot 100 · LeetCode 104 · 官方分类「二叉树」
 * https://leetcode.cn/problems/maximum-depth-of-binary-tree/
 *
 * 给定一个二叉树 root ，返回其最大深度。
 *
 * 二叉树的 最大深度 是指从根节点到最远叶子节点的最长路径上的节点数。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/11/26/tmp-tree.jpg
 *
 * 输入：root = [3,9,20,null,null,15,7]
 * 输出：3
 *
 * 示例 2：
 *
 * 输入：root = [1,null,2]
 * 输出：2
 *
 * 提示：
 *
 * - 树中节点的数量在 [0, 10^4] 区间内。
 * - -100 <= Node.val <= 100
 */

public class G017_L104_Solution {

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

    public int maxDepth(TreeNode root) {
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
        G017_L104_Solution obj = new G017_L104_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{3,9,20,null,null,15,7});
        System.out.println("maxDepth = " + obj.maxDepth(root));
    }
}
