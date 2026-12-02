/*
 * G055 | 437. 路径总和 III | 中等 | 力扣 Hot 100 · LeetCode 437 · 官方分类「二叉树」
 * https://leetcode.cn/problems/path-sum-iii/
 *
 * 给定一个二叉树的根节点 root ，和一个整数 targetSum ，求该二叉树里节点值之和等于 targetSum 的 路径 的数目。
 *
 * 路径 不需要从根节点开始，也不需要在叶子节点结束，但是路径方向必须是向下的（只能从父节点到子节点）。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/04/09/pathsum3-1-tree.jpg
 *
 * 输入：root = [10,5,-3,3,2,null,11,3,-2,null,1], targetSum = 8
 * 输出：3
 * 解释：和等于 8 的路径有 3 条，如图所示。
 *
 * 示例 2：
 *
 * 输入：root = [5,4,8,11,null,13,4,7,2,null,null,5,1], targetSum = 22
 * 输出：3
 *
 * 提示:
 *
 * - 二叉树的节点个数的范围是 [0,1000]
 * - -10^9 <= Node.val <= 10^9
 * - -1000 <= targetSum <= 1000
 */

public class G055_L437_Solution {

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

    public int pathSum(TreeNode root, int targetSum) {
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
        G055_L437_Solution obj = new G055_L437_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{10,5,-3,3,2,null,11,3,-2,null,1});
        int targetSum = 8;
        System.out.println("pathSum = " + obj.pathSum(root, targetSum));
    }
}
