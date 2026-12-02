/*
 * G019 | 226. 翻转二叉树 | 简单 | 力扣 Hot 100 · LeetCode 226 · 官方分类「二叉树」
 * https://leetcode.cn/problems/invert-binary-tree/
 *
 * 给你一棵二叉树的根节点 root ，翻转这棵二叉树，并返回其根节点。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/03/14/invert1-tree.jpg
 *
 * 输入：root = [4,2,7,1,3,6,9]
 * 输出：[4,7,2,9,6,3,1]
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/03/14/invert2-tree.jpg
 *
 * 输入：root = [2,1,3]
 * 输出：[2,3,1]
 *
 * 示例 3：
 *
 * 输入：root = []
 * 输出：[]
 *
 * 提示：
 *
 * - 树中节点数目范围在 [0, 100] 内
 * - -100 <= Node.val <= 100
 */

public class G019_L226_Solution {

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

    public TreeNode invertTree(TreeNode root) {
        return null;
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
        G019_L226_Solution obj = new G019_L226_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{4,2,7,1,3,6,9});
        System.out.println("invertTree = " + obj.invertTree(root));
    }
}
