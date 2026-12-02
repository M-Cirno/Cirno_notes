/*
 * G053 | 230. 二叉搜索树中第 K 小的元素 | 中等 | 力扣 Hot 100 · LeetCode 230 · 官方分类「二叉树」
 * https://leetcode.cn/problems/kth-smallest-element-in-a-bst/
 *
 * 给定一个二叉搜索树的根节点 root ，和一个整数 k ，请你设计一个算法查找其中第 k小的元素（k 从 1 开始计数）。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/01/28/kthtree1.jpg
 *
 * 输入：root = [3,1,4,null,2], k = 1
 * 输出：1
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/01/28/kthtree2.jpg
 *
 * 输入：root = [5,3,6,2,4,null,null,1], k = 3
 * 输出：3
 *
 * 提示：
 *
 * - 树中的节点数为 n 。
 * - 1 <= k <= n <= 10^4
 * - 0 <= Node.val <= 10^4
 *
 * 进阶：如果二叉搜索树经常被修改（插入/删除操作）并且你需要频繁地查找第 k 小的值，你将如何优化算法？
 */

public class G053_L230_Solution {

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

    public int kthSmallest(TreeNode root, int k) {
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
        G053_L230_Solution obj = new G053_L230_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{3,1,4,null,2});
        int k = 1;
        System.out.println("kthSmallest = " + obj.kthSmallest(root, k));
    }
}
